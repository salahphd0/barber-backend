from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base

class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    duration_minutes = Column(Integer, nullable=False)  # مدة الحلاقة بالدقائق
    price = Column(Integer, nullable=False)

    # علاقة مع الحجوزات لتسهيل الاستعلامات ومنع مشاكل الحذف
    bookings = relationship("Booking", back_populates="service", cascade="all, delete-orphan")


class AdminSchedule(Base):
    __tablename__ = "admin_schedules"

    id = Column(Integer, primary_primary=True, index=True)
    # ملاحظة: القياس المعياري لـ Python (datetime.weekday()):
    # 0: الإثنين, 1: الثلاثاء, 2: الأربعاء, 3: الخميس, 4: الجمعة, 5: السبت, 6: الأحد
    day_of_week = Column(Integer, nullable=False)
    start_time = Column(String, nullable=False)  # صيغة "HH:MM" مثل "09:00"
    end_time = Column(String, nullable=False)    # صيغة "HH:MM" مثل "21:00"
    is_active = Column(Boolean, default=True)


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String, nullable=False)
    customer_phone = Column(String, nullable=False)
    start_time = Column(DateTime, index=True, nullable=False)
    end_time = Column(DateTime, nullable=False)
    service_id = Column(Integer, ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    status = Column(String, default="pending")  # pending, confirmed, rejected, cancelled

    service = relationship("Service", back_populates="bookings")