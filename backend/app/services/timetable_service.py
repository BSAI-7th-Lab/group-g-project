"""Service layer for managing and querying the regular university timetable."""

from datetime import date, time
from typing import List, Optional

from fastapi import status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import AppException
from app.models.timetable import DayOfWeek, RegularTimetable
from app.schemas.timetable import RegularTimetableCreate, RegularTimetableUpdate
from app.services.academic_service import (
    get_batch_or_404,
    get_course_or_404,
    get_teacher_or_404,
)
from app.services.room_service import get_classroom_or_404


def date_to_day_of_week(target_date: date) -> str:
    """Convert a calendar date into the matching DayOfWeek string (e.g., 'Monday')."""
    return target_date.strftime("%A")


def find_overlapping_timetable_slots(
    db: Session,
    *,
    day_of_week: str,
    start_time: time,
    end_time: time,
    room_id: int,
    teacher_id: int,
    batch_id: int,
    exclude_timetable_id: Optional[int] = None,
) -> List[RegularTimetable]:
    """Return regular timetable entries on the given weekday overlapping in room, teacher, or batch."""
    stmt = (
        select(RegularTimetable)
        .options(
            joinedload(RegularTimetable.teacher),
            joinedload(RegularTimetable.course),
            joinedload(RegularTimetable.batch),
            joinedload(RegularTimetable.room),
        )
        .where(
            RegularTimetable.day_of_week == day_of_week,
            RegularTimetable.start_time < end_time,
            RegularTimetable.end_time > start_time,
            or_(
                RegularTimetable.room_id == room_id,
                RegularTimetable.teacher_id == teacher_id,
                RegularTimetable.batch_id == batch_id,
            ),
        )
    )
    if exclude_timetable_id is not None:
        stmt = stmt.where(RegularTimetable.id != exclude_timetable_id)
    return list(db.scalars(stmt).unique().all())


def get_timetable_conflicts_for_date(
    db: Session,
    *,
    target_date: date,
    start_time: time,
    end_time: time,
    room_id: int,
    teacher_id: int,
    batch_id: int,
) -> List[RegularTimetable]:
    """Check regular timetable conflicts for a specific calendar date and time window."""
    weekday = date_to_day_of_week(target_date)
    return find_overlapping_timetable_slots(
        db,
        day_of_week=weekday,
        start_time=start_time,
        end_time=end_time,
        room_id=room_id,
        teacher_id=teacher_id,
        batch_id=batch_id,
    )


def _validate_timetable_slot(
    db: Session,
    *,
    day_of_week: str,
    start_time: time,
    end_time: time,
    teacher_id: int,
    course_id: int,
    batch_id: int,
    room_id: int,
    exclude_timetable_id: Optional[int] = None,
) -> None:
    """Validate referenced entities, time range, active room, and timetable overlaps."""
    if end_time <= start_time:
        raise AppException(
            message="end_time must be strictly after start_time.",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="INVALID_TIME_RANGE",
        )

    get_teacher_or_404(db, teacher_id)
    get_course_or_404(db, course_id)
    get_batch_or_404(db, batch_id)
    classroom = get_classroom_or_404(db, room_id)
    if not classroom.is_active:
        raise AppException(
            message=f"Classroom {room_id} is currently inactive.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="CLASSROOM_INACTIVE",
        )

    overlaps = find_overlapping_timetable_slots(
        db,
        day_of_week=day_of_week,
        start_time=start_time,
        end_time=end_time,
        room_id=room_id,
        teacher_id=teacher_id,
        batch_id=batch_id,
        exclude_timetable_id=exclude_timetable_id,
    )
    if overlaps:
        conflict_reasons = []
        for slot in overlaps:
            if slot.room_id == room_id:
                conflict_reasons.append(f"room {room_id} is already scheduled")
            if slot.teacher_id == teacher_id:
                conflict_reasons.append(f"teacher {teacher_id} is already scheduled")
            if slot.batch_id == batch_id:
                conflict_reasons.append(f"batch {batch_id} already has a class")
        raise AppException(
            message="Regular timetable slot conflicts with an existing timetable entry.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="TIMETABLE_CONFLICT",
            details={
                "day_of_week": day_of_week,
                "conflicts": sorted(set(conflict_reasons)),
                "conflicting_timetable_ids": [slot.id for slot in overlaps],
            },
        )


