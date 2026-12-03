"""Service layer for Floors, Classrooms, and Room Availability / Slot Retrieval."""

from datetime import date, time
from typing import Dict, List, Optional, Tuple

from fastapi import status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import AppException
from app.models.booking import BookingStatus, MakeupBooking
from app.models.room import Classroom, Floor
from app.models.timetable import RegularTimetable
from app.schemas.room import (
    AvailabilityResponse,
    ClassroomAvailabilityRead,
    ClassroomCreate,
    ClassroomRead,
    ClassroomUpdate,
    FloorAvailabilityRead,
    FloorCreate,
    FloorRead,
    FloorUpdate,
    SlotAvailabilityRead,
)

# Standard 90-minute university class slots evaluated when no custom window is passed
STANDARD_TIME_SLOTS: List[Tuple[time, time]] = [
    (time(8, 30), time(10, 0)),
    (time(10, 0), time(11, 30)),
    (time(11, 30), time(13, 0)),
    (time(13, 30), time(15, 0)),
    (time(15, 0), time(16, 30)),
    (time(16, 30), time(18, 0)),
]


def create_floor(db: Session, payload: FloorCreate) -> Floor:
    """Create a new floor if floor_number is unique."""
    existing = db.scalar(
        select(Floor).where(Floor.floor_number == payload.floor_number)
    )
    if existing:
        raise AppException(
            message=f"Floor number {payload.floor_number} already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="FLOOR_ALREADY_EXISTS",
        )

    floor = Floor(**payload.model_dump())
    db.add(floor)
    db.commit()
    db.refresh(floor)
    return floor


def list_floors(db: Session) -> List[Floor]:
    """Return all floors with their classrooms ordered by floor_number."""
    stmt = (
        select(Floor)
        .options(joinedload(Floor.classrooms))
        .order_by(Floor.floor_number)
    )
    return list(db.scalars(stmt).unique().all())


def get_floor_or_404(db: Session, floor_id: int) -> Floor:
    """Fetch a floor with classrooms by ID or raise 404."""
    stmt = (
        select(Floor)
        .options(joinedload(Floor.classrooms))
        .where(Floor.id == floor_id)
    )
    floor = db.scalars(stmt).unique().first()
    if not floor:
        raise AppException(
            message=f"Floor with id {floor_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="FLOOR_NOT_FOUND",
        )
    return floor


def update_floor(db: Session, floor_id: int, payload: FloorUpdate) -> Floor:
    """Update floor metadata."""
    floor = get_floor_or_404(db, floor_id)
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(floor, field, value)
    db.commit()
    return get_floor_or_404(db, floor_id)


def delete_floor(db: Session, floor_id: int) -> None:
    """Delete a floor if none of its classrooms are linked to timetables or bookings."""
    floor = get_floor_or_404(db, floor_id)
    try:
        db.delete(floor)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppException(
            message="Floor cannot be deleted while its classrooms are referenced by timetables or bookings.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="FLOOR_IN_USE",
        ) from exc


def create_classroom(db: Session, payload: ClassroomCreate) -> Classroom:
    """Create a classroom on an existing floor."""
    get_floor_or_404(db, payload.floor_id)

    existing = db.scalar(
        select(Classroom).where(Classroom.room_number == payload.room_number)
    )
    if existing:
        raise AppException(
            message=f"Classroom '{payload.room_number}' already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="CLASSROOM_ALREADY_EXISTS",
        )

    classroom = Classroom(**payload.model_dump())
    db.add(classroom)
    db.commit()
    return get_classroom_or_404(db, classroom.id)


def list_classrooms(
    db: Session,
    *,
    floor_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    min_capacity: Optional[int] = None,
    room_type: Optional[str] = None,
) -> List[Classroom]:
    """List classrooms with optional floor, status, capacity, and type filters."""
    stmt = select(Classroom).options(joinedload(Classroom.floor))
    if floor_id is not None:
        stmt = stmt.where(Classroom.floor_id == floor_id)
    if is_active is not None:
        stmt = stmt.where(Classroom.is_active == is_active)
    if min_capacity is not None:
        stmt = stmt.where(Classroom.capacity >= min_capacity)
    if room_type is not None:
        stmt = stmt.where(Classroom.room_type == room_type)

    stmt = stmt.order_by(Classroom.floor_id, Classroom.room_number)
    return list(db.scalars(stmt).unique().all())


