from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

# استيراد مباشر بدون نقطة لتشغيل uvicorn بسلاسة
import models
import schemas
import logic
import database

# إنشاء جداول قاعدة البيانات تلقائياً
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Barber Booking API")

# 1. إضافة وعرض خدمات الحلاقة
@app.post("/services/", response_model=schemas.ServiceResponse)
def create_service(service: schemas.ServiceCreate, db: Session = Depends(database.get_db)):
    db_service = models.Service(**service.model_dump())
    db.add(db_service)
    db.commit()
    db.refresh(db_service)
    return db_service

@app.get("/services/", response_model=List[schemas.ServiceResponse])
def get_services(db: Session = Depends(database.get_db)):
    return db.query(models.Service).all()

# 2. إنشاء حجز جديد من قبل الزبون
@app.post("/bookings/", response_model=schemas.BookingResponse)
def create_booking(booking: schemas.BookingCreate, db: Session = Depends(database.get_db)):
    service = db.query(models.Service).filter(models.Service.id == booking.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="الخدمة المختارة غير موجودة")
    
    # حساب وقت الانتهاء تلقائياً بالدقيقة
    end_time = booking.start_time + timedelta(minutes=service.duration_minutes)

    # التحقق من خلو الوقت من أي تضارب
    if logic.check_time_conflict(db, booking.start_time, end_time):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="الوقت المحدد محجوز مسبقاً أو يتعارض مع موعد آخر"
        )

    db_booking = models.Booking(
        customer_name=booking.customer_name,
        customer_phone=booking.customer_phone,
        service_id=booking.service_id,
        start_time=booking.start_time,
        end_time=end_time,
        status="pending"
    )
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking

# 3. إدارة الحجوزات للأدمن
@app.get("/admin/bookings/", response_model=List[schemas.BookingResponse])
def get_all_bookings(db: Session = Depends(database.get_db)):
    return db.query(models.Booking).order_by(models.Booking.start_time.asc()).all()

@app.patch("/admin/bookings/{booking_id}/status", response_model=schemas.BookingResponse)
def update_booking_status(
    booking_id: int, 
    status_update: schemas.BookingStatusUpdate, 
    db: Session = Depends(database.get_db)
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="الحجز غير موجود")
    
    if status_update.status not in ["confirmed", "rejected", "cancelled"]:
        raise HTTPException(status_code=400, detail="الحالة غير صالحة")
    
    booking.status = status_update.status
    db.commit()
    db.refresh(booking)
    return booking

# 4. جلب الأوقات المتاحة للحجز
@app.get("/available-slots/")
def get_available_slots(
    date: str,               # بصيغة YYYY-MM-DD
    service_id: int, 
    db: Session = Depends(database.get_db)
):
    service = db.query(models.Service).filter(models.Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="الخدمة غير موجودة")
    
    slots = logic.generate_available_slots(
        db=db, 
        date_str=date, 
        service_duration=service.duration_minutes
    )
    return {"date": date, "service": service.name, "available_slots": slots}

# 5. حذف خدمة
@app.delete("/services/{service_id}")
def delete_service(service_id: int, db: Session = Depends(database.get_db)):
    service = db.query(models.Service).filter(models.Service.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="الخدمة غير موجودة")
    db.delete(service)
    db.commit()
    return {"message": "تم حذف الخدمة بنجاح"}

# 6. حذف حجز نهائياً للأدمن
@app.delete("/admin/bookings/{booking_id}")
def delete_booking(booking_id: int, db: Session = Depends(database.get_db)):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="الحجز غير موجود")
    db.delete(booking)
    db.commit()
    return {"message": "تم حذف الحجز بنجاح"}

# 7. حذف حجز من قبل الزبون بشرط أن يكون قبل الموعد بـ 30 دقيقة على الأقل
@app.delete("/bookings/{booking_id}/customer-delete")
def customer_delete_booking(booking_id: int, db: Session = Depends(database.get_db)):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="الحجز غير موجود")

    # حساب الفرق الزمني بين الوقت الحالي ووقت بدء الحجز
    now = datetime.now()
    time_difference = booking.start_time - now

    # التحقق من أن وقت الحذف قبل الموعد بـ 30 دقيقة أو أكثر (1800 ثانية)
    if time_difference.total_seconds() < 1800:
        raise HTTPException(
            status_code=400, 
            detail="لا يمكن حذف الحجز قبل أقل من 30 دقيقة من وقت الموعد"
        )

    db.delete(booking)
    db.commit()
    return {"message": "تم حذف الحجز بنجاح وإتاحة الوقت من جديد"}