def create_timetable_entry(
    db: Session, payload: RegularTimetableCreate
) -> RegularTimetable:
    """Create a regular timetable slot after validating referenced entities and overlaps."""
    _validate_timetable_slot(
        db,
        day_of_week=payload.day_of_week.value,
        start_time=payload.start_time,
        end_time=payload.end_time,
        teacher_id=payload.teacher_id,
        course_id=payload.course_id,
        batch_id=payload.batch_id,
        room_id=payload.room_id,
    )

    entry = RegularTimetable(
        day_of_week=payload.day_of_week.value,
        start_time=payload.start_time,
        end_time=payload.end_time,
        teacher_id=payload.teacher_id,
        course_id=payload.course_id,
        batch_id=payload.batch_id,
        room_id=payload.room_id,
    )
    db.add(entry)
    db.commit()
    return get_timetable_entry_or_404(db, entry.id)


def update_timetable_entry(
    db: Session, timetable_id: int, payload: RegularTimetableUpdate
) -> RegularTimetable:
    """Update an existing regular timetable slot after validating overlaps."""
    entry = get_timetable_entry_or_404(db, timetable_id)
    updates = payload.model_dump(exclude_unset=True)

    next_day = (
        updates["day_of_week"].value
        if "day_of_week" in updates
        else entry.day_of_week
    )
    next_start = updates.get("start_time", entry.start_time)
    next_end = updates.get("end_time", entry.end_time)
    next_teacher = updates.get("teacher_id", entry.teacher_id)
    next_course = updates.get("course_id", entry.course_id)
    next_batch = updates.get("batch_id", entry.batch_id)
    next_room = updates.get("room_id", entry.room_id)

    _validate_timetable_slot(
        db,
        day_of_week=next_day,
        start_time=next_start,
        end_time=next_end,
        teacher_id=next_teacher,
        course_id=next_course,
        batch_id=next_batch,
        room_id=next_room,
        exclude_timetable_id=timetable_id,
    )

    entry.day_of_week = next_day
    entry.start_time = next_start
    entry.end_time = next_end
    entry.teacher_id = next_teacher
    entry.course_id = next_course
    entry.batch_id = next_batch
    entry.room_id = next_room
    db.commit()
    return get_timetable_entry_or_404(db, timetable_id)


def list_timetable_entries(
    db: Session,
    *,
    day_of_week: Optional[DayOfWeek] = None,
    target_date: Optional[date] = None,
    room_id: Optional[int] = None,
    teacher_id: Optional[int] = None,
    batch_id: Optional[int] = None,
    course_id: Optional[int] = None,
) -> List[RegularTimetable]:
    """Retrieve regular timetable entries filtered by weekday, date, room, teacher, batch, or course."""
    stmt = select(RegularTimetable).options(
        joinedload(RegularTimetable.teacher),
        joinedload(RegularTimetable.course),
        joinedload(RegularTimetable.batch),
        joinedload(RegularTimetable.room),
    )

    resolved_day: Optional[str] = None
    if day_of_week is not None:
        resolved_day = day_of_week.value
    elif target_date is not None:
        resolved_day = date_to_day_of_week(target_date)

    if resolved_day is not None:
        stmt = stmt.where(RegularTimetable.day_of_week == resolved_day)
    if room_id is not None:
        stmt = stmt.where(RegularTimetable.room_id == room_id)
    if teacher_id is not None:
        stmt = stmt.where(RegularTimetable.teacher_id == teacher_id)
    if batch_id is not None:
        stmt = stmt.where(RegularTimetable.batch_id == batch_id)
    if course_id is not None:
        stmt = stmt.where(RegularTimetable.course_id == course_id)

    stmt = stmt.order_by(
        RegularTimetable.day_of_week,
        RegularTimetable.start_time,
        RegularTimetable.room_id,
    )
    return list(db.scalars(stmt).unique().all())


def get_timetable_entry_or_404(db: Session, timetable_id: int) -> RegularTimetable:
    """Fetch a single regular timetable entry with related records or raise 404."""
    stmt = (
        select(RegularTimetable)
        .options(
            joinedload(RegularTimetable.teacher),
            joinedload(RegularTimetable.course),
            joinedload(RegularTimetable.batch),
            joinedload(RegularTimetable.room),
        )
        .where(RegularTimetable.id == timetable_id)
    )
    entry = db.scalars(stmt).unique().first()
    if not entry:
        raise AppException(
            message=f"Regular timetable entry with id {timetable_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="TIMETABLE_NOT_FOUND",
        )
    return entry


def delete_timetable_entry(db: Session, timetable_id: int) -> None:
    """Delete a regular timetable entry by ID."""
    entry = get_timetable_entry_or_404(db, timetable_id)
    db.delete(entry)
    db.commit()
