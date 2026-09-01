from datetime import datetime, time, timedelta
from sqlalchemy.orm import Session
import models

def check_time_conflict(db: Session, start_time: datetime, end_time: datetime) -> bool:
    """التحقق من وجود حجز يتعارض مع هذا التوقيت"""
    conflicts = db.query(models.Booking).filter(
        models.Booking.status.in_(["pending", "confirmed"]),
        models.Booking.start_time < end_time,
        models.Booking.end_time > start_time
    ).first()
    return conflicts is not None


def generate_available_slots(db: Session, date_str: str, service_duration: int) -> list:
    selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    now = datetime.now()

    # --- أوقات العمل بنظام 24 ساعة ---
    WORK_START = time(11, 0)       # 11:00 صباحاً
    WORK_END = time(23, 0)         # 11:00 ليلاً
    SLOT_STEP_MINUTES = 30         # خطوة المواعيد كل 30 دقيقة

    # --- فترة الاستراحة ---
    BREAK_START = time(13, 30)     # 01:30 ظهراً
    BREAK_END = time(16, 30)       # 04:30 عصراً

    current_slot_start = datetime.combine(selected_date, WORK_START)
    day_end_limit = datetime.combine(selected_date, WORK_END)
    
    break_start_dt = datetime.combine(selected_date, BREAK_START)
    break_end_dt = datetime.combine(selected_date, BREAK_END)

    available_slots = []

    while current_slot_start + timedelta(minutes=service_duration) <= day_end_limit:
        slot_end = current_slot_start + timedelta(minutes=service_duration)

        # 1. استبعاد المواعيد التي انتهت بالفعل إذا كان التاريخ هو تاريخ اليوم
        is_past = current_slot_start < now

        # 2. استبعاد فترات الاستراحة
        is_during_break = (current_slot_start < break_end_dt and slot_end > break_start_dt)

        # 3. التحقق من عدم وجود حجز مسبق في هذا التوقيت
        has_booking_conflict = check_time_conflict(db, current_slot_start, slot_end)

        if not is_past and not is_during_break and not has_booking_conflict:
            available_slots.append(current_slot_start.strftime("%H:%M"))

        # الانتقال إلى الموعد التالي
        current_slot_start += timedelta(minutes=SLOT_STEP_MINUTES)

    return available_slots