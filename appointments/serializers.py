from rest_framework import serializers
from .models import Appointment
from providers.serializers import ServiceSerializer

class AppointmentSerializer(serializers.ModelSerializer):
    client_email = serializers.EmailField(source='client.email', read_only=True)
    provider_name = serializers.CharField(source='provider.business_name', read_only=True)
    service_details = ServiceSerializer(source='service', read_only=True)
    
    class Meta:
        model = Appointment
        fields = ['id', 'provider', 'provider_name', 'client', 'client_email',
                  'service', 'service_details', 'date', 'start_time', 'end_time',
                  'status', 'notes', 'created_at', 'updated_at']
        read_only_fields = ['id', 'end_time', 'created_at', 'updated_at']
    
    def validate(self, data):
        instance = Appointment(**data)
        instance.clean()
        return data

class AppointmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['provider', 'service', 'date', 'start_time', 'notes']
    
    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)