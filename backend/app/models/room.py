"""Floor and Classroom ORM models (Aiman's room management module)."""

from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.booking import MakeupBooking
    from app.models.timetable import RegularTimetable


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Floor(Base):
    """University building floor containing classrooms."""

    __tablename__ = "floors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    floor_number: Mapped[int] = mapped_column(Integer, unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    classrooms: Mapped[List["Classroom"]] = relationship(
        "Classroom",
        back_populates="floor",
        cascade="all, delete-orphan",
        order_by="Classroom.room_number",
    )


class Classroom(Base):
    """Classroom on a university floor available for regular and makeup classes."""

    __tablename__ = "classrooms"
    __table_args__ = (
        UniqueConstraint("floor_id", "room_number", name="uq_floor_room_number"),
        CheckConstraint("capacity > 0", name="ck_classroom_positive_capacity"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    floor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("floors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    room_number: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False, default=50)
    room_type: Mapped[str] = mapped_column(
        String(40), nullable=False, default="Lecture Hall"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    floor: Mapped["Floor"] = relationship("Floor", back_populates="classrooms")
    timetable_slots: Mapped[List["RegularTimetable"]] = relationship(
        "RegularTimetable", back_populates="room"
    )
    makeup_bookings: Mapped[List["MakeupBooking"]] = relationship(
        "MakeupBooking", back_populates="room"
    )
