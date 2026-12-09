"""Phase 2 integration tests: models, timetables, bookings, persistence, and conflicts."""

import os
import tempfile
import unittest
from datetime import date, time

from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.database import _build_engine, init_db
from app.core.exceptions import AppException
from app.models.booking import BookingStatus
from app.models.timetable import DayOfWeek
from app.routers.academic import (
    create_batch_endpoint,
    create_course_endpoint,
    create_teacher_endpoint,
    list_batches_endpoint,
    list_courses_endpoint,
    list_teachers_endpoint,
)
from app.routers.bookings import (
    cancel_booking_endpoint,
    create_booking_endpoint,
    get_booking_endpoint,
    list_bookings_endpoint,
)
from app.routers.timetables import (
    create_timetable_endpoint,
    delete_timetable_endpoint,
    get_timetable_endpoint,
    list_timetables_endpoint,
    seed_timetable_data_endpoint,
    update_timetable_endpoint,
)
from app.schemas.academic import CourseCreate, StudentBatchCreate, TeacherCreate
from app.schemas.booking import MakeupBookingCancel, MakeupBookingCreate
from app.schemas.timetable import RegularTimetableCreate, RegularTimetableUpdate
from app.services.health_service import get_root_info
from app.services.room_service import seed_floors_and_classrooms


