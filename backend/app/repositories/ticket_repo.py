from sqlalchemy.orm import Session
from models.ticket import Ticket
from datetime import datetime
from sqlalchemy import desc
class TicketRepo:

    @staticmethod
    def create_ticket(db: Session, service_id: str, client_name: str) -> Ticket:
        """Crée un nouveau ticket pour un service"""
        new_ticket = Ticket(
            service_id=service_id,
            client_name=client_name,
            created_at=datetime.utcnow()
        )
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)
        return new_ticket

    @staticmethod
    def get_waiting_tickets(db: Session, service_id: str) -> list[Ticket]:
        """
        Return non processed tickets ordered FIFO
        """
        return (
            db.query(Ticket)
            .filter(
                Ticket.service_id == service_id,
                Ticket.processed == False
            )
            .order_by(Ticket.created_at)
            .all()
        )
    @staticmethod
    def get_last_processed_tickets(db: Session,service_id: str,limit: int) -> list[Ticket]:
        """
        Return last processed tickets ordered by processed_at DESC
        """
        return (
            db.query(Ticket)
            .filter(
                Ticket.service_id == service_id,
                Ticket.processed == True,
                Ticket.processed_at.isnot(None)
            )
            .order_by(desc(Ticket.processed_at))
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_next_ticket(db: Session, service_id: str) -> Ticket | None:
        """Récupère le ticket le plus ancien non traité (FIFO)"""
        return (
            db.query(Ticket)
            .filter(Ticket.service_id == service_id, Ticket.processed == False)
            .order_by(Ticket.created_at)
            .first()
        )

    @staticmethod
    def list_tickets_by_service(db: Session, service_id: str) -> list[Ticket]:
        """Liste tous les tickets pour un service"""
        return (
            db.query(Ticket)
            .filter(Ticket.service_id == service_id)
            .order_by(Ticket.created_at)
            .all()
        )

    @staticmethod
    def mark_ticket_processed(db: Session, ticket_id: int) -> Ticket | None:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

        if not ticket:
            return None

        ticket.processed = True
        ticket.processed_at = datetime.utcnow()

        db.commit()
        db.refresh(ticket)
        return ticket