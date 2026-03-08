from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from providers.models import Provider, Service
from datetime import datetime, timedelta

class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        COMPLETED = 'COMPLETED', 'Completed'
    
    provider = models.ForeignKey(
        Provider, 
        on_delete=models.CASCADE, 
        related_name='appointments'
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='appointments'
    )
    service = models.ForeignKey(
        Service, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    status = models.CharField(
        max_length=20, 
        choices=Status.choices, 
        default=Status.PENDING
    )
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', '-start_time']
    
    def __str__(self):
        return f"{self.client.email} - {self.provider.business_name} on {self.date}"
    
    def save(self, *args, **kwargs):
        """Auto-calculate end_time from service duration"""
        if self.service and self.start_time and self.date:
            start_datetime = datetime.combine(self.date, self.start_time)
            end_datetime = start_datetime + timedelta(minutes=self.service.duration)
            self.end_time = end_datetime.time()
        
        super().save(*args, **kwargs)
    
    def clean(self):
        if self.end_time and self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time")
        
        conflicts = Appointment.objects.filter(
            provider=self.provider,
            date=self.date,
            status__in=[self.Status.PENDING, self.Status.CONFIRMED]
        ).exclude(id=self.id)
        
        for appt in conflicts:
            if (self.start_time < appt.end_time and self.end_time > appt.start_time):
                raise ValidationError(
                    f"Time slot conflicts with existing appointment at "
                    f"{appt.start_time} - {appt.end_time}"
                )