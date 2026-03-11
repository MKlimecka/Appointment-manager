from rest_framework import serializers
from .models import Provider, Service, WorkingHours

class ServiceSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.name', read_only=True)
    class Meta:
        model = Service
        fields = ['id', 'name', 'description', 'duration', 'price', 
                  'is_active', 'provider', 'provider_name']
        read_only_fields = ['id']

class WorkingHoursSerializer(serializers.ModelSerializer):
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)
    class Meta:
        model = WorkingHours
        fields = ['id', 'day_of_week', 'day_name', 'start_time', 
                  'end_time', 'is_active']
        read_only_fields = ['id']

class ProviderSerializer(serializers.ModelSerializer):
    services = ServiceSerializer(many=True, read_only=True)
    working_hours = WorkingHoursSerializer(many=True, read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        services = ServiceSerializer(many=True, read_only=True)
        working_hours = WorkingHoursSerializer(many=True, read_only=True)
        model = Provider
        fields = ['id', 'name', 'description', 'address', 
                  'is_active', 'user_email', 'services', 'working_hours', 
                  'created_at']
        read_only_fields = ['id', 'created_at']

class ProviderCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Provider
        fields = ['name', 'description', 'address']

class ServiceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ['id', 'name', 'description', 'duration', 'price', 
                  'is_active', 'provider']
        read_only_fields = ['id']