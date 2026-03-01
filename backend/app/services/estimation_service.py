"""
estimation_service.py
Handle waiting position and estimated waiting time
"""

from sqlalchemy.orm import Session
from repositories.ticket_repo import TicketRepo


class EstimationService:

    AVERAGE_DURATION_MINUTES = 5  # moyenne par client

    @staticmethod
    def get_ticket_estimation(db: Session, service_id: str, ticket_id: int) -> dict | None:
        """
        Return queue position and estimated waiting time for a ticket
        """

        tickets = TicketRepo.list_tickets_by_service(db, service_id)

        # Filter only non processed tickets (still waiting)
        waiting_tickets = [t for t in tickets if not t.processed]

        # Sort FIFO
        waiting_tickets.sort(key=lambda t: t.created_at)

        # Find ticket position
        for index, ticket in enumerate(waiting_tickets):
            if ticket.id == ticket_id:#type:ignore
                position = index + 1
                estimated_wait = index * EstimationService.AVERAGE_DURATION_MINUTES

                return {
                    "ticket_id": ticket_id,
                    "position_in_queue": position,
                    "estimated_wait_minutes": estimated_wait
                }

        return None