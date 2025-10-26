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
- **DRF throttling** - Rate limiting

### Additional Packages

- **python-decouple** - Environment variable management
- **django-cors-headers** - CORS handling for frontend integration
- **drf-spectacular** - OpenAPI/Swagger documentation
- **Pillow** - Image processing for KYC documents

### Testing

- **pytest** - Testing framework
- **pytest-django** - Django integration for pytest
- **pytest-cov** - Code coverage reports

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

## Architecture (high level)

- API Layer: Django REST Framework serializers & viewsets
- Auth Layer: JWT token service, refresh tokens, bcrypt for password hashing
- Business Logic Layer: services handling account numbering and deposits
- Persistence Layer: PostgreSQL with Django ORM
- Rate Limiting: Middleware or API gateway (DRF throttling or nginx/rate-limit)

## Suggested Data Models (summary)

- User (customer / Bank Admin) — roles, credentials (bcrypt), profile
- Account — account_number, owner, type, balance, status
- KYCDocument — verified status, documents

## API Documentation

### Interactive Documentation 🎉

Smart Bank includes **interactive Swagger/OpenAPI documentation**!

- **Swagger UI**: http://localhost:8000/api/docs/
  - Test APIs directly from your browser
  - JWT authentication support
  - Request/Response examples
  - Organized by categories

## API Endpoints

### Base URL

- Development: `http://localhost:8000`
- All endpoints are prefixed with `/api/`

### Authentication Endpoints

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| POST | `/api/auth/register/` | Register new customer | Public |
| POST | `/api/auth/login/` | Login and obtain JWT tokens | Public |
| POST | `/api/auth/token/refresh/` | Refresh access token | Public |
| GET | `/api/auth/profile/` | Get current user profile | Required ✅ |
| PUT | `/api/auth/profile/` | Update user profile | Required ✅ |
| PATCH | `/api/auth/profile/` | Partial update user profile | Required ✅ |
| POST | `/api/auth/kyc/upload/` | Upload KYC documents | Required ✅ |

### Account Endpoints (Customer)

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| POST | `/api/accounts/` | Create new account | Customer ✅ |
| GET | `/api/accounts/` | List all your accounts | Customer ✅ |
| GET | `/api/accounts/{account_number}/` | Get specific account details | Customer ✅ |
| PUT | `/api/accounts/{account_number}/` | Update account details | Customer ✅ |
| PATCH | `/api/accounts/{account_number}/` | Partial update account | Customer ✅ |
| DELETE | `/api/accounts/{account_number}/` | Delete account (close) | Customer ✅ |
| GET | `/api/accounts/{account_number}/balance/` | Get account balance | Customer ✅ |

### Admin Endpoints - User Management

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| GET | `/api/admin/users/` | List all users | Admin Only 🔒 |
| GET | `/api/admin/users/{id}/` | Get user details | Admin Only 🔒 |
| PATCH | `/api/admin/users/{id}/status/` | Activate/Deactivate user | Admin Only 🔒 |
| POST | `/api/admin/users/{id}/verify-kyc/` | Verify user KYC documents | Admin Only 🔒 |

### Admin Endpoints - Account Management

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| GET | `/api/admin/accounts/` | List all accounts | Admin Only 🔒 |
| GET | `/api/admin/accounts/{account_number}/` | Get account details | Admin Only 🔒 |
| POST | `/api/admin/accounts/{account_number}/approve/` | Approve/Reject account | Admin Only 🔒 |
| PATCH | `/api/admin/accounts/{account_number}/status/` | Update account status | Admin Only 🔒 |

### Quick Reference - Common Workflows

#### Customer Registration Flow
```
1. POST /api/auth/register/          → Create account
2. POST /api/auth/login/             → Get tokens
3. POST /api/auth/kyc/upload/        → Upload KYC
4. POST /api/accounts/               → Create bank account (pending)
5. (Wait for admin approval)
6. GET /api/accounts/                → Check account status
```

#### Admin Approval Flow
```
1. POST /api/auth/login/                           → Admin login
2. GET /api/admin/users/                          → View users
3. POST /api/admin/users/{id}/verify-kyc/         → Verify KYC
4. GET /api/admin/accounts/                       → View accounts
5. POST /api/admin/accounts/{number}/approve/     → Approve account
```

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

# Database Configuration
DB_NAME=smartbank_db
DB_USER=smartbank_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432

# JWT Settings
JWT_SECRET_KEY=your-jwt-secret-key-here
JWT_ACCESS_TOKEN_LIFETIME=60  # minutes
JWT_REFRESH_TOKEN_LIFETIME=1440  # minutes (24 hours)

# Security Settings
BCRYPT_ROUNDS=12

# Rate Limiting
RATE_LIMIT_ANON=100/hour
RATE_LIMIT_USER=1000/hour

```

#### PostgreSQL Connection in Django settings.py

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME"),
        "USER": config("DB_USER"),
        "PASSWORD": config("DB_PASSWORD"),
        "HOST": config("DB_HOST"),
        "PORT": config("DB_PORT"),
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

- **API Root**: `http://localhost:8000/api/`
- **Admin Panel**: `http://localhost:8000/admin/`
- **Swagger Documentation**: `http://localhost:8000/api/docs/` ⭐

