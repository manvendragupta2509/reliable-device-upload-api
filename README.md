
# Reliable Device Upload API

A backend REST API built using FastAPI and PostgreSQL for authenticated, reliable, and duplicate-safe bookmark uploads from registered devices.

## Features

- Device registration with API key generation
- API key-based device authentication
- Reliable bookmark uploads
- Idempotent upload handling
- Duplicate upload prevention
- Conflict detection for inconsistent event data
- Device-specific data isolation
- PostgreSQL database persistence
- Interactive Swagger API documentation
- Automated API testing with Pytest

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Uvicorn
- Pytest
- HTTPX

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | API status |
| GET | /health | Health check |
| POST | /devices/register | Register a new device |
| GET | /devices/me | Get authenticated device details |
| POST | /bookmarks/upload | Upload a bookmark |
| GET | /bookmarks | Retrieve device-specific bookmarks |

## Reliability and Idempotency

The API handles repeated upload requests using event IDs.

- New event: Stored successfully.
- Same event ID and content: Recognized as a duplicate.
- Same event ID with different content: Returns HTTP 409 Conflict.

This prevents duplicate records when devices retry upload requests.

## Security

- API key-based authentication
- Device-specific access control
- Environment variables for database credentials
- Sensitive configuration excluded from version control

## Local Setup

### 1. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Configure your PostgreSQL credentials and create the database named `device_upload_db`.

### 4. Initialize the database

```bash
python init_db.py
```

### 5. Start the server

```bash
python -m uvicorn main:app --reload
```

### 6. Open API documentation

http://127.0.0.1:8000/docs

## Automated Testing

Run the test suite against a dedicated local test database:

```bash
python -m pytest test_api.py -v
```

### Test Results

9 automated tests passed during local development.

Testing covers device registration, authentication, bookmark uploads, duplicate handling, conflict detection, and device isolation.

## Learning Outcomes

- REST API development
- Backend authentication
- Relational database integration
- Database integrity management
- Idempotent API design
- Automated software testing
- Environment-based configuration

## Author

**Manvendra Gupta**

B.Tech Computer Science and Engineering  
Symbiosis Institute of Technology, Hyderabad
## DeviceSync Dashboard

An interactive full-stack device management application
built with FastAPI, PostgreSQL, HTML, CSS and JavaScript.

### Features

- Interactive device simulator
- API key authentication
- Request flow visualisation
- Duplicate upload prevention
- JSON response preview
- Event activity logs
- Bookmark retrieval
- Light and dark modes
- Responsive design

### Local Dashboard

http://127.0.0.1:8000/dashboard/

### Public Demo

Use fictional device IDs and sample bookmarks only.
Public demo mode includes request size limits and
rate limiting.
## Live Demo

- [DeviceSync Interactive Dashboard](https://reliable-device-upload-api.onrender.com/dashboard/)
- [Interactive API Documentation](https://reliable-device-upload-api.onrender.com/docs)

The application is deployed on Render with Neon PostgreSQL.

**Note:** The free hosting instance may take 50–60 seconds or longer to wake up after inactivity. Temporary availability errors may occur. Use fictional data only.