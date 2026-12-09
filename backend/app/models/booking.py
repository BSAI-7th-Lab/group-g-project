"""Makeup class booking ORM model."""

from datetime import date, datetime, time, timezone
from enum import Enum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.academic import Course, StudentBatch, Teacher
    from app.models.room import Classroom
    from app.models.timetable import RegularTimetable


class BookingStatus(str, Enum):
    """Lifecycle status for a makeup class booking."""

    SCHEDULED = "SCHEDULED"
    CANCELLED = "CANCELLED"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MakeupBooking(Base):
    """Date-specific makeup class reservation linked to teacher, course, batch, room, and timetable."""

    __tablename__ = "makeup_bookings"
    __table_args__ = (
        CheckConstraint("end_time > start_time", name="ck_booking_valid_time_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    booking_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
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

    # Optional link to the regular timetable entry that this makeup session compensates.
    regular_timetable_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("regular_timetables.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=BookingStatus.SCHEDULED.value, index=True
    )
    cancellation_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    teacher: Mapped["Teacher"] = relationship(
        "Teacher", back_populates="makeup_bookings"
    )
    course: Mapped["Course"] = relationship(
        "Course", back_populates="makeup_bookings"
    )
    batch: Mapped["StudentBatch"] = relationship(
        "StudentBatch", back_populates="makeup_bookings"
    )
    room: Mapped["Classroom"] = relationship(
        "Classroom", back_populates="makeup_bookings"
    )
    regular_timetable: Mapped[Optional["RegularTimetable"]] = relationship(
        "RegularTimetable", back_populates="makeup_bookings"
    )
