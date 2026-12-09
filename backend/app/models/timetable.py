"""Regular university timetable ORM model."""

from datetime import datetime, time, timezone
from enum import Enum
from typing import TYPE_CHECKING, List

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.academic import Course, StudentBatch, Teacher
    from app.models.booking import MakeupBooking
    from app.models.room import Classroom


class DayOfWeek(str, Enum):
    """Days of the week used for recurring regular timetable entries."""

    MONDAY = "Monday"
    TUESDAY = "Tuesday"
    WEDNESDAY = "Wednesday"
    THURSDAY = "Thursday"
    FRIDAY = "Friday"
    SATURDAY = "Saturday"
    SUNDAY = "Sunday"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class RegularTimetable(Base):
    """Recurring weekly class slot in the regular university timetable."""

    __tablename__ = "regular_timetables"
    __table_args__ = (
        CheckConstraint("end_time > start_time", name="ck_timetable_valid_time_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    day_of_week: Mapped[str] = mapped_column(String(15), nullable=False, index=True)
    start_time: Mapped[time] = mapped_column(Time, nullable=False, index=True)
    end_time: Mapped[time] = mapped_column(Time, nullable=False, index=True)

    teacher_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("teachers.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    course_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("courses.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    batch_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("student_batches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    # Foreign key to Aiman's Classroom model
    room_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("classrooms.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    teacher: Mapped["Teacher"] = relationship(
        "Teacher", back_populates="timetable_slots"
    )
    course: Mapped["Course"] = relationship(
        "Course", back_populates="timetable_slots"
    )
    batch: Mapped["StudentBatch"] = relationship(
        "StudentBatch", back_populates="timetable_slots"
    )
    room: Mapped["Classroom"] = relationship(
        "Classroom", back_populates="timetable_slots"
    )
    makeup_bookings: Mapped[List["MakeupBooking"]] = relationship(
        "MakeupBooking", back_populates="regular_timetable"
    )
