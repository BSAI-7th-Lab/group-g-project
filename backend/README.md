# University Makeup Class Finder — Backend (Phase 1)

FastAPI backend service for the **University Makeup Class Finder** system.  
Phase 1 establishes the core project layout, configuration, CORS setup for the React frontend, global error handling, SQLAlchemy-ready database setup, and foundational system endpoints.

## Project Structure

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app factory & Uvicorn entry point
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py            # Environment-backed Pydantic settings
│   │   ├── database.py          # SQLAlchemy-ready engine, Base, SessionLocal & get_db
│   │   └── exceptions.py        # Custom AppException & global JSON error handlers
│   ├── models/
│   │   └── __init__.py          # Future SQLAlchemy ORM models (Phase 2+)
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── common.py            # Pydantic response & error schemas
│   ├── services/
│   │   ├── __init__.py
│   │   └── health_service.py    # Business logic for system & health endpoints
│   └── routers/
│       ├── __init__.py
│       └── system.py            # GET / and GET /health endpoints
├── .env.example                 # Sample environment configuration
├── requirements.txt             # Python dependencies
└── README.md                    # Setup and execution instructions
```

## Prerequisites

- Python 3.10+ (tested on Python 3.11)
- `pip`

## Installation

1. Navigate to the `backend` directory:

   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. *(Optional)* Create a local `.env` file from the example template:

   **Windows (PowerShell):**
   ```powershell
   Copy-Item .env.example .env
   ```

   **macOS / Linux:**
   ```bash
   cp .env.example .env
   ```

## Running the Server

From inside the `backend/` directory:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Once running, interactive API documentation is available at:
- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

## Verification

Check the root and health endpoints:

```bash
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/health
```
