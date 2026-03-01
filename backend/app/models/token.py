from sqlalchemy import Column, String, DateTime
from database import Base
from datetime import datetime
import uuid

class Token(Base):
    __tablename__ = "tokens"

    id = Column(String(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False)  # correspond à Service.id UUID
    token = Column(String(255), unique=True, nullable=False)  # JWT ou token aléatoire
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)  # pour expiration du token