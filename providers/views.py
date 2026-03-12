from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from .utils import generate_time_slots
from .models import Provider, Service, WorkingHours
from .serializers import (
    ProviderSerializer, 
    ProviderCreateSerializer,
    ServiceSerializer,
    ServiceCreateSerializer,
    WorkingHoursSerializer
)
 


class ProviderViewSet(viewsets.ModelViewSet):
    queryset = Provider.objects.filter(is_active=True)
    serializer_class = ProviderSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'services', 'available_slots']:
            return [AllowAny()]
        return [IsAuthenticated()]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ProviderCreateSerializer
        return ProviderSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['get'])
    def services(self, request, pk=None):
        provider = self.get_object()
        services = provider.services.filter(is_active=True)
        serializer = ServiceSerializer(services, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def available_slots(self, request, pk=None):
        provider = self.get_object()
        date = request.query_params.get('date')
        service_id = request.query_params.get('service_id')
        
        if not date or not service_id:
            return Response(
                {'error': 'date and service_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            slots = generate_time_slots(provider, date, service_id)
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response({
            'provider': provider.name,
            'date': date,
            'service_id': service_id,
            'slots': slots
        })


class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['provider']
    search_fields = ['name', 'description']
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ServiceCreateSerializer
        return ServiceSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        name = self.request.query_params.get('name')
        if name:
            queryset = queryset.filter(name__icontains=name)
        
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        duration = self.request.query_params.get('duration')
        if duration:
            queryset = queryset.filter(duration=duration)
        
        return queryset


class WorkingHoursViewSet(viewsets.ModelViewSet):
    queryset = WorkingHours.objects.filter(is_active=True)
    serializer_class = WorkingHoursSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['provider', 'day_of_week']