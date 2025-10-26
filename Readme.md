# Smart bank - Modular Banking Backend System

## Table of Contents

- [Overview](#overview)
- [Technologies Used](#technologies-used)
- [Objective](#objective)
- [Actors](#actors)
- [Key Features](#key-features)
- [Primary Use Case — Account Creation](#primary-use-case--account-creation)
- [Architecture](#architecture-high-level)
- [Suggested Data Models](#suggested-data-models-summary)
- [API Endpoints](#api-endpoints)
- [Security Considerations](#security-considerations)
- [Prerequisites](#prerequisites)
- [Environment & Setup](#environment--setup)
- [Project Structure](#project-structure)
- [Application Flow](#application-flow)
- [Testing](#testing)

## Overview

Smart bank is a modular, secure, and scalable backend system for core banking operations built with Python 3.12.3 and Django 4.2.7. It focuses on maintainable modules, strong security, auditability, and role-based access.

## Technologies Used

### Backend Framework

- **Python 3.12.3** - Programming language
- **Django 4.2.7** - Web framework
- **Django REST Framework (DRF)** - RESTful API development

### Database

- **PostgreSQL 14+** - Production database
- **psycopg2** - PostgreSQL adapter for Python

### Authentication & Security

- **djangorestframework-simplejwt** - JWT authentication
- **bcrypt** - Password hashing
- **django-ratelimit** or **DRF throttling** - Rate limiting

### Additional Packages

- **python-dotenv** - Environment variable management
- **django-cors-headers** - CORS handling (if frontend separate)
- **gunicorn** - Production WSGI server
- **whitenoise** - Static file serving

## Objective

To build a secure, scalable backend system that supports core banking operations while providing clear audit trails and strict access controls.

## Actors

- Customer
- Bank Admin

## Key Features

- Single Django app for Account Management
- RESTful API endpoints (Django REST Framework)
- JWT-based authentication
- Password hashing with bcrypt
- Rate limiting per-IP and per-user
- Role-based access control (RBAC)
- Input validation and sanitization

## Primary Use Case — Account Creation

Trigger: Customer requests a new account

Flow:

1. Customer chooses account type (saving, current, FD)
2. System validates initial deposit and KYC inputs
3. System generates a unique account number
4. Account is created and initial balance recorded

Edge cases handled:

- Insufficient initial deposit
- Duplicate/fraud checks
- Invalid inputs sanitized and rejected

## Architecture (high level)

- API Layer: Django REST Framework serializers & viewsets
- Auth Layer: JWT token service, refresh tokens, bcrypt for password hashing
- Business Logic Layer: services handling account numbering and deposits
- Persistence Layer: PostgreSQL with Django ORM
- Rate Limiting: Middleware or API gateway (DRF throttling or nginx/rate-limit)

## Suggested Data Models (summary)

- User (customer / staff) — roles, credentials (bcrypt), profile
- Account — account_number, owner, type, balance, status
- KYCDocument — verified status, documents

## API Endpoints

### Base URL

- Development: `http://localhost:8000`

### Authentication Endpoints

- `POST /api/auth/register/` — Register new customer
- `POST /api/auth/login/` — Login and obtain JWT access & refresh tokens
- `POST /api/auth/token/refresh/` — Refresh access token
- `POST /api/auth/logout/` — Logout (invalidate tokens)
- `GET /api/auth/profile/` — Get current user profile
- `PUT /api/auth/profile/` — Update user profile

### Account Endpoints

- `POST /api/accounts/` — Create new account (Customer)
- `GET /api/accounts/` — List all accounts owned by user
- `GET /api/accounts/{account_number}/` — Retrieve specific account details
- `PUT /api/accounts/{account_number}/` — Update account details
- `GET /api/accounts/{account_number}/balance/` — Get account balance
- `PATCH /api/accounts/{account_number}/status/` — Activate/Deactivate account (Admin only)

### Admin Endpoints

- `GET /api/admin/users/` — List all users (Admin only)
- `GET /api/admin/users/{id}/` — Get user details (Admin only)
- `PATCH /api/admin/users/{id}/status/` — Activate/Deactivate user (Admin only)
- `GET /api/admin/accounts/` — List all accounts (Admin only)
- `POST /api/admin/accounts/{account_number}/approve/` — Approve account (Admin only)

## Security Considerations

- JWT tokens with appropriate expiration and refresh strategy
- Password hashing using bcrypt (not plain PBKDF without bcrypt configuration)
- Input validation & sanitization on all endpoints (DRF serializers)
- Rate limiting and IP throttling to mitigate brute force / abuse
- Role-based access control enforced at view/serializer and service layers
- Secure storage of secrets (use environment variables / vault)
- Transport security: TLS-only in production

## Prerequisites

- Python 3.12.3 or higher
- PostgreSQL 14+ installed and running
- pip (Python package manager)
- Git

## Environment & Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/smartbank.git
cd smartbank
```

### Step 2: Install PostgreSQL

#### Windows

1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Run the installer and follow the setup wizard
3. Remember the password you set for the `postgres` user
4. PostgreSQL service should start automatically

#### macOS

```bash
brew install postgresql@14
brew services start postgresql@14
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Step 3: Create PostgreSQL Database

#### Access PostgreSQL

```bash
# Windows (Command Prompt or PowerShell)
psql -U postgres

# macOS/Linux
sudo -u postgres psql
```

#### Create Database and User

```sql
CREATE DATABASE smartbank_db;
CREATE USER smartbank_user WITH PASSWORD 'your_secure_password';
ALTER ROLE smartbank_user SET client_encoding TO 'utf8';
ALTER ROLE smartbank_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE smartbank_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE smartbank_db TO smartbank_user;
\q
```

### Step 4: Create Virtual Environment

#### Windows (PowerShell)

```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Windows (Command Prompt)

```cmd
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.venv\Scripts\activate.bat
```

#### macOS/Linux

```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate
```

### Step 5: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install required packages
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project root directory:

```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

Edit the `.env` file with your configuration:

```env
# Django Settings
SECRET_KEY=your-secret-key-here-generate-a-long-random-string
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration
DATABASE_NAME=smartbank_db
DATABASE_USER=smartbank_user
DATABASE_PASSWORD=your_secure_password
DATABASE_HOST=localhost
DATABASE_PORT=5432

# JWT Settings
JWT_SECRET_KEY=your-jwt-secret-key-here
JWT_ACCESS_TOKEN_LIFETIME=60  # minutes
JWT_REFRESH_TOKEN_LIFETIME=1440  # minutes (24 hours)

# Security Settings
BCRYPT_ROUNDS=12

# Rate Limiting
RATE_LIMIT_ANON=100/hour
RATE_LIMIT_USER=1000/hour

# Email Configuration (optional for now)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

#### PostgreSQL Connection in Django settings.py

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DATABASE_NAME', 'smartbank_db'),
        'USER': os.getenv('DATABASE_USER', 'smartbank_user'),
        'PASSWORD': os.getenv('DATABASE_PASSWORD', ''),
        'HOST': os.getenv('DATABASE_HOST', 'localhost'),
        'PORT': os.getenv('DATABASE_PORT', '5432'),
    }
}
```

### Step 7: Run Migrations

```bash
# Create migration files for all apps
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate
```

### Step 8: Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

Follow the prompts to enter:

- Username
- Email address
- Password

### Step 9: Run Development Server

```bash
python manage.py runserver
```

The server will start at `http://localhost:8000`

### Step 10: Verify Installation

Open your browser and navigate to:

- API Root: `http://localhost:8000/api/`
- Admin Panel: `http://localhost:8000/admin/`
- API Documentation (if configured): `http://localhost:8000/api/docs/`

### Step 11: Deactivate Virtual Environment (when done)

```bash
deactivate
```

## Project Structure

```
smartbank/
│
├── smartbank/              # Main project directory
│   ├── __init__.py
│   ├── settings.py        # Django settings
│   ├── urls.py            # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
│
├── banking/               # Single banking app for all functionality
│   ├── __init__.py
│   ├── models.py          # User, Account, KYCDocument models
│   ├── views.py           # API viewsets
│   ├── serializers.py     # DRF serializers
│   ├── urls.py            # URL routing
│   ├── services.py        # Business logic
│   ├── permissions.py     # Custom permissions for RBAC
│   ├── admin.py           # Django admin configuration
│   ├── apps.py
│   └── tests.py           # Test cases
│
├── .env                   # Environment variables (not in git)
├── .env.example           # Environment template
├── .gitignore
├── requirements.txt       # Python dependencies
├── manage.py              # Django management script
└── README.md
```

## Application Flow

### 1. Customer Registration Flow

```
Customer → POST /api/auth/register/
         → System validates input
         → Password hashed with bcrypt
         → User created in database
         → JWT tokens generated
         → Response with tokens + user data
```

### 2. Customer Login Flow

```
Customer → POST /api/auth/login/
         → System validates credentials
         → Password verified against hash
         → JWT access & refresh tokens generated
         → Response with tokens
```

### 3. Account Creation Flow

```
Customer → POST /api/accounts/ (with JWT token)
         → System validates JWT token
         → Validates account type & initial deposit
         → Generates unique account number
         → Creates account in database
         → Records initial balance
         → Response with account details
```

### 4. Admin Account Management Flow

```
Admin → POST /api/admin/accounts/{account_number}/approve/
      → System validates admin role
      → Updates account status
      → Notification sent to customer
      → Response with updated account
```

## Testing

### Run All Tests

```bash
python manage.py test
```

### Run Tests for Specific App

```bash
python manage.py test banking
```