### Step 11: Deactivate Virtual Environment (when done)

```bash
deactivate
```

## Project Structure

```
smartbank/
│
├── backend/              # Main project directory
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

Smart Bank includes simple, easy-to-understand tests for beginners.

### What We Test

1. **Unit Tests** - Test models and business logic

   - User creation
   - Account creation
   - Unique constraints

2. **Integration Tests** - Test API endpoints

   - User registration
   - User login
   - Account operations

3. **Performance Tests** - Test system speed
   - Creating multiple accounts quickly

### Setup Testing (First Time Only)

Install testing packages:

```bash
# Make sure virtual environment is activated
.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate      # macOS/Linux

# Install testing packages
pip install pytest pytest-django pytest-cov
```

### Running Tests - Step by Step

#### Step 1: Run All Tests (Recommended for Beginners)

```bash
# Simple way - using Django
python manage.py test

# Or using pytest (shows more details)
pytest
```

#### Step 2: Run Specific Test Categories

```bash
# Run only Unit Tests (models)
pytest banking/tests.py::UserModelTests
pytest banking/tests.py::AccountModelTests

# Run only Integration Tests (API endpoints)
pytest banking/tests.py::AuthenticationAPITests
pytest banking/tests.py::AccountAPITests

# Run only Performance Tests
pytest banking/tests.py::PerformanceTests
```

#### Step 3: Check Code Coverage

```bash
# Run tests with coverage report
pytest --cov=banking

# Generate detailed HTML report
pytest --cov=banking --cov-report=html

# Open the report (Windows)
start htmlcov\index.html

# Open the report (macOS/Linux)
open htmlcov/index.html
```

### Understanding Test Results

**✅ PASSED** - Test succeeded  
**❌ FAILED** - Test failed (check the error message)  
**Coverage** - Shows how much of your code is tested (aim for 70%+)

### Test File Structure

```
banking/tests.py
├── UserModelTests         # Test user creation, validation
├── AccountModelTests      # Test account creation, unique numbers
├── AuthenticationAPITests # Test register, login endpoints
├── AccountAPITests        # Test account API endpoints
└── PerformanceTests       # Test system speed
```

### Quick Testing Commands

```bash
# 1. Run all tests (fastest)
python manage.py test

# 2. Run all tests with details
pytest -v

# 3. Run tests with coverage
pytest --cov=banking

# 4. Run a specific test
pytest banking/tests.py::UserModelTests::test_create_customer
```

### Common Test Issues & Solutions

#### Issue 1: "AssertionError: 400 != 201" (Account creation failed)

**What it means**: API returned error (400) instead of success (201)

**Common causes**:

- KYC documents not uploaded
- Missing required fields
- Validation errors

**Fix**: Make sure test user has complete KYC:

```python
user.kyc_document_type = "Aadhaar"
user.kyc_document_number = "123456789012"
user.kyc_verified = True
user.save()
```

#### Issue 2: "AssertionError: 4 != 1" (Wrong number of accounts)

**What it means**: Found 4 accounts but expected 1

**Common causes**:

- Data from previous tests not cleaned up
- Tests sharing same database

**Fix**: Tests are now isolated with unique usernames and mobile numbers

#### Issue 3: Database integrity error (mobile/KYC duplicate)

**What it means**: Trying to create duplicate mobile number or KYC number

**Common causes**:

- Mobile numbers in tests conflict
- KYC numbers not unique

**Fix**: Use unique values in tests:

```python
mobile_number = f"+91{9000000000 + i}"  # Unique for each test
kyc_number = f"100000000{i:03d}"       # Unique KYC
```

#### Issue 4: Coverage shows 0%

**What it means**: Tests ran but didn't check your actual code

**Fix**: This is normal if tests failed. Fix test failures first, then check coverage.

#### Issue 5: Tests fail with database error

**Fix**: Make sure PostgreSQL is running

```bash
# Check PostgreSQL status
psql -U postgres -c "SELECT version();"
```

#### Issue 6: Import errors

**Fix**: Make sure virtual environment is activated

```bash
.\.venv\Scripts\Activate.ps1  # Windows
```

#### Issue 7: Tests are slow

**Fix**: Use pytest for faster testing

```bash
pytest  # Faster than python manage.py test
```

### What Each Test Does (Beginner Guide)

1. **test_create_customer** - Checks if we can create a new user
2. **test_mobile_number_must_be_unique** - Ensures no duplicate mobile numbers
3. **test_create_saving_account** - Checks if we can create a bank account
4. **test_account_number_is_unique** - Ensures each account gets unique number
5. **test_user_registration** - Tests the registration API endpoint
6. **test_user_login** - Tests the login API endpoint
7. **test_create_account** - Tests creating account via API
8. **test_list_accounts** - Tests getting list of accounts
9. **test_create_multiple_accounts_quickly** - Tests system performance

### Best Practices

1. **Always run tests before committing code**

   ```bash
   pytest
   ```

2. **Check coverage regularly**

   ```bash
   pytest --cov=banking
   ```

3. **Write tests for new features**

   - Copy existing test structure
   - Follow the naming pattern: `test_what_it_does`

4. **Keep tests simple**
   - One test = one thing to check
   - Use clear test names
