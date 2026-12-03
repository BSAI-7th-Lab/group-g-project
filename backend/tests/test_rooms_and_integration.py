"""Tests for Aiman's Floor/Classroom CRUD, Availability & Slot Retrieval, and Booking Integration."""

import os
import tempfile
import unittest
from datetime import date, time

from sqlalchemy.orm import sessionmaker

from app.core.database import _build_engine, init_db
from app.core.exceptions import AppException
from app.models.timetable import DayOfWeek
from app.routers.academic import (
    create_batch_endpoint,
    create_course_endpoint,
    create_teacher_endpoint,
)
from app.routers.bookings import cancel_booking_endpoint, create_booking_endpoint
from app.routers.rooms import (
    classroom_slots_endpoint,
    create_classroom_endpoint,
    create_floor_endpoint,
    delete_classroom_endpoint,
    delete_floor_endpoint,
    get_classroom_endpoint,
    get_floor_endpoint,
    list_classrooms_endpoint,
    list_floors_endpoint,
    room_availability_endpoint,
    seed_classrooms_endpoint,
    update_classroom_endpoint,
    update_floor_endpoint,
)
from app.routers.timetables import create_timetable_endpoint
from app.schemas.academic import CourseCreate, StudentBatchCreate, TeacherCreate
from app.schemas.booking import MakeupBookingCancel, MakeupBookingCreate
from app.schemas.room import (
    ClassroomCreate,
    ClassroomUpdate,
    FloorCreate,
    FloorUpdate,
)
from app.schemas.timetable import RegularTimetableCreate


