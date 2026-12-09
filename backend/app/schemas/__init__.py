"""Pydantic request and response schemas package."""

from app.schemas.academic import (
    CourseCreate,
    CourseRead,
    StudentBatchCreate,
    StudentBatchRead,
    TeacherCreate,
    TeacherRead,
)
from app.schemas.booking import (
    MakeupBookingCancel,
    MakeupBookingCreate,
    MakeupBookingRead,
)
from app.schemas.common import ErrorDetail, ErrorResponse, HealthResponse, RootResponse
from app.schemas.room import (
    AvailabilityResponse,
    ClassroomAvailabilityRead,
    ClassroomCreate,
    ClassroomRead,
    ClassroomUpdate,
    ClassroomWithFloorRead,
    FloorAvailabilityRead,
    FloorCreate,
    FloorRead,
    FloorUpdate,
    FloorWithClassroomsRead,
    SlotAvailabilityRead,
)
from app.schemas.timetable import (
    RegularTimetableCreate,
    RegularTimetableRead,
    RegularTimetableUpdate,
)

__all__ = [
    "AvailabilityResponse",
    "ClassroomAvailabilityRead",
    "ClassroomCreate",
    "ClassroomRead",
    "ClassroomUpdate",
    "ClassroomWithFloorRead",
    "CourseCreate",
    "CourseRead",
    "ErrorDetail",
    "ErrorResponse",
    "FloorAvailabilityRead",
    "FloorCreate",
    "FloorRead",
    "FloorUpdate",
    "FloorWithClassroomsRead",
    "HealthResponse",
    "MakeupBookingCancel",
    "MakeupBookingCreate",
    "MakeupBookingRead",
    "RegularTimetableCreate",
    "RegularTimetableRead",
    "RegularTimetableUpdate",
    "RootResponse",
    "SlotAvailabilityRead",
    "StudentBatchCreate",
    "StudentBatchRead",
    "TeacherCreate",
    "TeacherRead",
]
