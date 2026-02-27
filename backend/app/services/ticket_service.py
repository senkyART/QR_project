"""ticket_service.py
Manage tickets for services
Create tickets when a client fills the form
Return ticket info and confirmation
"""

from datetime import datetime
from sqlalchemy.orm import Session
from models.ticket import Ticket

class TicketService:

    @staticmethod
    def create_ticket(db: Session, service_id: str, client_name: str) -> dict:
        # create a new ticket for the service with client info
        ticket = Ticket(
            service_id=service_id,
            client_name=client_name,
            created_at=datetime.utcnow()
        )
        db.add(ticket)
        db.commit()
        db.refresh(ticket)

        # return ticket info for confirmation
        return {
            "ticket_id": ticket.id,
            "service_id": ticket.service_id,
            "client_name": ticket.client_name,
            "created_at": ticket.created_at.isoformat(),
            "message": f"Ticket créé avec succès pour {client_name} !"
        }

    @staticmethod
    def get_tickets_for_service(db: Session, service_id: str) -> list:
        # get all tickets for a specific service
        tickets = db.query(Ticket).filter(Ticket.service_id == service_id).all()
        return [
            {
                "ticket_id": t.id,
                "service_id": t.service_id,
                "client_name": t.client_name,
                "created_at": t.created_at.isoformat()
            } for t in tickets
        ]