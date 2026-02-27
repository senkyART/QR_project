from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.ticket import Ticket 
from app.models.service import Service , Counter
from app.websocket.queue_socket import manager
from sqlalchemy import func
from datetime import datetime, timedelta


router = APIRouter()

# creation du ticket manuel ( secretary  )
@router.post("/tickets/manual")
def create_manual_ticket(service_id: int, client_name: str = "Client", db: Session = Depends(get_db)):

    # récupérer dernier numéro
    last_ticket = (
        db.query(func.max(Ticket.number))
        .filter(Ticket.service_id == service_id)
        .scalar()
    )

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
        "message": "Ticket créé par secrétaire",
        "ticket_number": new_ticket.number,
        "source": new_ticket.source
    }

# creation du ticket par QR ( le client )
@router.post("/tickets/online")
def create_online_ticket(service_id: int, client_id: str, db: Session = Depends(get_db)):

# Vérification du nombre de tickets actifs aujourd'hui 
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
    last_ticket = db.query(func.max(Ticket.number)).filter(
        Ticket.service_id == service_id
    ).scalar()

    next_number = (last_ticket or 0) + 1

    #  Création du ticket 
    new_ticket = Ticket(
        number=next_number,
        service_id=service_id,
        client_id=client_id,
        source="qr",
        status="waiting"
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return {
        "message": "Ticket créé",
        "ticket_number": new_ticket.number
    }

# Appeler suivant (multi-guichet simple)
@router.post("/tickets/call_next")
def call_next_ticket(counter_id: int, service_id: int, db: Session = Depends(get_db)):

    # Récupère le guichet
    counter = db.query(Counter).filter(Counter.id == counter_id).first()
    if not counter:
        return {"message": "Guichet inconnu"}

    # Récupère le prochain ticket disponible
    next_ticket = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status == "waiting"
    ).order_by(Ticket.number.asc()).first()

    if not next_ticket:
        return {"message": "Pas de ticket en attente"}

    # Attribuer au guichet
    next_ticket.status = "called"
    next_ticket.counter_id = counter.id
    next_ticket.called_at = datetime.utcnow()

    db.commit()
    db.refresh(next_ticket)

    return {
        "message": "Ticket appelé",
        "ticket_number": next_ticket.number,
        "counter_id": counter.id
    }