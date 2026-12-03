"""Academic domain ORM models: Teacher, Course, and StudentBatch."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING, List

from sqlalchemy import DateTime, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.booking import MakeupBooking
    from app.models.timetable import RegularTimetable


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Teacher(Base):
    """University faculty member teaching regular and makeup classes."""

    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    employee_code: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True
    )
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(
        String(150), unique=True, nullable=False, index=True
    )
    department: Mapped[str] = mapped_column(
        String(100), nullable=False, default="Computer Science"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    timetable_slots: Mapped[List["RegularTimetable"]] = relationship(
        "RegularTimetable", back_populates="teacher"
    )
    makeup_bookings: Mapped[List["MakeupBooking"]] = relationship(
        "MakeupBooking", back_populates="teacher"
    )


class Course(Base):
    """Academic course/subject offered to student batches."""

    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    credit_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    timetable_slots: Mapped[List["RegularTimetable"]] = relationship(
        "RegularTimetable", back_populates="course"
    )
    makeup_bookings: Mapped[List["MakeupBooking"]] = relationship(
        "MakeupBooking", back_populates="course"
    )


class StudentBatch(Base):
    """Student cohort (e.g., BS Artificial Intelligence 5th/7th, BS CS 5th/7th)."""

    __tablename__ = "student_batches"
    __table_args__ = (
        UniqueConstraint(
            "program_name",
            "semester",
            "section",
            name="uq_batch_program_semester_section",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    program_name: Mapped[str] = mapped_column(String(100), nullable=False)
    semester: Mapped[int] = mapped_column(Integer, nullable=False)
    section: Mapped[str] = mapped_column(String(10), nullable=False, default="A")
    batch_code: Mapped[str] = mapped_column(
        String(40), unique=True, nullable=False, index=True
    )
    student_count: Mapped[int] = mapped_column(Integer, nullable=False, default=40)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    timetable_slots: Mapped[List["RegularTimetable"]] = relationship(
        "RegularTimetable", back_populates="batch"
    )
    makeup_bookings: Mapped[List["MakeupBooking"]] = relationship(
        "MakeupBooking", back_populates="batch"
    )
