from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base
class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    duration_minutes = Column(Integer)  # مدة الحلاقة بالدقائق
    price = Column(Integer)

class AdminSchedule(Base):
    __tablename__ = "admin_schedules"
    id = Column(Integer, primary_key=True, index=True)
    day_of_week = Column(Integer)       # 0: الأحد، 1: الإثنين ... 6: السبت
    start_time = Column(String)         # صيغة "HH:MM" مثل "09:00"
    end_time = Column(String)           # صيغة "HH:MM" مثل "21:00"
    is_active = Column(Boolean, default=True)

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String)
    customer_phone = Column(String)
    start_time = Column(DateTime, index=True)
    end_time = Column(DateTime)
    service_id = Column(Integer, ForeignKey("services.id"))
    status = Column(String, default="pending")  # pending, confirmed, rejected, cancelled

    service = relationship("Service")