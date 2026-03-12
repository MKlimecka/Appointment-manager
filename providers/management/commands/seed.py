from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from providers.models import Provider, Service, WorkingHours
from appointments.models import Appointment
from faker import Faker
from datetime import date, time, timedelta
import random

fake = Faker("pl_PL")
User = get_user_model()


class Command(BaseCommand):
    help = "Seed database with salon data"

    def handle(self, *args, **kwargs):
        
        self.stdout.write("Cleaning database...")
        
        app_count = Appointment.objects.count()
        service_count = Service.objects.count()
        
        Appointment.objects.all().delete()
        Service.objects.all().delete()
        WorkingHours.objects.all().delete()
        Provider.objects.all().delete()
        User.objects.exclude(is_superuser=True).delete()  # Keep superuser!
        
        self.stdout.write(self.style.WARNING(
            f"Deleted: {app_count} appointments, {service_count} services"
        ))
        
        
        self.stdout.write("Creating providers...")
        
        provider_names = ["Anna", "Kasia", "Marta"]
        providers = []
        
        for name in provider_names:
            user = User.objects.create_user(
                email=f"{name.lower()}@salon.com",
                username=name.lower(),
                password="password123",
                role="PROVIDER"
            )
            
            provider = Provider.objects.create(
                user=user,
                name=name,
                description="Fryzjerka",
                address="Beauty Hair Salon"
            )
            
            providers.append(provider)
        
        self.stdout.write(self.style.SUCCESS(f"Created {len(providers)} providers"))
        
        self.stdout.write("Creating clients...")
        
        clients = []
        
        for _ in range(20):
            first = fake.first_name()
            last = fake.last_name()
            
            client = User.objects.create_user(
                email=f"{first.lower()}.{last.lower()}@mail.com",
                username=f"{first.lower()}{random.randint(100, 999)}",
                password="password123",
                role="CLIENT",
                phone = f"+48{random.randint(100000000, 999999999)}"
            )
            
            clients.append(client)
        
        self.stdout.write(self.style.SUCCESS(f"Created {len(clients)} clients"))
        
        self.stdout.write("Creating services...")
        
        services_data = [
            ("Strzyżenie damskie", 45, 120),
            ("Strzyżenie + modelowanie", 60, 150),
            ("Koloryzacja", 120, 350),
            ("Balayage", 150, 450),
            ("Botoks na włosy", 90, 220),
            ("Regeneracja keratynowa", 120, 300),
        ]
        
        services = []
        
        for provider in providers:
            for name, duration, price in services_data:
                service = Service.objects.create(
                    provider=provider,
                    name=name,
                    description=f"{name} z użyciem profesjonalnej kosmetyki",
                    duration=duration,
                    price=price
                )
                services.append(service)
        
        self.stdout.write(self.style.SUCCESS(f"Created {len(services)} services"))
        
        self.stdout.write("Creating working hours...")
        
        for provider in providers:
            # Monday-Friday: 9:00-18:00
            for day in range(0, 5):
                WorkingHours.objects.create(
                    provider=provider,
                    day_of_week=day,
                    start_time=time(9, 0),
                    end_time=time(18, 0)
                )
            
            # Saturday: 9:00-14:00
            WorkingHours.objects.create(
                provider=provider,
                day_of_week=5,
                start_time=time(9, 0),
                end_time=time(14, 0)
            )
        
        self.stdout.write(self.style.SUCCESS(
            f"Created working hours for {len(providers)} providers"
        ))
        
        self.stdout.write("Creating appointments...")
        
        today = date.today()
        created = 0
        attempts = 0
        max_attempts = 200
        
        while created < 100 and attempts < max_attempts:
            attempts += 1
            
            provider = random.choice(providers)
            provider_services = Service.objects.filter(provider=provider)
            service = random.choice(provider_services)
            client = random.choice(clients)
            
            appointment_date = today + timedelta(days=random.randint(1, 30))
            
            start_hour = random.randint(9, 16)
            start_minute = random.choice([0, 15, 30, 45])
            
            try:
                Appointment.objects.create(
                    provider=provider,
                    client=client,
                    service=service,
                    date=appointment_date,
                    start_time=time(start_hour, start_minute),
                    status=random.choice(["PENDING", "CONFIRMED"])
                )
                created += 1
            except Exception:
                continue
        
        self.stdout.write(self.style.SUCCESS(f"Created {created} appointments"))
        
        self.stdout.write("\\n" + "="*50)
        self.stdout.write(self.style.SUCCESS("DATABASE SEEDED SUCCESSFULLY!"))
        self.stdout.write("="*50)
        self.stdout.write(f"Providers: {len(providers)}")
        self.stdout.write(f"Clients: {len(clients)}")
        self.stdout.write(f"Services: {len(services)}")
        self.stdout.write(f"Appointments: {created}")
        self.stdout.write("\\nTest credentials:")
        self.stdout.write("Providers: anna@salon.com, kasia@salon.com, marta@salon.com")
        self.stdout.write("Password: password123")
        self.stdout.write("="*50 + "\\n")