from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.ticket import Ticket
from models.service import Service
from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional

# ===== REQUEST/RESPONSE SCHEMAS =====

class CompleteTicketRequest(BaseModel):
    ticket_id: int = Field(..., description="ID of the ticket to complete")

class TicketInfoResponse(BaseModel):
    id: int
    number: int
    client_name: str
    status: str
    source: str
    counter_id: Optional[int] = None
    created_at: datetime
    called_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        orm_mode = True

class QueueStatsResponse(BaseModel):
    total_waiting: int
    total_called: int
    total_completed: int
    average_service_time_minutes: float

staff_router = APIRouter(prefix="/staff", tags=["Staff Operations"])

@staff_router.get("/service/{service_id}/tickets", response_model=List[TicketInfoResponse])
def get_service_tickets(service_id: str, status: Optional[str] = None, db: Session = Depends(get_db)):
    """
    Get all tickets for a service, optionally filtered by status.
    Status options: waiting, called, completed, cancelled
    """
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    query = db.query(Ticket).filter(Ticket.service_id == service_id)

    if status:
        if status not in ["waiting", "called", "completed", "cancelled"]:
            raise HTTPException(status_code=400, detail="Invalid status filter")
        query = query.filter(Ticket.status == status)

    tickets = query.order_by(Ticket.number.asc()).all()
    return tickets

@staff_router.get("/service/{service_id}/stats", response_model=QueueStatsResponse)
def get_queue_stats(service_id: str, db: Session = Depends(get_db)):
    """Get queue statistics for a service"""
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    waiting = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status == "waiting"
    ).count()

    called = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status == "called"
    ).count()

    completed = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status == "completed"
    ).count()

    # Calculate average service time from completed tickets
    from services.estimation_service import EstimationService
    avg_time = EstimationService.calculate_average_duration(db, service_id)

    return {
        "total_waiting": waiting,
        "total_called": called,
        "total_completed": completed,
        "average_service_time_minutes": round(avg_time, 1)
    }

@staff_router.post("/tickets/{ticket_id}/complete")
def complete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Mark a ticket as completed"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    ticket.status = "completed"  # type: ignore
    ticket.completed_at = datetime.utcnow()  # type: ignore
    ticket.processed = True  # type: ignore
    ticket.processed_at = datetime.utcnow()  # type: ignore

    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket marked as completed",
        "ticket_id": ticket.id,
        "ticket_number": ticket.number,
        "completed_at": ticket.completed_at
    }

@staff_router.post("/tickets/{ticket_id}/cancel")
def cancel_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Cancel a ticket"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if ticket.status == "completed":  # type: ignore
        raise HTTPException(status_code=400, detail="Cannot cancel a completed ticket")

    ticket.status = "cancelled"  # type: ignore
    db.commit()

    return {
        "message": "Ticket cancelled",
        "ticket_id": ticket.id,
        "ticket_number": ticket.number
    }
