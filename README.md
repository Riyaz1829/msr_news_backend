# MSR News Backend

A REST API backend for **MSR News**, a hyperlocal Telugu news platform. Built using Python and FastAPI.

## About the Project

MSR News aims to deliver local news updates to users based on their locations.

The backend provides APIs and services for user authentication, user management, reporter onboarding, OTP verification, password recovery, Redis caching and news feeds.

## Technologies Used

- Python 3.13
- FastAPI
- SQLAlchemy
- Pydantic
- PostgreSQL – planned production database integration
- SQLite – current local database setup
- Redis – OTP storage, rate limiting and caching
- JWT authentication
- Password hashing
- Docker – Redis development environment

## Project Structure

```text
msr_news_backend/
|
|-- app/
|   |-- core/
|   |   |-- config.py
|   |   |-- redis.py
|   |   |-- security.py
|   |
|   |-- database/
|   |   |-- async_session.py
|   |   |-- base.py
|   |   |-- session.py
|   |
|   |-- modules/
|   |   |-- auth/
|   |   |-- community/
|   |   |-- kyc/
|   |   |-- locations/
|   |   |-- mock/
|   |   |-- notifications/
|   |   |-- reporters/
|   |   |-- users/
|   |
|   |-- schemas/
|   |-- services/
|   |-- main.py
|
|-- tests/
|-- requirements.txt
|-- .gitignore
|-- README.md
```

## Features and Modules

### 1. User Module

The User module has been implemented in the earlier development work.

It includes:

- User registration
- Login using email or mobile number
- JWT access-token authentication
- Password hashing and verification
- User profile retrieval and update
- Change-password functionality
- Forgot-password functionality
- Password-reset functionality

### 2. Reporter Module

Reporter onboarding and authentication are under development.

Implemented foundations include:

- Reporter email OTP generation and verification
- Reporter mobile OTP generation and verification
- Separate OTP verification for email and mobile
- Redis-based OTP storage
- HMAC-SHA256 OTP hashing
- Five-minute OTP expiry
- Maximum five verification attempts
- One-time verification markers
- Email and mobile verification checks for registration
- Previous OTP invalidation when a new OTP is generated
- Reporter logout and session-token revocation
- Reporter authenticated profile endpoint based on JWT claims
- Password-reset OTP verification
- Secure password-reset token generation
- Hashed reset-token storage in Redis
- Ten-minute reset-token expiry
- Single-use reset-token consumption

**Database dependency:** Reporter account lookup, profile persistence, registration, KYC and actual password updates require the Reporter database schema and integration from the database team.

Some Reporter routes are registered but currently return a pending-integration response. They should not be considered fully functional APIs yet.

### 3. OTP Services

- Six-digit OTP generation
- Redis-based OTP storage
- OTP verification
- OTP expiry
- Maximum verification attempts
- One-time verification markers
- OTP invalidation
- Redis-based rate limiting

### 4. OTP Rate Limiting

- Redis-based request counters
- Maximum five OTP requests per hour per identifier and channel
- Separate rate-limit channels
- HTTP 429 response when the request limit is exceeded
- Atomic Redis operations

### 5. Email and SMS Services

Development services include:

- Mock email OTP delivery
- Mock password-reset email delivery
- Mock MSG91 SMS service
- Development OTP output in the backend terminal

Real email and SMS provider integration is pending configuration.

### 6. Redis Caching

- Redis connection management
- Cache data storage and retrieval
- Cache deletion
- Configurable cache expiration

### 7. Mock News Feed

