from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from repositories.service_repo import ServiceRepo
from services.qr_service import QRService
from schemas.service_schema import QRScanResponseSchema, QRGenerateResponseSchema, QRGenerateRequestSchema
from datetime import datetime, timedelta
from models.ticket import Ticket

qr_router = APIRouter(prefix="/qr", tags=["QR Code"])

@qr_router.get("/{service_id}", response_model=QRScanResponseSchema)
def scan_qr(service_id: str, db: Session = Depends(get_db)):
    """
    When a client scans a QR code, get service info and queue stats
    """
    service = ServiceRepo.get_by_id(db, service_id)

    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    # Get current queue length
    waiting_count = db.query(Ticket).filter(
        Ticket.service_id == service_id,
        Ticket.status == "waiting"
    ).count()

    # Calculate average wait time from last completed tickets
    from services.estimation_service import EstimationService
    avg_wait = EstimationService.calculate_average_duration(db, service_id)

    return {
        "service_id": service.id,
        "service_name": service.name,
        "category": service.category,
        "current_queue_length": waiting_count,
        "average_wait_minutes": round(avg_wait, 1)
    }

@qr_router.post("/generate", response_model=QRGenerateResponseSchema)
def generate_qr(request: QRGenerateRequestSchema, db: Session = Depends(get_db)):
    """
    Generate a new QR code for a service (expires at end of day)
    """
    service_id = request.service_id

    service = ServiceRepo.get_by_id(db, service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    # Generate QR code as base64
    qr_base64 = QRService.generate_service_qr(service_id)

    # Update service with new QR
    ServiceRepo.update_qr(db, service_id, qr_base64)

    # QR expires at end of day
    today = datetime.utcnow()  # type: ignore
    expires_at = datetime(today.year, today.month, today.day) + timedelta(days=1)

    return {
        "qr_code_base64": qr_base64,
        "service_id": service_id,
        "generated_at": datetime.utcnow(),  # type: ignore
        "expires_at": expires_at
    }