class Phase2BackendTests(unittest.TestCase):
    """End-to-end verification of Phase 2 database, timetable, booking, and conflict rules."""

    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "phase2_test.db")
        self.engine = _build_engine(f"sqlite:///{self.db_path}", echo=False)
        init_db(self.engine)
        self.SessionFactory = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )
        self.db = self.SessionFactory()

        # Seed Aiman's 3 floors x 4 classrooms so room_id 1..12 satisfy FK constraints
        seed_floors_and_classrooms(self.db)

        # Seed two teachers, two courses, two batches, and one Monday regular timetable slot
        self.teacher_1 = create_teacher_endpoint(
            TeacherCreate(
                employee_code="T-101",
                full_name="Dr. Ayesha Khan",
                email="ayesha@uni.edu",
                department="AI",
            ),
            self.db,
        )
        self.teacher_2 = create_teacher_endpoint(
            TeacherCreate(
                employee_code="T-102",
                full_name="Prof. Bilal Ahmed",
                email="bilal@uni.edu",
                department="CS",
            ),
            self.db,
        )
        self.course_1 = create_course_endpoint(
            CourseCreate(code="AI-301", title="Machine Learning", credit_hours=3),
            self.db,
        )
        self.course_2 = create_course_endpoint(
            CourseCreate(code="CS-302", title="Operating Systems", credit_hours=3),
            self.db,
        )
        self.batch_1 = create_batch_endpoint(
            StudentBatchCreate(
                program_name="BS Artificial Intelligence",
                semester=5,
                section="A",
                batch_code="BSAI-5A",
                student_count=45,
            ),
            self.db,
        )
        self.batch_2 = create_batch_endpoint(
            StudentBatchCreate(
                program_name="BS Computer Science",
                semester=7,
                section="A",
                batch_code="BSCS-7A",
                student_count=42,
            ),
            self.db,
        )

        # Regular timetable: Monday 09:00-10:30, Room 1, Teacher 1, Course 1, Batch 1
        self.regular_slot = create_timetable_endpoint(
            RegularTimetableCreate(
                day_of_week=DayOfWeek.MONDAY,
                start_time=time(9, 0),
                end_time=time(10, 30),
                teacher_id=self.teacher_1.id,
                course_id=self.course_1.id,
                batch_id=self.batch_1.id,
                room_id=1,
            ),
            self.db,
        )

    def tearDown(self) -> None:
        self.db.close()
        self.engine.dispose()
        self.tmpdir.cleanup()

    def test_academic_and_root_info(self) -> None:
        root = get_root_info(get_settings())
        self.assertEqual(root.health_url, "/health")
        self.assertEqual(len(list_teachers_endpoint(self.db)), 2)
        self.assertEqual(len(list_courses_endpoint(self.db)), 2)
        self.assertEqual(len(list_batches_endpoint(None, None, self.db)), 2)

    def test_timetable_retrieval_and_delete(self) -> None:
        # 2026-12-07 is a Monday
        monday_slots = list_timetables_endpoint(
            day_of_week=None,
            target_date=date(2026, 12, 7),
            room_id=None,
            teacher_id=None,
            batch_id=None,
            course_id=None,
            db=self.db,
        )
        self.assertEqual(len(monday_slots), 1)
        self.assertEqual(monday_slots[0].id, self.regular_slot.id)

        fetched = get_timetable_endpoint(self.regular_slot.id, self.db)
        self.assertEqual(fetched.room_id, 1)

        # Creating an overlapping regular timetable slot in room 1 must fail with 409
        with self.assertRaises(AppException) as ctx:
            create_timetable_endpoint(
                RegularTimetableCreate(
                    day_of_week=DayOfWeek.MONDAY,
                    start_time=time(9, 30),
                    end_time=time(11, 0),
                    teacher_id=self.teacher_2.id,
                    course_id=self.course_2.id,
                    batch_id=self.batch_2.id,
                    room_id=1,
                ),
                self.db,
            )
        self.assertEqual(ctx.exception.status_code, 409)

        # Create, update, and delete a non-conflicting Tuesday slot
        tue_slot = create_timetable_endpoint(
            RegularTimetableCreate(
                day_of_week=DayOfWeek.TUESDAY,
                start_time=time(9, 0),
                end_time=time(10, 30),
                teacher_id=self.teacher_2.id,
                course_id=self.course_2.id,
                batch_id=self.batch_2.id,
                room_id=2,
            ),
            self.db,
        )
        updated_tue = update_timetable_endpoint(
            tue_slot.id,
            RegularTimetableUpdate(start_time=time(9, 30), end_time=time(11, 0)),
            self.db,
        )
        self.assertEqual(updated_tue.start_time, time(9, 30))

        # Updating Tuesday slot onto occupied Monday slot must fail with 409
        with self.assertRaises(AppException) as update_conflict:
            update_timetable_endpoint(
                tue_slot.id,
                RegularTimetableUpdate(
                    day_of_week=DayOfWeek.MONDAY,
                    start_time=time(9, 0),
                    end_time=time(10, 0),
                    room_id=1,
                ),
                self.db,
            )
        self.assertEqual(update_conflict.exception.status_code, 409)

        delete_timetable_endpoint(tue_slot.id, self.db)
        with self.assertRaises(AppException) as missing_ctx:
            get_timetable_endpoint(tue_slot.id, self.db)
        self.assertEqual(missing_ctx.exception.status_code, 404)

    def test_booking_create_persistence_and_cancel(self) -> None:
        # 2026-12-08 is a Tuesday (no regular timetable conflicts)
        created = create_booking_endpoint(
            MakeupBookingCreate(
                booking_date=date(2026, 12, 8),
                start_time=time(11, 0),
                end_time=time(12, 30),
                teacher_id=self.teacher_1.id,
                course_id=self.course_1.id,
                batch_id=self.batch_1.id,
                room_id=3,
                regular_timetable_id=self.regular_slot.id,
                reason="Missed Monday lecture",
            ),
            self.db,
        )
        self.assertEqual(created.status, BookingStatus.SCHEDULED.value)
        self.assertEqual(created.regular_timetable_id, self.regular_slot.id)

        # Verify persistence across a brand-new SQLAlchemy session connected to the same SQLite file
        fresh_db = self.SessionFactory()
        try:
            persisted = get_booking_endpoint(created.id, fresh_db)
            self.assertEqual(persisted.room_id, 3)
            self.assertEqual(persisted.teacher.full_name, "Dr. Ayesha Khan")
            self.assertEqual(persisted.batch.batch_code, "BSAI-5A")

            listed = list_bookings_endpoint(
                booking_date=date(2026, 12, 8),
                teacher_id=None,
                batch_id=None,
                course_id=None,
                room_id=None,
                booking_status=BookingStatus.SCHEDULED,
                db=fresh_db,
            )
            self.assertEqual(len(listed), 1)
        finally:
            fresh_db.close()

        # Cancel booking and verify slot can be re-booked
        cancelled = cancel_booking_endpoint(
            created.id,
            MakeupBookingCancel(cancellation_reason="Rescheduled"),
            self.db,
        )
        self.assertEqual(cancelled.status, BookingStatus.CANCELLED.value)
        self.assertEqual(cancelled.cancellation_reason, "Rescheduled")

        # Double cancellation should return 409
        with self.assertRaises(AppException) as double_cancel:
            cancel_booking_endpoint(created.id, None, self.db)
        self.assertEqual(double_cancel.exception.status_code, 409)

        # Re-booking the freed slot succeeds
        rebooked = create_booking_endpoint(
            MakeupBookingCreate(
                booking_date=date(2026, 12, 8),
                start_time=time(11, 0),
                end_time=time(12, 30),
                teacher_id=self.teacher_1.id,
                course_id=self.course_1.id,
                batch_id=self.batch_1.id,
                room_id=3,
            ),
            self.db,
        )
        self.assertEqual(rebooked.status, BookingStatus.SCHEDULED.value)

    def test_booking_conflicts_room_teacher_batch_and_duplicate(self) -> None:
        # Base booking: Tuesday 2026-12-08 11:00-12:30 (Room 3, Teacher 1, Batch 1)
        create_booking_endpoint(
            MakeupBookingCreate(
                booking_date=date(2026, 12, 8),
                start_time=time(11, 0),
                end_time=time(12, 30),
                teacher_id=self.teacher_1.id,
                course_id=self.course_1.id,
                batch_id=self.batch_1.id,
                room_id=3,
            ),
            self.db,
        )

        # 1. Exact duplicate booking -> 409 DUPLICATE_BOOKING
        with self.assertRaises(AppException) as dup_ctx:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 8),
                    start_time=time(11, 0),
                    end_time=time(12, 30),
                    teacher_id=self.teacher_1.id,
                    course_id=self.course_1.id,
                    batch_id=self.batch_1.id,
                    room_id=3,
                ),
                self.db,
            )
        self.assertEqual(dup_ctx.exception.status_code, 409)
        self.assertEqual(
            dup_ctx.exception.details["conflicts"][0]["type"], "DUPLICATE_BOOKING"
        )

        # 2. Same room, overlapping time (different teacher & batch) -> ROOM_BOOKING_CONFLICT
        with self.assertRaises(AppException) as room_ctx:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 8),
                    start_time=time(11, 30),
                    end_time=time(13, 0),
                    teacher_id=self.teacher_2.id,
                    course_id=self.course_2.id,
                    batch_id=self.batch_2.id,
                    room_id=3,
                ),
                self.db,
            )
        self.assertEqual(room_ctx.exception.status_code, 409)
        self.assertEqual(
            room_ctx.exception.details["conflicts"][0]["type"], "ROOM_BOOKING_CONFLICT"
        )

        # 3. Same teacher, overlapping time (different room & batch) -> TEACHER_BOOKING_CONFLICT
        with self.assertRaises(AppException) as teacher_ctx:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 8),
                    start_time=time(12, 0),
                    end_time=time(13, 30),
                    teacher_id=self.teacher_1.id,
                    course_id=self.course_2.id,
                    batch_id=self.batch_2.id,
                    room_id=4,
                ),
                self.db,
            )
        self.assertEqual(teacher_ctx.exception.status_code, 409)
        self.assertEqual(
            teacher_ctx.exception.details["conflicts"][0]["type"],
            "TEACHER_BOOKING_CONFLICT",
        )

        # 4. Same batch, overlapping time (different room & teacher) -> BATCH_BOOKING_CONFLICT
        with self.assertRaises(AppException) as batch_ctx:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 8),
                    start_time=time(10, 30),
                    end_time=time(11, 30),
                    teacher_id=self.teacher_2.id,
                    course_id=self.course_2.id,
                    batch_id=self.batch_1.id,
                    room_id=4,
                ),
                self.db,
            )
        self.assertEqual(batch_ctx.exception.status_code, 409)
        self.assertEqual(
            batch_ctx.exception.details["conflicts"][0]["type"], "BATCH_BOOKING_CONFLICT"
        )

        # 5. Adjacent non-overlapping slot (12:30-14:00) must succeed
        adjacent = create_booking_endpoint(
            MakeupBookingCreate(
                booking_date=date(2026, 12, 8),
                start_time=time(12, 30),
                end_time=time(14, 0),
                teacher_id=self.teacher_1.id,
                course_id=self.course_1.id,
                batch_id=self.batch_1.id,
                room_id=3,
            ),
            self.db,
        )
        self.assertEqual(adjacent.status, BookingStatus.SCHEDULED.value)

    def test_regular_timetable_conflicts(self) -> None:
        # Regular slot is Monday 09:00-10:30, Room 1, Teacher 1, Batch 1
        # 2026-12-07 is a Monday
        # A. Room conflict against regular timetable
        with self.assertRaises(AppException) as tt_room:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 7),
                    start_time=time(9, 30),
                    end_time=time(11, 0),
                    teacher_id=self.teacher_2.id,
                    course_id=self.course_2.id,
                    batch_id=self.batch_2.id,
                    room_id=1,
                ),
                self.db,
            )
        self.assertEqual(tt_room.exception.status_code, 409)
        self.assertEqual(
            tt_room.exception.details["conflicts"][0]["type"],
            "REGULAR_TIMETABLE_ROOM_CONFLICT",
        )

        # B. Teacher conflict against regular timetable
        with self.assertRaises(AppException) as tt_teacher:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 7),
                    start_time=time(9, 0),
                    end_time=time(10, 0),
                    teacher_id=self.teacher_1.id,
                    course_id=self.course_2.id,
                    batch_id=self.batch_2.id,
                    room_id=4,
                ),
                self.db,
            )
        self.assertEqual(tt_teacher.exception.status_code, 409)
        self.assertEqual(
            tt_teacher.exception.details["conflicts"][0]["type"],
            "REGULAR_TIMETABLE_TEACHER_CONFLICT",
        )

        # C. Batch conflict against regular timetable
        with self.assertRaises(AppException) as tt_batch:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 7),
                    start_time=time(9, 15),
                    end_time=time(10, 15),
                    teacher_id=self.teacher_2.id,
                    course_id=self.course_2.id,
                    batch_id=self.batch_1.id,
                    room_id=4,
                ),
                self.db,
            )
        self.assertEqual(tt_batch.exception.status_code, 409)
        self.assertEqual(
            tt_batch.exception.details["conflicts"][0]["type"],
            "REGULAR_TIMETABLE_BATCH_CONFLICT",
        )

    def test_seed_university_data_is_idempotent(self) -> None:
        first_run = seed_timetable_data_endpoint(self.db)
        self.assertGreaterEqual(first_run["batches_created"], 2)
        second_run = seed_timetable_data_endpoint(self.db)
        self.assertEqual(second_run["teachers_created"], 0)
        self.assertEqual(second_run["courses_created"], 0)
        self.assertEqual(second_run["batches_created"], 0)
        self.assertEqual(second_run["timetables_created"], 0)


if __name__ == "__main__":
    unittest.main()
