from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.service import Counter, Service
from pydantic import BaseModel, Field
from typing import List

# ===== REQUEST/RESPONSE SCHEMAS =====

class CounterCreateRequest(BaseModel):
    service_id: str = Field(..., description="UUID of the service")
    name: str = Field(..., min_length=1, max_length=50, description="Counter name (e.g., Counter A, Desk 1)")

class CounterResponse(BaseModel):
    id: int
    name: str
    service_id: str

    class Config:
        orm_mode = True

counter_router = APIRouter(prefix="/counters", tags=["Counters"])

@counter_router.post("/", response_model=CounterResponse)
def create_counter(request: CounterCreateRequest, db: Session = Depends(get_db)):
    """Create a new counter for a service"""
    service = db.query(Service).filter(Service.id == request.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    new_counter = Counter(
        name=request.name,
        service_id=request.service_id
    )
    db.add(new_counter)
    db.commit()
    db.refresh(new_counter)

    return new_counter

@counter_router.get("/service/{service_id}", response_model=List[CounterResponse])
def get_service_counters(service_id: str, db: Session = Depends(get_db)):
    """Get all counters for a service"""
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    counters = db.query(Counter).filter(Counter.service_id == service_id).all()
    return counters

@counter_router.delete("/{counter_id}")
def delete_counter(counter_id: int, db: Session = Depends(get_db)):
    """Delete a counter"""
    counter = db.query(Counter).filter(Counter.id == counter_id).first()
    if not counter:
        raise HTTPException(status_code=404, detail="Counter not found")

    db.delete(counter)
    db.commit()

    return {"message": "Counter deleted successfully"}
