"""API routers package."""

from app.routers.academic import router as academic_router
from app.routers.bookings import router as bookings_router
from app.routers.system import router as system_router
from app.routers.timetables import router as timetables_router

__all__ = [
    "academic_router",
    "bookings_router",
    "system_router",
    "timetables_router",
]
