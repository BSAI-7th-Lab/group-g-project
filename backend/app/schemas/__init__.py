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
from app.schemas.timetable import RegularTimetableCreate, RegularTimetableRead

__all__ = [
    "CourseCreate",
    "CourseRead",
    "ErrorDetail",
    "ErrorResponse",
    "HealthResponse",
    "MakeupBookingCancel",
    "MakeupBookingCreate",
    "MakeupBookingRead",
    "RegularTimetableCreate",
    "RegularTimetableRead",
    "RootResponse",
    "StudentBatchCreate",
    "StudentBatchRead",
    "TeacherCreate",
    "TeacherRead",
]
