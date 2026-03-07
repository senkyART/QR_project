from fastapi import APIRouter, Depends , HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
import asyncio
from app.database import get_db
from app.models.ticket import Ticket
from app.models.service import Service, Counter
from app.websocket.queue_socket import manager  # WebSocket manager
from app.services.estimation_service import EstimationService
router = APIRouter()


# ----------------------
# Création du ticket manuel (secrétaire)
@router.post("/tickets/manual")
def create_manual_ticket(service_id: int, client_name: str = "Client", db: Session = Depends(get_db)):

    #  Calcul du prochain numéro 
    last_ticket = db.query(func.max(Ticket.number)).filter(Ticket.service_id == service_id).scalar()
    next_number = (last_ticket or 0) + 1

    #  Création du ticket 
    new_ticket = Ticket(
        number=next_number,
        client_name=client_name,
        service_id=service_id,
        source="manual",
        status="waiting"
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    #  Notification privée au client (si connecté via WebSocket) 
    asyncio.create_task(manager.send_to_client(new_ticket.client_id, {#type:ignore
        "client_name": client_name,
        "ticket_number": next_number,
        "your_turn": False,
        "people_ahead": None,
        "time_estimated": None,
        "message": f"Votre ticket a été créé par la secrétaire"
    }))

    return {
        "message": "Ticket créé par secrétaire",
        "ticket_number": next_number,
        "source": "manual"
    }

# Création du ticket QR (client)

@router.post("/tickets/online")
def create_online_ticket(service_id: int, client_id: str, client_name: str = "Client", db: Session = Depends(get_db)):

    #  Limite quotidienne par client 
    now = datetime.utcnow()
    start_of_day = datetime(now.year, now.month, now.day)
    end_of_day = start_of_day + timedelta(days=1)

    active_count = db.query(Ticket).filter(
        Ticket.client_id == client_id,
        Ticket.service_id == service_id,
        Ticket.status.in_(["waiting", "called"]),
        Ticket.created_at >= start_of_day,
        Ticket.created_at < end_of_day
    ).count()

    if active_count >= 3:
        return {"message": "Limite quotidienne atteinte"}

    #  Calcul du prochain numéro 
    last_ticket = db.query(func.max(Ticket.number)).filter(Ticket.service_id == service_id).scalar()
    next_number = (last_ticket or 0) + 1

    #  Création du ticket 
    new_ticket = Ticket(
        number=next_number,
        client_id=client_id,
        client_name=client_name,
        service_id=service_id,
        source="qr",
        status="waiting"
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    #  Notification privée au client 
    asyncio.create_task(manager.send_to_client(client_id, {
        "client_name": client_name,
        "ticket_number": next_number,
        "your_turn": False,
        "people_ahead": None,
        "time_estimated": None,
        "message": "Votre ticket a été créé"
    }))

    return {
        "message": "Ticket créé",
        "ticket_number": next_number
    }


# Appeler le prochain ticket (multi-guichet + notifications personnalisées)

@router.post("/tickets/call_next")
def call_next_ticket(counter_id: int, service_id: int, db: Session = Depends(get_db)):

    #  Récupération du guichet 
    counter = db.query(Counter).filter(Counter.id == counter_id).first()
    if not counter:
        return {"message": "Guichet inconnu"}

    #  Récupérer le prochain ticket en attente 
    next_ticket = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status == "waiting"
    ).order_by(Ticket.number.asc()).first()

    if not next_ticket:
        return {"message": "Pas de ticket en attente"}

    #  Attribution au guichet 
    next_ticket.status = "called" #type:ignore
    next_ticket.counter_id = counter.id
    next_ticket.called_at = datetime.utcnow()
    db.commit()
    db.refresh(next_ticket)

    #  Notifications personnalisées 
    tickets = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status.in_(["waiting", "called"])
    ).order_by(Ticket.number.asc()).all()

    # Parcourir tous les tickets pour envoyer les bonnes infos
    for idx, ticket in enumerate(tickets):
        is_turn = ticket.id == next_ticket.id
        people_ahead = idx if not is_turn else 0 #type:ignore
        time_estimated = 5 * (people_ahead)  # simple estimation 5 min par client

        # Message à envoyer
        message = {
            "client_name": ticket.client_name,
            "ticket_number": ticket.number,
            "your_turn": is_turn,
            "people_ahead": people_ahead,
            "time_estimated": time_estimated,
            "message": "C'est votre tour !" if is_turn else "Mise à jour de la file" #type:ignore
        }

        #  Envoi au client spécifique 
        asyncio.create_task(manager.send_to_client(ticket.client_id, message)) #type:ignore

    return {
        "message": "Ticket appelé",
        "ticket_number": next_ticket.number,
        "counter_id": counter.id
    }

@router.get("/{ticket_id}/estimation")
def get_ticket_estimation(ticket_id: int, service_id: str, db: Session = Depends(get_db)):
    """
    Return queue position and estimated waiting time for a ticket
    """

    estimation = EstimationService.get_ticket_estimation(db, service_id, ticket_id)

    if not estimation:
        raise HTTPException(status_code=404, detail="Ticket non trouvé ou déjà traité")

    return estimation