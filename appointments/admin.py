from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['client', 'provider', 'service', 'date', 'start_time', 'status']
    list_filter = ['status', 'date', 'provider']
    search_fields = ['client__email', 'provider__business_name']
    date_hierarchy = 'date'