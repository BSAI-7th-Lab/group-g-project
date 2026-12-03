"""SQLAlchemy ORM models package.

Importing this package registers all domain tables on `app.core.database.Base`:
- Aiman's Floor & Classroom models (`app.models.room`)
- Neha's Academic, RegularTimetable & MakeupBooking models
"""

from app.models.academic import Course, StudentBatch, Teacher
from app.models.booking import BookingStatus, MakeupBooking
from app.models.room import Classroom, Floor
from app.models.timetable import DayOfWeek, RegularTimetable

__all__ = [
    "BookingStatus",
    "Classroom",
    "Course",
    "DayOfWeek",
    "Floor",
    "MakeupBooking",
    "RegularTimetable",
    "StudentBatch",
    "Teacher",
]
