"""Pydantic schemas for makeup class bookings and cancellations."""

from datetime import date, datetime, time
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.booking import BookingStatus
from app.schemas.academic import CourseRead, StudentBatchRead, TeacherRead
from app.schemas.room import ClassroomRead
from app.schemas.timetable import RegularTimetableRead


class MakeupBookingCreate(BaseModel):
    """Payload for creating a new makeup class booking."""

    booking_date: date = Field(..., examples=["2026-12-07"])
    start_time: time = Field(..., examples=["11:00:00"])
    end_time: time = Field(..., examples=["12:30:00"])
    teacher_id: int = Field(..., ge=1)
    course_id: int = Field(..., ge=1)
    batch_id: int = Field(..., ge=1)
    room_id: int = Field(..., ge=1, description="Classroom ID from room management module.")
    regular_timetable_id: Optional[int] = Field(
        default=None,
        ge=1,
        description="Optional regular timetable ID compensated by this makeup session.",
    )
    reason: Optional[str] = Field(
        default=None,
        max_length=255,
        examples=["Compensating missed lecture due to public holiday."],
    )

    @model_validator(mode="after")
    def validate_time_range(self) -> "MakeupBookingCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be strictly after start_time.")
        return self


class MakeupBookingCancel(BaseModel):
    """Optional payload when cancelling an existing makeup booking."""

    cancellation_reason: Optional[str] = Field(
        default=None,
        max_length=255,
        examples=["Class rescheduled to next week."],
    )


class MakeupBookingRead(BaseModel):
    """Serialized makeup booking details with linked entities."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_date: date
    start_time: time
    end_time: time
    teacher_id: int
    course_id: int
    batch_id: int
    room_id: int
    regular_timetable_id: Optional[int] = None
    reason: Optional[str] = None
    status: BookingStatus
    cancellation_reason: Optional[str] = None
    created_at: datetime
    cancelled_at: Optional[datetime] = None
    teacher: Optional[TeacherRead] = None
    course: Optional[CourseRead] = None
    batch: Optional[StudentBatchRead] = None
    room: Optional[ClassroomRead] = None
    regular_timetable: Optional[RegularTimetableRead] = None
