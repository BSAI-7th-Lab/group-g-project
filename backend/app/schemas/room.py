"""Pydantic schemas for Floors, Classrooms, and Room Availability."""

from datetime import date, datetime, time
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class FloorCreate(BaseModel):
    """Payload to create a university floor."""

    floor_number: int = Field(..., ge=0, le=50, examples=[1])
    name: str = Field(..., min_length=2, max_length=80, examples=["1st Floor"])
    description: Optional[str] = Field(
        default=None, max_length=255, examples=["CS & AI lecture rooms"]
    )


class FloorUpdate(BaseModel):
    """Payload to update an existing floor."""

    name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    description: Optional[str] = Field(default=None, max_length=255)


class FloorRead(BaseModel):
    """Serialized floor response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    floor_number: int
    name: str
    description: Optional[str] = None
    created_at: datetime


class ClassroomCreate(BaseModel):
    """Payload to create a classroom on a floor."""

    floor_id: int = Field(..., ge=1)
    room_number: str = Field(..., min_length=1, max_length=30, examples=["101"])
    name: str = Field(..., min_length=2, max_length=100, examples=["Room 101"])
    capacity: int = Field(default=50, ge=1, le=500)
    room_type: str = Field(
        default="Lecture Hall", min_length=2, max_length=40, examples=["Lecture Hall"]
    )
    is_active: bool = Field(default=True)


class ClassroomUpdate(BaseModel):
    """Payload to update a classroom."""

    floor_id: Optional[int] = Field(default=None, ge=1)
    room_number: Optional[str] = Field(default=None, min_length=1, max_length=30)
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    capacity: Optional[int] = Field(default=None, ge=1, le=500)
    room_type: Optional[str] = Field(default=None, min_length=2, max_length=40)
    is_active: Optional[bool] = None


class ClassroomRead(BaseModel):
    """Serialized classroom response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    floor_id: int
    room_number: str
    name: str
    capacity: int
    room_type: str
    is_active: bool
    created_at: datetime


class ClassroomWithFloorRead(ClassroomRead):
    """Classroom response including parent floor metadata."""

    floor: Optional[FloorRead] = None


class FloorWithClassroomsRead(FloorRead):
    """Floor response including its classrooms."""

    classrooms: List[ClassroomRead] = Field(default_factory=list)


class SlotAvailabilityRead(BaseModel):
    """Availability status of a single classroom time slot on a date."""

    start_time: time
    end_time: time
    is_available: bool
    conflict_source: Optional[str] = None
    conflict_detail: Optional[str] = None


class ClassroomAvailabilityRead(BaseModel):
    """Availability summary and time slots for a classroom."""

    classroom: ClassroomRead
    has_available_slots: bool
    available_slot_count: int
    slots: List[SlotAvailabilityRead]


class FloorAvailabilityRead(BaseModel):
    """Floor-grouped classroom availability for a target makeup date."""

    floor: FloorRead
    classrooms: List[ClassroomAvailabilityRead]


class AvailabilityResponse(BaseModel):
    """Full campus floor/classroom/slot availability response for a date."""

    target_date: date
    day_of_week: str
    floors: List[FloorAvailabilityRead]
