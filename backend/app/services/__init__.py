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
from app.services.room_service import (
    create_classroom,
    create_floor,
    delete_classroom,
    delete_floor,
    get_classroom_or_404,
    get_classroom_slots,
    get_floor_or_404,
    get_room_availability,
    list_classrooms,
    list_floors,
    seed_floors_and_classrooms,
    update_classroom,
    update_floor,
)
from app.services.seed_service import seed_university_data
from app.services.timetable_service import (
    create_timetable_entry,
    delete_timetable_entry,
    get_timetable_conflicts_for_date,
    get_timetable_entry_or_404,
    list_timetable_entries,
    update_timetable_entry,
)

__all__ = [
    "cancel_makeup_booking",
    "create_classroom",
    "create_course",
    "create_floor",
    "create_makeup_booking",
    "create_student_batch",
    "create_teacher",
    "create_timetable_entry",
    "delete_classroom",
    "delete_floor",
    "delete_timetable_entry",
    "detect_booking_conflicts",
    "ensure_no_booking_conflicts",
    "get_batch_or_404",
    "get_booking_or_404",
    "get_classroom_or_404",
    "get_classroom_slots",
    "get_course_or_404",
    "get_floor_or_404",
    "get_health_status",
    "get_room_availability",
    "get_root_info",
    "get_teacher_or_404",
    "get_timetable_conflicts_for_date",
    "get_timetable_entry_or_404",
    "list_bookings",
    "list_classrooms",
    "list_courses",
    "list_floors",
    "list_student_batches",
    "list_teachers",
    "list_timetable_entries",
    "seed_floors_and_classrooms",
    "seed_university_data",
    "update_classroom",
    "update_floor",
    "update_timetable_entry",
]