def get_classroom_or_404(db: Session, classroom_id: int) -> Classroom:
    """Fetch a classroom with floor info by ID or raise 404."""
    stmt = (
        select(Classroom)
        .options(joinedload(Classroom.floor))
        .where(Classroom.id == classroom_id)
    )
    classroom = db.scalars(stmt).unique().first()
    if not classroom:
        raise AppException(
            message=f"Classroom with id {classroom_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="CLASSROOM_NOT_FOUND",
        )
    return classroom


def update_classroom(
    db: Session, classroom_id: int, payload: ClassroomUpdate
) -> Classroom:
    """Update classroom fields with uniqueness and floor validation."""
    classroom = get_classroom_or_404(db, classroom_id)
    updates = payload.model_dump(exclude_unset=True)

    if "floor_id" in updates:
        get_floor_or_404(db, updates["floor_id"])
    if "room_number" in updates and updates["room_number"] != classroom.room_number:
        duplicate = db.scalar(
            select(Classroom).where(Classroom.room_number == updates["room_number"])
        )
        if duplicate:
            raise AppException(
                message=f"Classroom '{updates['room_number']}' already exists.",
                status_code=status.HTTP_409_CONFLICT,
                error_code="CLASSROOM_ALREADY_EXISTS",
            )

    for field, value in updates.items():
        setattr(classroom, field, value)
    db.commit()
    return get_classroom_or_404(db, classroom_id)


def delete_classroom(db: Session, classroom_id: int) -> None:
    """Delete a classroom if not referenced by regular timetables or bookings."""
    classroom = get_classroom_or_404(db, classroom_id)
    try:
        db.delete(classroom)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppException(
            message="Classroom cannot be deleted because it is referenced by timetables or bookings.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="CLASSROOM_IN_USE",
        ) from exc


def seed_floors_and_classrooms(db: Session) -> Dict[str, int]:
    """Idempotently seed 3 university floors with 4 classrooms per floor (12 total)."""
    floors_spec = [
        (1, "1st Floor", "Ground/First floor lecture halls"),
        (2, "2nd Floor", "Second floor lecture halls & labs"),
        (3, "3rd Floor", "Third floor senior seminar & CS/AI labs"),
    ]
    floors_created = 0
    classrooms_created = 0

    for floor_num, floor_name, desc in floors_spec:
        floor = db.scalar(select(Floor).where(Floor.floor_number == floor_num))
        if not floor:
            floor = Floor(floor_number=floor_num, name=floor_name, description=desc)
            db.add(floor)
            db.flush()
            floors_created += 1

        for idx in range(1, 5):
            room_num = f"{floor_num}0{idx}"
            room = db.scalar(select(Classroom).where(Classroom.room_number == room_num))
            if not room:
                room_type = "Computer Lab" if idx == 4 else "Lecture Hall"
                capacity = 40 if idx == 4 else 55
                db.add(
                    Classroom(
                        floor_id=floor.id,
                        room_number=room_num,
                        name=f"{'Lab' if idx == 4 else 'Room'} {room_num}",
                        capacity=capacity,
                        room_type=room_type,
                        is_active=True,
                    )
                )
                classrooms_created += 1

    db.commit()
    return {
        "floors_created": floors_created,
        "classrooms_created": classrooms_created,
    }


def _evaluate_classroom_slots(
    *,
    classroom: Classroom,
    target_date: date,
    windows: List[Tuple[time, time]],
    timetable_slots: List[RegularTimetable],
    active_bookings: List[MakeupBooking],
) -> ClassroomAvailabilityRead:
    """Compute availability for each requested time window of a single classroom."""
    slot_results: List[SlotAvailabilityRead] = []

    for win_start, win_end in windows:
        conflict_source: Optional[str] = None
        conflict_detail: Optional[str] = None

        for tt in timetable_slots:
            if tt.room_id == classroom.id and tt.start_time < win_end and tt.end_time > win_start:
                conflict_source = "regular_timetable"
                conflict_detail = (
                    f"Regular timetable slot #{tt.id} "
                    f"({tt.start_time.strftime('%H:%M')}-{tt.end_time.strftime('%H:%M')})"
                )
                break

        if conflict_source is None:
            for bk in active_bookings:
                if bk.room_id == classroom.id and bk.start_time < win_end and bk.end_time > win_start:
                    conflict_source = "makeup_booking"
                    conflict_detail = (
                        f"Makeup booking #{bk.id} on {target_date.isoformat()} "
                        f"({bk.start_time.strftime('%H:%M')}-{bk.end_time.strftime('%H:%M')})"
                    )
                    break

        slot_results.append(
            SlotAvailabilityRead(
                start_time=win_start,
                end_time=win_end,
                is_available=conflict_source is None,
                conflict_source=conflict_source,
                conflict_detail=conflict_detail,
            )
        )

    available_count = sum(1 for item in slot_results if item.is_available)
    return ClassroomAvailabilityRead(
        classroom=ClassroomRead.model_validate(classroom),
        has_available_slots=available_count > 0,
        available_slot_count=available_count,
        slots=slot_results,
    )


