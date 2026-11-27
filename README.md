# MSR News Backend

A REST API backend for the MSR News application, a hyperlocal Telugu news platform. Built using Python and FastAPI.

## About the Project

MSR News aims to deliver local news updates to users based on their locations.

The backend provides APIs and services for user authentication, reporter OTP verification, user management, password recovery, news feeds, Redis caching and other platform features.

## Technologies Used

- Python 3.13
- FastAPI
- SQLAlchemy
- Pydantic
- PostgreSQL (planned production database)
- SQLite (current local database setup)
- Redis
- JWT Authentication
- Password Hashing
- Docker (Redis development setup)

## Project Structure

```text
msr_news_backend/
│
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── redis.py
│   │   └── security.py
│   │
│   ├── database/
│   │   ├── async_session.py
│   │   ├── base.py
│   │   └── session.py
│   │
│   ├── modules/
│   │   ├── auth/
│   │   ├── community/
│   │   ├── kyc/
│   │   ├── locations/
│   │   ├── mock/
│   │   ├── notifications/
│   │   ├── reporters/
│   │   └── users/
│   │
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## Features Implemented

### 1. User Authentication

- User registration
- Login using email or mobile number
- JWT access token generation
- Password hashing and verification
- Forgot password functionality
- Password reset using JWT reset tokens
- Password confirmation validation

### 2. User OTP Services

- Six-digit OTP generation
- Redis-based OTP storage
- OTP verification
- OTP expiry
- Maximum verification attempts
- Redis-based OTP rate limiting

### 3. Reporter OTP Verification

- Reporter email OTP generation and verification
- Reporter mobile OTP generation and verification
- Separate OTP verification for email and mobile
- Redis-based OTP storage
- HMAC-SHA256 OTP hashing
- Five-minute OTP expiry
- Maximum five verification attempts
- One-time verification markers
- Both email and mobile verification markers required for reporter registration
- Previous OTP invalidation when a new OTP is generated

### 4. Reporter Password Reset Foundation

- Generate the same OTP for email and mobile delivery
- Verify reporter password-reset OTP
- Generate secure password-reset tokens
- Store hashed reset tokens in Redis
- Ten-minute reset-token expiry
- Single-use reset-token consumption

Note: The reporter password-reset service foundation is implemented. Full database-integrated password-reset APIs are pending.

### 5. OTP Rate Limiting

- Redis-based request counters
- Maximum five OTP requests per hour per identifier and channel
- Separate email and mobile rate limits
- HTTP 429 response when the request limit is exceeded
- Atomic Redis operations using Lua scripts

### 6. Email and SMS Services

- Mock email OTP service
- Mock password-reset email service
- Mock MSG91 SMS service
- Development OTP output in the backend terminal

Note: Real email and SMS provider integration is pending.

### 7. Redis Caching

- Redis connection
- Cache data storage and retrieval
- Cache deletion
- Configurable cache expiration

### 8. Mock News Feed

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

Windows PowerShell:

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

Add the required configuration values:

```env
SECRET_KEY=your-secret-key
ALGORITHM=HS256
DATABASE_URL=your-database-url
REDIS_URL=redis://localhost:6379/0
```

Use your own secure development values.

Never commit `.env` or other secrets to GitHub.

### 6. Start Redis Using Docker

If the existing Redis container is available:

```powershell
docker start msr-redis
```

To verify that Redis is running:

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

After starting the FastAPI server, access the API documentation:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API Endpoints

### User Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | User registration |
| POST | `/auth/login` | Login using email or mobile |
| POST | `/users/forgot-password` | Request password reset |
| POST | `/users/reset-password` | Reset password |

### User OTP

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/otp/send` | Send user OTP |
| POST | `/api/v1/auth/otp/verify` | Verify user OTP |

### Reporter OTP Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/reporters/otp/email/send` | Send reporter email OTP |
| POST | `/api/v1/reporters/otp/email/verify` | Verify reporter email OTP |
| POST | `/api/v1/reporters/otp/mobile/send` | Send reporter mobile OTP |
| POST | `/api/v1/reporters/otp/mobile/verify` | Verify reporter mobile OTP |

Note: These are the implemented reporter OTP endpoints. Reporter registration, login and database-integrated password recovery are not yet complete.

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

| Module | Status |
|---|---|
| User registration | Implemented |
| User login | Implemented |
| User JWT authentication | Implemented |
| User OTP verification | Implemented |
| User password recovery | Implemented with mock email |
| Reporter email OTP | Implemented |
| Reporter mobile OTP | Implemented |
| Reporter OTP rate limiting | Implemented |
| Reporter password-reset foundation | Implemented; API integration pending |
| Reporter registration | Pending database integration |
| Reporter login | Pending |
| Reporter ID generation | Pending admin approval workflow |
| KYC integration | Pending |
| Redis caching | Implemented |
| Mock news feed | Implemented |
| Real email delivery | Pending provider configuration |
| Real SMS delivery | Pending MSG91 credentials and approved DLT configuration |
| PostgreSQL production integration | Pending database team integration |
| Google Login | Planned |

## Security Notes

- Passwords are hashed before storage.
- JWT tokens are used for authentication.
- OTP values are hashed before Redis storage.
- OTP verification attempts are restricted.
- OTP verification markers are designed for one-time consumption.
- Password-reset tokens are generated securely and stored as hashes.
- Environment variables are used for sensitive configuration.
- Mock email and SMS services are for development only.
- OTP values printed in the terminal must not be exposed in production.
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

### Run Tests

Execute from the project root:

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

## License

Internal project - MSR News.