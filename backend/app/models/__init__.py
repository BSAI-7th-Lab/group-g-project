"""SQLAlchemy ORM models package.

Importing this package registers all domain tables on `app.core.database.Base`.
Floor and Classroom models belong to Aiman's room management module and are not
duplicated here; timetable and booking models reference `room_id`.
"""

from app.models.academic import Course, StudentBatch, Teacher
from app.models.booking import BookingStatus, MakeupBooking
from app.models.timetable import DayOfWeek, RegularTimetable

__all__ = [
    "BookingStatus",
    "Course",
    "DayOfWeek",
    "MakeupBooking",
    "RegularTimetable",
    "StudentBatch",
    "Teacher",
]