- Home feed API
- Mock news articles
- Pagination support

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Riyaz1829/msr_news_backend.git
cd msr_news_backend
```

### 2. Create a Virtual Environment

```powershell
python -m venv venv
```

### 3. Activate the Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root.

Add the required configuration values according to your local setup:

```env
SECRET_KEY=your-secret-key
ALGORITHM=HS256
DATABASE_URL=your-database-url
REDIS_URL=redis://localhost:6379/0
```

Use your own secure development values.

**Never commit `.env` or other secrets to GitHub.**

### 6. Start Redis Using Docker

If the existing Redis container is available:

```powershell
docker start msr-redis
```

Verify that Redis is running:

```powershell
docker ps
```

Test the Redis connection:

```powershell
docker exec -it msr-redis redis-cli ping
```

Expected output:

```text
PONG
```

### 7. Run the FastAPI Application

```powershell
uvicorn app.main:app --reload
```

## API Documentation

After starting the FastAPI server:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

Use Swagger UI to inspect the registered endpoints and test requests.

## Reporter API Routes

The following Reporter routes are part of the current implementation:

| Method | Endpoint | Current implementation |
|---|---|---|
| POST | `/api/v1/reporters/otp/email/send` | OTP delivery foundation |
| POST | `/api/v1/reporters/otp/email/verify` | OTP verification |
| POST | `/api/v1/reporters/otp/mobile/send` | OTP delivery foundation |
| POST | `/api/v1/reporters/otp/mobile/verify` | OTP verification |
| POST | `/api/v1/reporters/register` | Pending database integration |
| POST | `/api/v1/reporters/kyc` | Pending database integration |
| GET | `/api/v1/reporters/registration/status` | Pending database integration |
| POST | `/api/v1/reporters/login` | Pending database integration |
| GET | `/api/v1/reporters/me` | JWT claims-based response |
| POST | `/api/v1/reporters/logout` | Session revocation |
| POST | `/api/v1/reporters/password/forgot` | Pending database integration |
| POST | `/api/v1/reporters/password/verify-otp` | OTP verification and reset-token generation |
| POST | `/api/v1/reporters/password/reset` | Pending database integration |

Admin Reporter approval APIs are not yet implemented.

Note: These endpoint paths reflect the current route plan. Verify the complete registered paths and methods in Swagger because application router prefixes may affect the final URLs.

## OTP Configuration

| Configuration | Value |
|---|---|
| OTP length | 6 digits |
| OTP expiry | 5 minutes |
| Maximum verification attempts | 5 |
| Verification marker expiry | 10 minutes |
| Password-reset token expiry | 10 minutes |
| OTP request limit | 5 requests per hour per identifier and channel |
| OTP storage | Redis |
| OTP hashing | HMAC-SHA256 |

## Development Status

| Module / Feature | Status |
|---|---|
| User module | Completed |
| User authentication | Implemented |
| User profile management | Implemented |
| User password recovery | Implemented |
| Reporter email OTP | Implemented and tested |
| Reporter mobile OTP | Implemented and tested |
| Reporter OTP rate limiting | Implemented and tested |
| Reporter logout and session revocation | Implemented and tested |
| Reporter JWT-based profile endpoint | Implemented; claims-based response |
| Reporter password-reset OTP verification | Implemented and HTTP-tested |
| Reporter registration | Pending database integration |
| Reporter login | Pending database integration |
| Reporter profile persistence | Pending database integration |
| Reporter KYC | Pending database integration |
| Reporter password update | Pending database integration |
| Admin Reporter approval workflow | Pending |
| Redis caching | Implemented |
| Mock news feed | Implemented |
| News module | Pending |
| Editorial workflow | Pending |
| Real email delivery | Pending provider configuration |
| Real SMS delivery | Pending provider credentials and approved DLT configuration |
| PostgreSQL production integration | Pending database team integration |
| Google Login | Planned |

## Security Notes

- Passwords must be hashed before storage.
- JWT tokens are used for authentication.
- OTP values are hashed before Redis storage.
- OTP verification attempts are restricted.
- OTP verification markers are designed for one-time consumption.
- Password-reset tokens are generated securely and stored as hashes.
- Password-reset tokens are single-use and expire after ten minutes.
- Redis is used for OTP storage, verification state and rate limiting.
- Environment variables are used for sensitive configuration.
- Mock email and SMS services are for development only.
- Terminal OTP output must not be exposed in production.
- Production deployment requires real provider integration and additional security review.

## Backend Tests

The following test scripts are available in the `tests/` directory:

| Test File | Purpose |
|---|---|
| `test_redis.py` | Redis connection and operations |
| `test_cache.py` | Cache storage, retrieval and deletion |
| `test_cache_ttl.py` | Cache expiration verification |
| `test_msg91.py` | Mock MSG91 service validation |
| `test_rate_limit.py` | OTP rate-limit verification |

Run the tests from the project root:

```powershell
python -m tests.test_redis
python -m tests.test_cache
python -m tests.test_cache_ttl
python -m tests.test_msg91
python -m tests.test_rate_limit
```

## Repository

GitHub: https://github.com/Riyaz1829/msr_news_backend

Development branch: `integrate-backend`

Personal remote: `myrepo`

## License

Internal project - MSR News.
