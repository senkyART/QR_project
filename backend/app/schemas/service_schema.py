# service_schema.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class ServiceSchema(BaseModel):
    id: str
    name: str
    category: str

    class Config:
        orm_mode = True

class QRScanResponseSchema(BaseModel):
    service_id: str = Field(..., description="UUID of the service")
    service_name: str = Field(..., description="Name of the service")
    category: str = Field(..., description="Service category: bank, hotel, hospital, etc.")
    current_queue_length: Optional[int] = None
    average_wait_minutes: Optional[float] = None

class QRGenerateResponseSchema(BaseModel):
    qr_code_base64: str = Field(..., description="QR code as base64 PNG image")
    service_id: str
    generated_at: datetime
    expires_at: datetime

class QRGenerateRequestSchema(BaseModel):
    service_id: str = Field(..., description="UUID of the service")