"""Business logic and service layer package."""

from app.services.academic_service import (
    create_course,
    create_student_batch,
    create_teacher,
    get_batch_or_404,
    get_course_or_404,
    get_teacher_or_404,
    list_courses,
    list_student_batches,
    list_teachers,
)
from app.services.booking_service import (
    cancel_makeup_booking,
    create_makeup_booking,
    get_booking_or_404,
    list_bookings,
)
from app.services.conflict_service import (
    detect_booking_conflicts,
    ensure_no_booking_conflicts,
)
from app.services.health_service import get_health_status, get_root_info
from app.services.seed_service import seed_university_data
from app.services.timetable_service import (
    create_timetable_entry,
    delete_timetable_entry,
    get_timetable_conflicts_for_date,
    get_timetable_entry_or_404,
    list_timetable_entries,
)

__all__ = [
    "cancel_makeup_booking",
    "create_course",
    "create_makeup_booking",
    "create_student_batch",
    "create_teacher",
    "create_timetable_entry",
    "delete_timetable_entry",
    "detect_booking_conflicts",
    "ensure_no_booking_conflicts",
    "get_batch_or_404",
    "get_booking_or_404",
    "get_course_or_404",
    "get_health_status",
    "get_root_info",
    "get_teacher_or_404",
    "get_timetable_conflicts_for_date",
    "get_timetable_entry_or_404",
    "list_bookings",
    "list_courses",
    "list_student_batches",
    "list_teachers",
    "list_timetable_entries",
    "seed_university_data",
]
