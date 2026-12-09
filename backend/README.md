# University Makeup Class Finder — Backend (Phase 1 & Phase 2)

FastAPI + SQLAlchemy backend service for the **University Makeup Class Finder** system.

- **Phase 1** established the FastAPI app factory, CORS setup for React, global JSON error handling, and system health routes (`GET /`, `GET /health`).
- **Phase 2** adds environment-based SQLite persistence, SQLAlchemy ORM models, Pydantic validation schemas, regular timetable management, makeup class booking APIs, and full schedule conflict detection.

## Project Structure

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI app factory, lifespan DB init, & router registration
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                # Environment-backed Pydantic settings
│   │   ├── database.py              # SQLAlchemy engine, PRAGMA foreign_keys, SessionLocal, get_db, init_db
│   │   └── exceptions.py            # Custom AppException & global JSON error handlers
│   ├── models/
│   │   ├── __init__.py              # Exports all ORM models onto Base.metadata
│   │   ├── room.py                  # Floor and Classroom models (Aiman)
│   │   ├── academic.py              # Teacher, Course, StudentBatch (Neha)
│   │   ├── timetable.py             # RegularTimetable & DayOfWeek (Neha)
│   │   └── booking.py               # MakeupBooking & BookingStatus (Neha)
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── common.py                # RootResponse, HealthResponse, ErrorResponse
│   │   ├── room.py                  # Floor, Classroom & Availability schemas (Aiman)
│   │   ├── academic.py              # Teacher, Course, StudentBatch schemas (Neha)
│   │   ├── timetable.py             # RegularTimetableCreate / Read schemas (Neha)
│   │   └── booking.py               # MakeupBookingCreate / Cancel / Read schemas (Neha)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── health_service.py        # Root & live DB health check logic
│   │   ├── room_service.py          # Floor/Classroom CRUD & date-based slot availability (Aiman)
│   │   ├── academic_service.py      # Teacher, Course, and Batch management (Neha)
│   │   ├── timetable_service.py     # Regular timetable CRUD & date/weekday lookup (Neha)
│   │   ├── conflict_service.py      # Room, teacher, batch, duplicate & timetable clash detection (Neha)
│   │   ├── booking_service.py       # Transactional makeup booking creation, listing & cancellation (Neha)
│   │   └── seed_service.py          # Idempotent sample university data seeder
│   └── routers/
│       ├── __init__.py
│       ├── system.py                # GET / and GET /health
│       ├── rooms.py                 # /api/v1/floors, /classrooms, /rooms/availability (Aiman)
│       ├── academic.py              # /api/v1/teachers, /courses, /batches (Neha)
│       ├── timetables.py            # /api/v1/timetables (+ /seed) (Neha)
│       └── bookings.py              # /api/v1/bookings (+ /{id}/cancel) (Neha)
├── tests/
│   ├── __init__.py
│   ├── test_database.py             # DB configuration & initialization tests
│   ├── test_http_endpoints.py       # Full HTTP E2E tests against live Uvicorn server
│   ├── test_phase2_backend.py       # Persistence, timetable, booking & conflict tests
│   └── test_rooms_and_integration.py # Floor/classroom CRUD, slot availability & FK integration tests
├── .env.example                     # Sample environment configuration
├── .gitignore                       # Ignores venv, .env, caches, and *.db files
├── requirements.txt                 # Python dependencies
└── README.md                        # Setup, API reference, and test instructions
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
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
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

On startup, `init_db()` automatically initializes all SQLite tables configured by `DATABASE_URL` when `AUTO_CREATE_TABLES=true`.

Interactive API documentation:
- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

## Implemented APIs