class RoomsAndIntegrationTests(unittest.TestCase):
    """Verify Aiman's Floor & Classroom module and integration with Neha's booking module."""

    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "rooms_integration_test.db")
        self.engine = _build_engine(f"sqlite:///{self.db_path}", echo=False)
        init_db(self.engine)
        self.SessionFactory = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )
        self.db = self.SessionFactory()

    def tearDown(self) -> None:
        self.db.close()
        self.engine.dispose()
        self.tmpdir.cleanup()

    def test_floor_and_classroom_crud(self) -> None:
        floor = create_floor_endpoint(
            FloorCreate(floor_number=1, name="1st Floor", description="CS Wing"),
            self.db,
        )
        self.assertEqual(floor.floor_number, 1)

        with self.assertRaises(AppException) as dup_floor:
            create_floor_endpoint(
                FloorCreate(floor_number=1, name="Duplicate Floor"),
                self.db,
            )
        self.assertEqual(dup_floor.exception.status_code, 409)

        updated_floor = update_floor_endpoint(
            floor.id, FloorUpdate(name="First Floor Updated"), self.db
        )
        self.assertEqual(updated_floor.name, "First Floor Updated")

        room = create_classroom_endpoint(
            ClassroomCreate(
                floor_id=floor.id,
                room_number="101",
                name="Room 101",
                capacity=60,
                room_type="Lecture Hall",
            ),
            self.db,
        )
        self.assertEqual(room.floor_id, floor.id)
        self.assertEqual(get_classroom_endpoint(room.id, self.db).room_number, "101")

        updated_room = update_classroom_endpoint(
            room.id, ClassroomUpdate(capacity=70), self.db
        )
        self.assertEqual(updated_room.capacity, 70)

        floors = list_floors_endpoint(self.db)
        self.assertEqual(len(floors), 1)
        self.assertEqual(len(floors[0].classrooms), 1)

        rooms = list_classrooms_endpoint(
            floor_id=floor.id,
            is_active=True,
            min_capacity=65,
            room_type="Lecture Hall",
            db=self.db,
        )
        self.assertEqual(len(rooms), 1)

        delete_classroom_endpoint(room.id, self.db)
        delete_floor_endpoint(floor.id, self.db)
        with self.assertRaises(AppException) as missing_floor:
            get_floor_endpoint(floor.id, self.db)
        self.assertEqual(missing_floor.exception.status_code, 404)

    def test_seed_3_floors_4_classrooms_and_availability_slots(self) -> None:
        seeded = seed_classrooms_endpoint(self.db)
        self.assertEqual(seeded["floors_created"], 3)
        self.assertEqual(seeded["classrooms_created"], 12)

        floors = list_floors_endpoint(self.db)
        self.assertEqual(len(floors), 3)
        for fl in floors:
            self.assertEqual(len(fl.classrooms), 4)

        teacher = create_teacher_endpoint(
            TeacherCreate(
                employee_code="F-201",
                full_name="Dr. Sana Tariq",
                email="sana@uni.edu",
            ),
            self.db,
        )
        course = create_course_endpoint(
            CourseCreate(code="AI-401", title="Deep Learning", credit_hours=3),
            self.db,
        )
        batch = create_batch_endpoint(
            StudentBatchCreate(
                program_name="BS Artificial Intelligence",
                semester=7,
                section="A",
                batch_code="BSAI-7A",
            ),
            self.db,
        )

        all_rooms = list_classrooms_endpoint(
            floor_id=None, is_active=None, min_capacity=None, room_type=None, db=self.db
        )
        room_101 = all_rooms[0]

        # Regular timetable occupies room_101 on Mondays 08:30-10:00
        create_timetable_endpoint(
            RegularTimetableCreate(
                day_of_week=DayOfWeek.MONDAY,
                start_time=time(8, 30),
                end_time=time(10, 0),
                teacher_id=teacher.id,
                course_id=course.id,
                batch_id=batch.id,
                room_id=room_101.id,
            ),
            self.db,
        )

        # Makeup booking occupies room_101 on Monday 2026-12-07 10:00-11:30
        booking = create_booking_endpoint(
            MakeupBookingCreate(
                booking_date=date(2026, 12, 7),
                start_time=time(10, 0),
                end_time=time(11, 30),
                teacher_id=teacher.id,
                course_id=course.id,
                batch_id=batch.id,
                room_id=room_101.id,
                reason="Extra lab prep",
            ),
            self.db,
        )
        self.assertIsNotNone(booking.room)
        self.assertEqual(booking.room.room_number, room_101.room_number)

        # Check slot availability for room_101 on Monday 2026-12-07
        slots_resp = classroom_slots_endpoint(
            classroom_id=room_101.id,
            target_date=date(2026, 12, 7),
            db=self.db,
        )
        self.assertEqual(slots_resp.available_slot_count, 4)
        self.assertFalse(slots_resp.slots[0].is_available)
        self.assertEqual(slots_resp.slots[0].conflict_source, "regular_timetable")
        self.assertFalse(slots_resp.slots[1].is_available)
        self.assertEqual(slots_resp.slots[1].conflict_source, "makeup_booking")
        self.assertTrue(slots_resp.slots[2].is_available)

        # Cancel booking and confirm 10:00-11:30 becomes available again
        cancel_booking_endpoint(
            booking.id, MakeupBookingCancel(cancellation_reason="Moved"), self.db
        )
        availability = room_availability_endpoint(
            target_date=date(2026, 12, 7),
            floor_id=room_101.floor_id,
            start_time=time(10, 0),
            end_time=time(11, 30),
            min_capacity=None,
            only_available=True,
            db=self.db,
        )
        available_room_ids = [
            item.classroom.id
            for fl in availability.floors
            for item in fl.classrooms
        ]
        self.assertIn(room_101.id, available_room_ids)

    def test_booking_and_timetable_reject_nonexistent_room_id(self) -> None:
        teacher = create_teacher_endpoint(
            TeacherCreate(
                employee_code="F-202",
                full_name="Mr. Usman Raza",
                email="usman@uni.edu",
            ),
            self.db,
        )
        course = create_course_endpoint(
            CourseCreate(code="CS-402", title="Compilers", credit_hours=3),
            self.db,
        )
        batch = create_batch_endpoint(
            StudentBatchCreate(
                program_name="BS Computer Science",
                semester=5,
                section="A",
                batch_code="BSCS-5A",
            ),
            self.db,
        )

        with self.assertRaises(AppException) as tt_missing_room:
            create_timetable_endpoint(
                RegularTimetableCreate(
                    day_of_week=DayOfWeek.TUESDAY,
                    start_time=time(9, 0),
                    end_time=time(10, 30),
                    teacher_id=teacher.id,
                    course_id=course.id,
                    batch_id=batch.id,
                    room_id=9999,
                ),
                self.db,
            )
        self.assertEqual(tt_missing_room.exception.status_code, 404)
        self.assertEqual(tt_missing_room.exception.error_code, "CLASSROOM_NOT_FOUND")

        with self.assertRaises(AppException) as bk_missing_room:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 8),
                    start_time=time(9, 0),
                    end_time=time(10, 30),
                    teacher_id=teacher.id,
                    course_id=course.id,
                    batch_id=batch.id,
                    room_id=9999,
                ),
                self.db,
            )
        self.assertEqual(bk_missing_room.exception.status_code, 404)
        self.assertEqual(bk_missing_room.exception.error_code, "CLASSROOM_NOT_FOUND")

    def test_inactive_classroom_and_in_use_delete_protections(self) -> None:
        floor = create_floor_endpoint(
            FloorCreate(floor_number=1, name="1st Floor"), self.db
        )
        room = create_classroom_endpoint(
            ClassroomCreate(
                floor_id=floor.id,
                room_number="101",
                name="Room 101",
                capacity=50,
                is_active=False,
            ),
            self.db,
        )
        teacher = create_teacher_endpoint(
            TeacherCreate(
                employee_code="F-203",
                full_name="Dr. Ali",
                email="ali@uni.edu",
            ),
            self.db,
        )
        course = create_course_endpoint(
            CourseCreate(code="CS-409", title="Networks", credit_hours=3),
            self.db,
        )
        batch = create_batch_endpoint(
            StudentBatchCreate(
                program_name="BS Computer Science",
                semester=7,
                section="A",
                batch_code="BSCS-7A",
            ),
            self.db,
        )

        # Inactive classroom rejected for booking
        with self.assertRaises(AppException) as inactive_ctx:
            create_booking_endpoint(
                MakeupBookingCreate(
                    booking_date=date(2026, 12, 8),
                    start_time=time(9, 0),
                    end_time=time(10, 30),
                    teacher_id=teacher.id,
                    course_id=course.id,
                    batch_id=batch.id,
                    room_id=room.id,
                ),
                self.db,
            )
        self.assertEqual(inactive_ctx.exception.status_code, 409)
        self.assertEqual(inactive_ctx.exception.error_code, "CLASSROOM_INACTIVE")

        # Activate room, create booking, then confirm room/floor cannot be deleted
        update_classroom_endpoint(room.id, ClassroomUpdate(is_active=True), self.db)
        create_booking_endpoint(
            MakeupBookingCreate(
                booking_date=date(2026, 12, 8),
                start_time=time(9, 0),
                end_time=time(10, 30),
                teacher_id=teacher.id,
                course_id=course.id,
                batch_id=batch.id,
                room_id=room.id,
            ),
            self.db,
        )
        with self.assertRaises(AppException) as in_use_room:
            delete_classroom_endpoint(room.id, self.db)
        self.assertEqual(in_use_room.exception.status_code, 409)
        self.assertEqual(in_use_room.exception.error_code, "CLASSROOM_IN_USE")

        with self.assertRaises(AppException) as in_use_floor:
            delete_floor_endpoint(floor.id, self.db)
        self.assertEqual(in_use_floor.exception.status_code, 409)
        self.assertEqual(in_use_floor.exception.error_code, "FLOOR_IN_USE")


if __name__ == "__main__":
    unittest.main()
