from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Appointment
from .serializers import AppointmentSerializer, AppointmentCreateSerializer


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'provider', 'date']
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Appointment.objects.all()
        
        if hasattr(user, 'provider'):
            return Appointment.objects.filter(provider=user.provider)
        
        return Appointment.objects.filter(client=user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AppointmentCreateSerializer
        return AppointmentSerializer
    
    def perform_create(self, serializer):
        serializer.save(client=self.request.user)
    
    #Custom endpoint: PUT /api/appointments/1/confirm/
    @action(detail=True, methods=['put'])
    def confirm(self, request, pk=None):
        appointment = self.get_object()
        if not hasattr(request.user, 'provider') or appointment.provider != request.user.provider:
            return Response(
                {'error': 'Only the provider can confirm appointments'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        appointment.status = Appointment.Status.CONFIRMED
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    #Custom endpoint: PUT /api/appointments/1/cancel/
    @action(detail=True, methods=['put'])
    def cancel(self, request, pk=None):
        """Cancel appointment (client or provider)"""
        appointment = self.get_object()
        is_client = appointment.client == request.user
        is_provider = hasattr(request.user, 'provider') and appointment.provider == request.user.provider
        
        if not (is_client or is_provider):
            return Response(
                {'error': 'You can only cancel your own appointments'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        appointment.status = Appointment.Status.CANCELLED
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    #Custom endpoint: PUT /api/appointments/1/complete/
    @action(detail=True, methods=['put'])
    def complete(self, request, pk=None):

        appointment = self.get_object()

        if not hasattr(request.user, 'provider') or appointment.provider != request.user.provider:
            return Response(
                {'error': 'Only the provider can complete appointments'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        appointment.status = Appointment.Status.COMPLETED
        appointment.save()
        
        serializer = self.get_serializer(appointment)
        return Response(serializer.data)
    
    #Custom endpoint: GET /api/appointments/upcoming/
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        from datetime import date
        
        appointments = self.get_queryset().filter(
            date__gte=date.today(),
            status__in=[Appointment.Status.PENDING, Appointment.Status.CONFIRMED]
        ).order_by('date', 'start_time')
        
        serializer = self.get_serializer(appointments, many=True)
        return Response(serializer.data)
    
    #Custom endpoint: GET /api/appointments/past/
    @action(detail=False, methods=['get'])
    def past(self, request):
        from datetime import date
        
        appointments = self.get_queryset().filter(
            date__lt=date.today()
        ).order_by('-date', '-start_time')
        
        serializer = self.get_serializer(appointments, many=True)
        return Response(serializer.data)