### System
| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/` | API metadata and documentation links |
| `GET` | `/health` | Service and SQLite database connectivity check |

### Floors, Classrooms & Room Availability (`/api/v1`)
| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/floors` | Create a university floor |
| `GET` | `/api/v1/floors` | List all floors with nested classrooms |
| `GET` | `/api/v1/floors/{floor_id}` | Get floor details |
| `PATCH` | `/api/v1/floors/{floor_id}` | Update floor details |
| `DELETE` | `/api/v1/floors/{floor_id}` | Delete a floor |
| `POST` | `/api/v1/classrooms` | Create a classroom on a floor |
| `GET` | `/api/v1/classrooms` | List classrooms (filter by `floor_id`, `is_active`, `min_capacity`, `room_type`) |
| `POST` | `/api/v1/classrooms/seed` | Idempotently seed 3 floors and 12 classrooms (4 per floor) |
| `GET` | `/api/v1/classrooms/{classroom_id}` | Get classroom details |
| `PATCH` | `/api/v1/classrooms/{classroom_id}` | Update classroom details |
| `DELETE` | `/api/v1/classrooms/{classroom_id}` | Delete a classroom |
| `GET` | `/api/v1/rooms/availability` | View available floors, classrooms, and time slots for a `target_date` |
| `GET` | `/api/v1/classrooms/{classroom_id}/slots` | View time slot availability for a specific classroom on `target_date` |

### Academic Data (`/api/v1`)
| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/teachers` | Register a teacher |
| `GET` | `/api/v1/teachers` | List all teachers |
| `POST` | `/api/v1/courses` | Register a course/subject |
| `GET` | `/api/v1/courses` | List all courses |
| `POST` | `/api/v1/batches` | Register a student batch (`BS Artificial Intelligence` / `BS Computer Science`, semesters `5` or `7`) |
| `GET` | `/api/v1/batches` | List student batches (`program_name`, `semester` filters) |

### Regular Timetable Management (`/api/v1/timetables`)
| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/timetables` | Add a recurring regular timetable slot (validates overlaps) |
| `GET` | `/api/v1/timetables` | List timetable slots (filter by `day_of_week`, `target_date`, `room_id`, `teacher_id`, `batch_id`, `course_id`) |
| `GET` | `/api/v1/timetables/{timetable_id}` | Get a single timetable slot |
| `PATCH` | `/api/v1/timetables/{timetable_id}` | Update an existing timetable slot (validates overlaps) |
| `DELETE` | `/api/v1/timetables/{timetable_id}` | Delete a timetable slot |
| `POST` | `/api/v1/timetables/seed` | Idempotently seed sample teachers, courses, batches, and regular timetable entries |

### Makeup Class Bookings (`/api/v1/bookings`)
| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/bookings` | Create a makeup booking with full conflict detection |
| `GET` | `/api/v1/bookings` | List bookings (filter by `booking_date`, `teacher_id`, `batch_id`, `course_id`, `room_id`, `status`) |
| `GET` | `/api/v1/bookings/{booking_id}` | Get detailed booking information |
| `PATCH` | `/api/v1/bookings/{booking_id}/cancel` | Cancel an active booking (`SCHEDULED` -> `CANCELLED`) and release the slot |

## Conflict Detection Rules

`POST /api/v1/bookings` acquires an immediate SQLite write lock and rejects overlapping requests (`HTTP 409 BOOKING_CONFLICT`) when any of the following occur:
- **Duplicate Booking:** Identical active makeup booking already exists.
- **Room Conflict:** Another active makeup booking uses the same `room_id` in an overlapping time window on that date.
- **Teacher Conflict:** The `teacher_id` has an overlapping active makeup booking on that date.
- **Batch Conflict:** The `batch_id` has an overlapping active makeup booking on that date.
- **Regular Timetable Conflict:** The `room_id`, `teacher_id`, or `batch_id` is occupied in `regular_timetables` on that date's weekday (`Monday`–`Sunday`).

*(Note: `room_id` in `regular_timetables` and `makeup_bookings` integrates directly with Aiman's `classrooms.id` foreign key.)*

## Running Tests

From inside the `backend/` directory:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```
