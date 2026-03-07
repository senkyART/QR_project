from sqlalchemy.orm import Session
from repositories.ticket_repo import TicketRepo
from datetime import datetime
from typing import cast

class EstimationService:

    DEFAULT_AVERAGE_MINUTES = 5
    SAMPLE_SIZE = 10

    @staticmethod
    def calculate_average_duration(db: Session, service_id: str) -> float:
        """
        Calculate dynamic average duration from last processed tickets
        """

        processed_tickets = TicketRepo.get_last_processed_tickets(
            db, service_id, EstimationService.SAMPLE_SIZE
        )

        if not processed_tickets:
            return EstimationService.DEFAULT_AVERAGE_MINUTES

        durations = []

        for ticket in processed_tickets:
            processed_at = cast(datetime, ticket.processed_at)
            created_at = cast(datetime, ticket.created_at)

            if processed_at and created_at:
                delta = processed_at - created_at
                durations.append(delta.total_seconds() / 60)

        if not durations:
            return EstimationService.DEFAULT_AVERAGE_MINUTES

        return sum(durations) / len(durations)

    @staticmethod
    def get_ticket_estimation(db: Session, service_id: str, ticket_id: int) -> dict | None:

        waiting_tickets = TicketRepo.get_waiting_tickets(db, service_id)

        for index, ticket in enumerate(waiting_tickets):
            if str(ticket.id) == ticket_id:
                
                avg_duration = EstimationService.calculate_average_duration(db, service_id)

                position = index + 1
                estimated_wait = index * avg_duration

                return {
                    "ticket_id": ticket_id,
                    "position_in_queue": position,
                    "estimated_wait_minutes": round(estimated_wait, 1),
                    "average_service_time": round(avg_duration, 1)
                }

        return None