# University Makeup Class Finder — Frontend (React + TypeScript + Vite)

Frontend web application integrating the **Admin Portal**, **Teacher Portal**, and **Particle Swarm Optimization (PSO)** room/slot recommender with the FastAPI backend.

## Features

- **Admin Portal (`/admin`)**
  - Live dashboard stats and one-click sample data seeding
  - Floor & Classroom CRUD management + live date-based availability explorer
  - Regular university timetable creation, filtering, and deletion
  - Makeup bookings monitor with detail modal and cancellation
  - Teachers, Courses, and Student Batches management
- **Teacher Portal (`/teacher`)**
  - Faculty sign-in backed by `GET /api/v1/teachers`
  - Date, course, and batch selection with live regular-timetable clash warnings
  - Floor/classroom/time-slot availability grid (green = free, red = occupied with conflict reason)
  - Booking submission, confirmation banner, backend conflict display, and upcoming/previous bookings with cancellation
- **Swarm Intelligence / PSO (`src/pso/slotOptimizer.ts`)**
  - Discrete Particle Swarm Optimization ranking feasible `(classroom, timeSlot)` pairs by hard conflict avoidance, batch capacity fit, room utilization balance, and slot/floor proximity.

## Prerequisites

- Node.js 18+ (tested on Node 24)
- Running FastAPI backend at `http://127.0.0.1:8000` (or set `VITE_API_BASE_URL` in `.env`)

## Installation & Running

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

## Build & Tests

```bash
npm run build
npm test
```
