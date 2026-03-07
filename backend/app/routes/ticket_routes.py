from fastapi import APIRouter, Depends , HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
import asyncio
from database import get_db
from models.ticket import Ticket
from models.service import Counter
from websocket.queue_socket import manager
from services.estimation_service import EstimationService
from repositories.service_repo import ServiceRepo
from schemas.ticket_schema import (
    OnlineTicketRequest,
    ManualTicketRequest,
    CallNextTicketRequest,
    TicketResponseSchema,
    CallNextResponseSchema
)

ticket_router = APIRouter()


@ticket_router.get("/service/{service_id}")
def get_service_from_qr(service_id: str, db: Session = Depends(get_db)):
    """
    Client scans QR and gets service information
    """

    service = ServiceRepo.get_by_id(db, service_id)

    if not service:
        raise HTTPException(status_code=404, detail="Service introuvable")

    return {
        "service_id": service.id,
        "service_name": service.name,
        "category": service.category
    }


# Création du ticket manuel (secrétaire)
@ticket_router.post("/tickets/manual", response_model=TicketResponseSchema)
def create_manual_ticket(request: ManualTicketRequest, db: Session = Depends(get_db)):
    """Create a manual ticket by staff"""
    service_id = request.service_id
    client_name = request.client_name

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

    return {
        "ticket_id": new_ticket.id,
        "ticket_number": next_number,
        "service_id": service_id,
        "client_name": client_name,
        "source": "manual",
        "status": "waiting",
        "created_at": new_ticket.created_at,
        "message": "Ticket créé par secrétaire"
    }

# Création du ticket QR (client)

@ticket_router.post("/tickets/online", response_model=TicketResponseSchema)
def create_online_ticket(request: OnlineTicketRequest, db: Session = Depends(get_db)):
    """Create an online ticket via QR scan"""
    service_id = request.service_id
    client_id = request.client_id
    client_name = request.client_name

    #  Limite quotidienne par client
    now = datetime.utcnow()  # type: ignore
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
        raise HTTPException(status_code=400, detail="Limite quotidienne atteinte (3 tickets par jour)")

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

    # Get queue position and estimation
    waiting_tickets = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status == "waiting"
    ).order_by(Ticket.created_at).all()

    position = len(waiting_tickets)
    avg_time = EstimationService.calculate_average_duration(db, service_id)
    estimated_wait = (position - 1) * avg_time

    #  Notification privée au client
    asyncio.create_task(manager.send_to_client(client_id, {
        "event": "ticket_created",
        "client_name": client_name,
        "ticket_number": next_number,
        "ticket_id": new_ticket.id,
        "your_turn": False,
        "position_in_queue": position,
        "people_ahead": position - 1,
        "estimated_wait_minutes": round(estimated_wait, 1),
        "message": "Votre ticket a été créé"
    }))

    return {
        "ticket_id": new_ticket.id,
        "ticket_number": next_number,
        "service_id": service_id,
        "client_name": client_name,
        "source": "qr",
        "status": "waiting",
        "position_in_queue": position,
        "estimated_wait_minutes": round(estimated_wait, 1),
        "created_at": new_ticket.created_at,
        "message": "Ticket créé avec succès"
    }


# Appeler le prochain ticket (multi-guichet + notifications personnalisées)

@ticket_router.post("/tickets/call_next", response_model=CallNextResponseSchema)
def call_next_ticket(request: CallNextTicketRequest, db: Session = Depends(get_db)):
    """Call next waiting ticket and notify all clients"""
    counter_id = request.counter_id
    service_id = request.service_id

    #  Récupération du guichet
    counter = db.query(Counter).filter(Counter.id == counter_id).first()
    if not counter:
        raise HTTPException(status_code=404, detail="Guichet introuvable")

    #  Récupérer le prochain ticket en attente
    next_ticket = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status == "waiting"
    ).order_by(Ticket.number.asc()).first()

    if not next_ticket:
        raise HTTPException(status_code=404, detail="Pas de ticket en attente")

    #  Attribution au guichet
    next_ticket.status = "called"  # type: ignore
    next_ticket.counter_id = counter.id  # type: ignore
    next_ticket.called_at = datetime.utcnow()  # type: ignore
    db.commit()
    db.refresh(next_ticket)

    #  Notifications personnalisées
    tickets = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status.in_(["waiting", "called"])
    ).order_by(Ticket.number.asc()).all()

    # Envoyer updates à tous les clients
    for idx, ticket in enumerate(tickets):
        is_turn = ticket.id == next_ticket.id  # type: ignore
        people_ahead = idx if not is_turn else 0  # type: ignore
        avg_time = EstimationService.calculate_average_duration(db, service_id)
        time_estimated = avg_time * people_ahead

        message = {
            "event": "queue_updated" if not is_turn else "your_turn",  # type: ignore
            "ticket_id": ticket.id,
            "ticket_number": ticket.number,
            "your_turn": is_turn,
            "people_ahead": people_ahead,
            "position_in_queue": idx + 1,
            "estimated_wait_minutes": round(time_estimated, 1),
            "counter_id": counter.id if is_turn else None,  # type: ignore
            "counter_name": counter.name if is_turn else None,  # type: ignore
            "message": "C'est votre tour !" if is_turn else "Mise à jour de la file"  # type: ignore
        }

        #  Envoi au client spécifique
        if ticket.client_id is not None:  # type: ignore
            asyncio.create_task(manager.send_to_client(str(ticket.client_id), message))

    return {
        "message": "Ticket appelé",
        "ticket_id": next_ticket.id,
        "ticket_number": next_ticket.number,
        "client_name": next_ticket.client_name,
        "counter_id": counter.id,
        "called_at": next_ticket.called_at
    }

@ticket_router.get("/{ticket_id}/estimation")
def get_ticket_estimation(ticket_id: int, service_id: str, db: Session = Depends(get_db)):
    """
    Return queue position and estimated waiting time for a ticket
    """

    estimation = EstimationService.get_ticket_estimation(db, service_id, ticket_id)

    if not estimation:
        raise HTTPException(status_code=404, detail="Ticket non trouvé ou déjà traité")

    return estimation