def get_room_availability(
    db: Session,
    *,
    target_date: date,
    floor_id: Optional[int] = None,
    start_time: Optional[time] = None,
    end_time: Optional[time] = None,
    min_capacity: Optional[int] = None,
    only_available: bool = False,
) -> AvailabilityResponse:
    """Retrieve available floors, classrooms, and time slots for a chosen makeup date."""
    if (start_time is None) != (end_time is None):
        raise AppException(
            message="Both start_time and end_time must be provided together.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_TIME_FILTER",
        )
    if start_time is not None and end_time is not None and end_time <= start_time:
        raise AppException(
            message="end_time must be strictly after start_time.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_TIME_RANGE",
        )

    windows = (
        [(start_time, end_time)]
        if start_time is not None and end_time is not None
        else STANDARD_TIME_SLOTS
    )
    weekday = target_date.strftime("%A")

    floor_stmt = select(Floor).order_by(Floor.floor_number)
    if floor_id is not None:
        get_floor_or_404(db, floor_id)
        floor_stmt = floor_stmt.where(Floor.id == floor_id)
    floors = list(db.scalars(floor_stmt).all())

    room_stmt = select(Classroom).where(Classroom.is_active.is_(True))
    if floor_id is not None:
        room_stmt = room_stmt.where(Classroom.floor_id == floor_id)
    if min_capacity is not None:
        room_stmt = room_stmt.where(Classroom.capacity >= min_capacity)
    room_stmt = room_stmt.order_by(Classroom.floor_id, Classroom.room_number)
    classrooms = list(db.scalars(room_stmt).all())

    timetable_slots = list(
        db.scalars(
            select(RegularTimetable).where(RegularTimetable.day_of_week == weekday)
        ).all()
    )
    active_bookings = list(
        db.scalars(
            select(MakeupBooking).where(
                MakeupBooking.booking_date == target_date,
                MakeupBooking.status == BookingStatus.SCHEDULED.value,
            )
        ).all()
    )

    rooms_by_floor: Dict[int, List[Classroom]] = {}
    for room in classrooms:
        rooms_by_floor.setdefault(room.floor_id, []).append(room)

    floor_results: List[FloorAvailabilityRead] = []
    for floor in floors:
        floor_rooms = rooms_by_floor.get(floor.id, [])
        evaluated_rooms: List[ClassroomAvailabilityRead] = []
        for room in floor_rooms:
            evaluated = _evaluate_classroom_slots(
                classroom=room,
                target_date=target_date,
                windows=windows,
                timetable_slots=timetable_slots,
                active_bookings=active_bookings,
            )
            if only_available and not evaluated.has_available_slots:
                continue
            evaluated_rooms.append(evaluated)

        if only_available and not evaluated_rooms:
            continue

        floor_results.append(
            FloorAvailabilityRead(
                floor=FloorRead.model_validate(floor),
                classrooms=evaluated_rooms,
            )
        )

    return AvailabilityResponse(
        target_date=target_date,
        day_of_week=weekday,
        floors=floor_results,
    )


def get_classroom_slots(
    db: Session,
    *,
    classroom_id: int,
    target_date: date,
) -> ClassroomAvailabilityRead:
    """Retrieve standard slot availability for a specific classroom on a given date."""
    classroom = get_classroom_or_404(db, classroom_id)
    weekday = target_date.strftime("%A")

    timetable_slots = list(
        db.scalars(
            select(RegularTimetable).where(
                RegularTimetable.room_id == classroom_id,
                RegularTimetable.day_of_week == weekday,
            )
        ).all()
    )
    active_bookings = list(
        db.scalars(
            select(MakeupBooking).where(
                MakeupBooking.room_id == classroom_id,
                MakeupBooking.booking_date == target_date,
                MakeupBooking.status == BookingStatus.SCHEDULED.value,
            )
        ).all()
    )

    return _evaluate_classroom_slots(
        classroom=classroom,
        target_date=target_date,
        windows=STANDARD_TIME_SLOTS,
        timetable_slots=timetable_slots,
        active_bookings=active_bookings,
    )
