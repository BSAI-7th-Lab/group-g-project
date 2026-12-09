"""Pydantic schemas for regular university timetable management."""

from datetime import datetime, time
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.timetable import DayOfWeek
from app.schemas.academic import CourseRead, StudentBatchRead, TeacherRead
from app.schemas.room import ClassroomRead


class RegularTimetableCreate(BaseModel):
    """Payload for creating a regular weekly timetable entry."""

    day_of_week: DayOfWeek = Field(..., examples=[DayOfWeek.MONDAY])
    start_time: time = Field(..., examples=["09:00:00"])
    end_time: time = Field(..., examples=["10:30:00"])
    teacher_id: int = Field(..., ge=1)
    course_id: int = Field(..., ge=1)
    batch_id: int = Field(..., ge=1)
    room_id: int = Field(..., ge=1, description="Classroom ID from room management module.")

    @model_validator(mode="after")
    def validate_time_range(self) -> "RegularTimetableCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be strictly after start_time.")
        return self


class RegularTimetableUpdate(BaseModel):
    """Payload for updating an existing regular weekly timetable entry."""

    day_of_week: Optional[DayOfWeek] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    teacher_id: Optional[int] = Field(default=None, ge=1)
    course_id: Optional[int] = Field(default=None, ge=1)
    batch_id: Optional[int] = Field(default=None, ge=1)
    room_id: Optional[int] = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_partial_time_range(self) -> "RegularTimetableUpdate":
        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("end_time must be strictly after start_time.")
        return self


class RegularTimetableRead(BaseModel):
    """Serialized regular timetable record with nested academic context."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    day_of_week: str
    start_time: time
    end_time: time
    teacher_id: int
    course_id: int
    batch_id: int
    room_id: int
    created_at: datetime
    teacher: Optional[TeacherRead] = None
    course: Optional[CourseRead] = None
    batch: Optional[StudentBatchRead] = None
    room: Optional[ClassroomRead] = None
