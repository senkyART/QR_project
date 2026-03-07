from sqlalchemy import Column, Integer, String, DateTime, ForeignKey , Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    number = Column(Integer, nullable=False)

    client_name = Column(String(100), nullable=False)
    client_id = Column(String(36), nullable=True, index=True)
    status = Column(String(50), default="waiting")
    # waiting / called / completed / cancelled

    service_id = Column(String(36), ForeignKey("services.id"), nullable=False)
    counter_id = Column(Integer, ForeignKey("counters.id"), nullable=True)
    source = Column(String(50), nullable=False, default="qr")
    # qr / manual

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    called_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # For legacy compatibility & estimation calculations
    processed = Column(Boolean, default=False)
    processed_at = Column(DateTime(timezone=True), nullable=True)

    service = relationship("Service", backref="tickets")
    counter = relationship("Counter", backref="tickets")