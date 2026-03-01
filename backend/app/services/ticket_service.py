"""
ticket_service.py
Manage tickets for services
Create tickets when a client fills the form
Return ticket info and confirmation
"""

from sqlalchemy.orm import Session
from repositories.ticket_repo import TicketRepo


class TicketService:

    @staticmethod
    def create_ticket(db: Session, service_id: str, client_name: str) -> dict:
        # Create ticket using repository
        ticket = TicketRepo.create_ticket(db, service_id, client_name)

        return {
            "ticket_id": ticket.id,
            "service_id": ticket.service_id,
            "client_name": ticket.client_name,
            "created_at": ticket.created_at.isoformat(),
            "message": f"Ticket créé avec succès pour {client_name} !"
        }

    @staticmethod
    def get_tickets_for_service(db: Session, service_id: str) -> list:
        tickets = TicketRepo.list_tickets_by_service(db, service_id)

        return [
            {
                "ticket_id": t.id,
                "service_id": t.service_id,
                "client_name": t.client_name,
                "created_at": t.created_at.isoformat(),
                "processed": t.processed
            }
            for t in tickets
        ]

    @staticmethod
    def call_next_ticket(db: Session, service_id: str) -> dict | None:
        """
        Get next ticket in FIFO order and mark it as processed
        """
        ticket = TicketRepo.get_next_ticket(db, service_id)

        if not ticket:
            return None

        TicketRepo.mark_ticket_processed(db, ticket.id)#type:ignore

        return {
            "ticket_id": ticket.id,
            "client_name": ticket.client_name,
            "message": f"Ticket {ticket.id} appelé."
        }