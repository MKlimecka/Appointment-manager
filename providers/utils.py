from datetime import datetime, timedelta, date as date_class
from .models import WorkingHours, Service
from appointments.models import Appointment


def generate_time_slots(provider, date, service_id):
   
    try:
        date_obj = datetime.strptime(date, '%Y-%m-%d').date()
    except ValueError:
        raise ValueError("Invalid date format. Use YYYY-MM-DD")
    
    if date_obj < date_class.today():
        return []
    
    day_of_week = date_obj.weekday()

    try:
        service = Service.objects.get(id=service_id, provider=provider, is_active=True)
    except Service.DoesNotExist:
        raise ValueError("Service not found or inactive")
    
    try:
        working_hours = WorkingHours.objects.get(
            provider=provider,
            day_of_week=day_of_week,
            is_active=True
        )
    except WorkingHours.DoesNotExist:
        return []
    
    existing_appointments = Appointment.objects.filter(
        provider=provider,
        date=date_obj,
        status__in=[Appointment.Status.PENDING, Appointment.Status.CONFIRMED]
    )
    
    slots = []
    current_time = working_hours.start_time
    end_time = working_hours.end_time
    
    while current_time < end_time:
        slot_start = current_time
        slot_end_datetime = datetime.combine(date_obj, current_time) + timedelta(minutes=service.duration)
        slot_end = slot_end_datetime.time()
        
        if slot_end > end_time:
            break
        
        is_available = True
        for appointment in existing_appointments:
            if slot_start < appointment.end_time and slot_end > appointment.start_time:
                is_available = False
                break
        
        slots.append({
            'start': slot_start.strftime('%H:%M'),
            'end': slot_end.strftime('%H:%M'),
            'available': is_available
        })
        
        current_time = slot_end
    
    return slots