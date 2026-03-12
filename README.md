#  Appointment Manager API

A production-ready REST API for appointment booking systems built with Django REST Framework. Designed for service providers like hair salons, clinics, therapists, and consultants.

##  Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Database Setup](#-database-setup)
- [API Documentation](#-api-documentation)
- [Usage Examples](#-usage-examples)
- [Project Structure](#-project-structure)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)

---

##  Features

### Core Functionality
-  **JWT Authentication** - Secure token-based authentication with access/refresh tokens
-  **Multi-role Authorization** - Client, Provider, and Admin roles with granular permissions
-  **Smart Appointment Booking** - Real-time conflict detection and validation
-  **Dynamic Time Slot Generation** - Automatic calculation of available appointment slots
-  **Multi-provider Support** - Multiple service providers with individual schedules
-  **Service Catalog** - Flexible service management with duration and pricing

### Advanced Features
-  **Automatic End Time Calculation** - Based on service duration
-  **Conflict Prevention** - Validates overlapping appointments using interval mathematics
-  **Status Workflow** - PENDING → CONFIRMED → COMPLETED/CANCELLED
-  **Advanced Filtering** - Search by provider, service, date, price range, duration
-  **Admin Dashboard** - Full-featured Django admin panel
-  **CORS Support** - Ready for frontend integration
-  **RESTful Design** - Clean, predictable API endpoints

---

##  Tech Stack

**Backend Framework:**
- Python 3.12
- Django 6.0.3
- Django REST Framework 3.15

**Database:**
- PostgreSQL 16+

**Authentication & Security:**
- djangorestframework-simplejwt - JWT tokens
- Djoser - User management endpoints
- PBKDF2 password hashing (600,000 iterations)

**Additional Tools:**
- django-filter - Advanced filtering capabilities
- django-cors-headers - CORS support
- django-environ - Environment configuration
- psycopg2-binary - PostgreSQL adapter
- Faker - Test data generation

---

##  Installation

### Prerequisites
- Python 3.12+
- PostgreSQL 16+
- pip
- Virtual environment (recommended)

### Quick Start
```bash
# Clone the repository
git clone https://github.com/MKlimecka/Appointment-manager

# Create and activate virtual environment
python -m venv venv

# Windows
venv\\Scripts\\Activate.ps1

# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# Set up database (see Database Setup section)

# Run migrations
python manage.py migrate

# (Optional) Seed database with sample data
python manage.py seed

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

The API will be available at `http://localhost:8000`

---

##  Database Setup

### PostgreSQL Installation

**Windows:**
1. Download PostgreSQL from [postgresql.org](https://www.postgresql.org/download/windows/)
2. Run installer and follow setup wizard
3. Remember the password you set for `postgres` user

**macOS:**
```bash
brew install postgresql@16
brew services start postgresql@16
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### Configure Environment Variables

Edit `.env` file:
```env
# Database Configuration
DB_NAME=appointment_manager
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432

# Django Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True
ENVIRONMENT=dev

# CORS
CORS_ALLOW_ALL_ORIGINS=True
```

### Verify Connection
```bash
# Test database connection
python manage.py dbshell

# If successful, you'll see PostgreSQL prompt
appointment_manager=#
```

---

##  API Documentation

### Interactive API Docs

Once the server is running, access interactive API documentation:

- **Swagger UI:** `http://localhost:8000/api/schema/swagger/`
- **ReDoc:** `http://localhost:8000/api/schema/redoc/`
- **Admin Panel:** `http://localhost:8000/admin/`

### Quick Demo

**Test the key feature - dynamic slot generation:**
```
http://localhost:8000/api/providers/1/available_slots/?date=2026-03-20&service_id=1
```

This endpoint demonstrates the core algorithm - generating available time slots based on:
- Provider's working hours
- Service duration
- Existing appointments (conflicts marked as unavailable)

### Base URL
```
Development: http://localhost:8000/api/
Production: 
```

### Main Endpoints

**Authentication:**
- `POST /api/auth/users/` - Register new user
- `POST /api/auth/jwt/create/` - Login (get JWT tokens)
- `POST /api/auth/jwt/refresh/` - Refresh access token
- `GET /api/auth/users/me/` - Get current user profile

**Providers:**
- `GET /api/providers/` - List all active providers (public)
- `GET /api/providers/{id}/` - Get provider details (public)
- `GET /api/providers/{id}/services/` - Get provider's services (public)
- `GET /api/providers/{id}/available_slots/` - Get available time slots (public)

**Services:**
- `GET /api/services/` - List all services (public)
- `GET /api/services/?search=haircut` - Search services (public)
- `GET /api/services/?min_price=100&max_price=200` - Filter by price (public)

**Appointments:**
- `GET /api/appointments/` - List appointments (authenticated, role-filtered)
- `POST /api/appointments/` - Create appointment (authenticated)
- `PUT /api/appointments/{id}/confirm/` - Confirm appointment (provider only)
- `PUT /api/appointments/{id}/cancel/` - Cancel appointment (client/provider)
- `GET /api/appointments/upcoming/` - Get upcoming appointments

---

##  Usage Examples

### 1. Register & Login
```bash
# Register
curl -X POST http://localhost:8000/api/auth/users/ \\
  -H "Content-Type: application/json" \\
  -d '{
    "email": "user@example.com",
    "username": "johndoe",
    "password": "securepass123"
  }'

# Login
curl -X POST http://localhost:8000/api/auth/jwt/create/ \\
  -H "Content-Type: application/json" \\
  -d '{
    "email": "user@example.com",
    "password": "securepass123"
  }'

# Response:
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### 2. Check Available Slots
```bash
# No authentication required
curl http://localhost:8000/api/providers/1/available_slots/?date=2026-03-20&service_id=1
```

### 3. Book Appointment
```bash
curl -X POST http://localhost:8000/api/appointments/ \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "provider": 1,
    "service": 1,
    "date": "2026-03-20",
    "start_time": "10:00",
    "notes": "First visit"
  }'
```

---

##  Project Structure
```
appointment-manager/
├── appointment_manager/          # Project configuration
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py              # Shared settings
│   │   ├── dev.py               # Development settings
│   │   └── prod.py              # Production settings
│   ├── urls.py                  # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
│
├── users/                        # User management app
│   ├── models.py                # Custom User model with roles
│   ├── serializers.py           # User serializers
│   ├── admin.py                 # User admin configuration
│   └── migrations/
│
├── providers/                    # Provider management app
│   ├── models.py                # Provider, Service, WorkingHours
│   ├── serializers.py           # Provider serializers (read/write separation)
│   ├── views.py                 # Provider ViewSets with custom actions
│   ├── utils.py                 # Time slot generation algorithm
│   ├── admin.py                 # Provider admin
│   ├── management/
│   │   └── commands/
│   │       └── seed.py          # Database seeding command
│   └── migrations/
│
├── appointments/                 # Appointment management app
│   ├── models.py                # Appointment model with auto-calculation
│   ├── serializers.py           # Appointment serializers
│   ├── views.py                 # Appointment ViewSets with status actions
│   ├── admin.py                 # Appointment admin
│   └── migrations/
│
├── venv/                        # Virtual environment (gitignored)
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

---

##  Testing

### Seed Database

Generate sample data for testing:
```bash
python manage.py seed
```

**This creates:**
- 3 Providers (Anna, Kasia, Marta)
- 20 Clients (random Polish names using Faker)
- 18 Services (6 services per provider)
- Working hours (Mon-Fri: 9-18, Sat: 9-14)
- ~100 Random appointments

**Test Credentials:**
```
Providers: 
  - anna@salon.com / password123
  - kasia@salon.com / password123
  - marta@salon.com / password123

Clients: 
  - All clients use password: password123
```

---

##  Roadmap

### ✅ Phase 1: Core API (COMPLETED)
- [x] Custom User model with roles
- [x] Provider, Service, WorkingHours models
- [x] Appointment model with auto-calculation
- [x] JWT authentication with Djoser
- [x] RESTful endpoints with ViewSets
- [x] Dynamic time slot generation algorithm
- [x] Conflict detection and validation
- [x] Role-based permissions
- [x] Admin panel configuration
- [x] Database seeding command
- [x] API documentation (Swagger/ReDoc)

###  Phase 2: Enhancement (IN PROGRESS)
- [x] **Pagination** - Implement page-based pagination for list endpoints
- [ ] **Automated Tests** - Unit tests and API integration tests
  - Model tests (validation, auto-calculation)
  - ViewSet tests (permissions, custom actions)
  - Algorithm tests (slot generation, conflict detection)
  - Authentication tests (JWT flow)

###  Phase 3: Production Deployment (PLANNED)
- [ ] **Environment Configuration** - Production settings optimization
- [ ] **Static Files** - Configure WhiteNoise or S3
- [ ] **Logging** - Implement structured logging
- [ ] **Error Tracking** - Sentry integration
- [ ] **Performance** - Query optimization, caching strategy
- [ ] **Security Audit** - Security headers, rate limiting
- [ ] **CI/CD** - GitHub Actions workflow
- [ ] **Deployment** - Deploy to Render.com or Railway.app
- [ ] **Domain & SSL** - Custom domain with HTTPS

###  Phase 4: Frontend (FUTURE)
- [ ] **React Frontend** - Modern appointment booking flow
  - Provider listing and search
  - Service catalog with filters
  - Interactive calendar for slot selection
  - User authentication (login/register)
  - Appointment management dashboard
  - Provider schedule management
- [ ] **Real-time Updates** - WebSocket for live availability

---

##  Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
---

##  License

This project is licensed under the MIT License.
```

##  Author

**MKlimecka**

---

##  Acknowledgments

- Django and Django REST Framework communities
- PostgreSQL for robust database management
- Contributors and open-source projects that made this possible
