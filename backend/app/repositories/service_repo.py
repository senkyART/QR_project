from sqlalchemy.orm import Session 
from sqlalchemy import func
from models.service import Service
from datetime import datetime

class ServiceRepo:

    @staticmethod
    def get_by_id(db: Session, service_id: str) -> Service | None:
        """Retourne un service via son ID"""
        return db.query(Service).filter(Service.id == service_id).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Service | None:
        """Retourne un service via son email"""
        return db.query(Service).filter(Service.email == email).first()

    @staticmethod
    def create(db: Session, name: str, email: str, password_hash: str, category: str) -> Service:
        """Crée un nouveau service et le retourne"""
        new_service = Service(
            name=name,
            email=email,
            password_hash=password_hash,
            category=category
        )
        db.add(new_service)
        db.commit()
        db.refresh(new_service)
        return new_service

    @staticmethod
    def update_qr(db: Session, service_id: str, qr: str) -> Service | None:
        """Met à jour le QR code actuel d'un service"""
        service = db.query(Service).filter(Service.id == service_id).first()
        if not service:
            return None
        service.current_qr = qr #type:ignore
        

        service.qr_generated_at = datetime.utcnow()#type:ignore # met à jour timestamp
        db.commit()
        db.refresh(service)
        return service