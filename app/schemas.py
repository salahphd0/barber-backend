from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
class StatusUpdate(BaseModel):
    status: str  # القيم المتوقعة: "confirmed" أو "rejected"

class ServiceCreate(BaseModel):
    name: str
    duration_minutes: int
    price: int

class ServiceResponse(ServiceCreate):
    id: int
    class Config:
        from_attributes = True

class BookingCreate(BaseModel):
    customer_name: str
    customer_phone: str
    service_id: int
    start_time: datetime

class BookingResponse(BaseModel):
    id: int
    customer_name: str
    customer_phone: str
    service_id: int
    start_time: datetime
    end_time: datetime
    status: str

    class Config:
        from_attributes = True

class BookingStatusUpdate(BaseModel):
    status: str  # confirmed أو rejected أو cancelled