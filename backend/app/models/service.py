from sqlalchemy import Column, Integer, String, DateTime , ForeignKey , Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum
import uuid


class ServiceCategory(enum.Enum):
    bank = "bank"
    hotel = "hotel"
    hospital = "hospital"
    pharmacie = "pharmacie"
    other = "other"


class Service(Base):
    __tablename__ = "services"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)

    category = Column(Enum(ServiceCategory), nullable=False)

    current_qr = Column(String(350), nullable=True)
    qr_generated_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Counter(Base):
    __tablename__ = "counters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)

    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)

    service = relationship("Service", backref="counters")