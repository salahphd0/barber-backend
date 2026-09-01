from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

import models
import schemas
import logic
import database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Barber Booking API")

# إعدادات CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Services Endpoints ---

@app.get("/services/", response_model=List[schemas.ServiceResponse])
def get_services(db: Session = Depends(database.get_db)):
    return db.query(models.Service).all()

@app.post("/services/", response_model=schemas.ServiceResponse)
def create_service(service: schemas.ServiceCreate, db: Session = Depends(database.get_db)):
    db_service = models.Service(**service.dict())
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service

@app.delete("/services/{service_id}")
def delete_service(service_id: int, db: Session = Depends(database.get_db)):
    db_service = db.query(models.Service).filter(models.Service.id == service_id).first()
    if not db_service:
        raise HTTPException(status_code=404, detail="Service not found")
    db.delete(db_service)
    db.commit()
    return {"message": "Service deleted successfully"}

# --- Available Slots Endpoint ---

@app.get("/available-slots/")
def get_available_slots(date: str, service_id: int, db: Session = Depends(database.get_db)):
    service = db.query(models.Service).filter(models.Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return logic.generate_available_slots(db, date, service.duration_minutes)

# --- Booking Endpoints ---

@app.post("/bookings/", response_model=schemas.BookingResponse)
def create_booking(booking: schemas.BookingCreate, db: Session = Depends(database.get_db)):
    service = db.query(models.Service).filter(models.Service.id == booking.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    
    end_time = booking.start_time + logic.timedelta(minutes=service.duration_minutes)
    if logic.check_time_conflict(db, booking.start_time, end_time):
        raise HTTPException(status_code=400, detail="Time slot unavailable")

    new_booking = models.Booking(
        customer_name=booking.customer_name,
        customer_phone=booking.customer_phone,
        start_time=booking.start_time,
        end_time=end_time,
        service_id=booking.service_id
    )
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)
    return new_booking

# --- Admin Endpoints ---

@app.get("/admin/bookings/", response_model=List[schemas.BookingResponse])
def get_all_bookings(db: Session = Depends(database.get_db)):
    return db.query(models.Booking).all()

@app.patch("/admin/bookings/{booking_id}/status")
def update_booking_status(
    booking_id: int, 
    payload: schemas.StatusUpdate, # أو استبدلها بـ StatusUpdate مباشرة
    db: Session = Depends(database.get_db)
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    booking.status = payload.status
    db.commit()
    db.refresh(booking)
    
    return {"message": "Status updated successfully", "status": booking.status}
@app.delete("/admin/bookings/{booking_id}")
def delete_booking(booking_id: int, db: Session = Depends(database.get_db)):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    db.delete(booking)
    db.commit()
    return {"message": "Booking deleted successfully"}