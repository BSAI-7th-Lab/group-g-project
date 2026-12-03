"""Conflict detection and validation service for makeup class bookings."""

from datetime import date, time
from typing import Any, Dict, List

from fastapi import status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.booking import BookingStatus, MakeupBooking
from app.services.timetable_service import (
    date_to_day_of_week,
    get_timetable_conflicts_for_date,
)


def detect_booking_conflicts(
    db: Session,
    *,
    booking_date: date,
    start_time: time,
    end_time: time,
    room_id: int,
    teacher_id: int,
    batch_id: int,
    course_id: int,
) -> List[Dict[str, Any]]:
    """Detect all schedule conflicts across active makeup bookings and regular timetables.

    Checks:
    1. Duplicate exact booking (same date, time window, room, teacher, batch, course).
    2. Room overlap with an existing SCHEDULED makeup booking.
    3. Teacher overlap with an existing SCHEDULED makeup booking.
    4. Student batch overlap with an existing SCHEDULED makeup booking.
    5. Room, teacher, or batch overlap with the regular university timetable.
    """
    conflicts: List[Dict[str, Any]] = []

    active_booking_stmt = select(MakeupBooking).where(
        MakeupBooking.status == BookingStatus.SCHEDULED.value,
        MakeupBooking.booking_date == booking_date,
        MakeupBooking.start_time < end_time,
        MakeupBooking.end_time > start_time,
        or_(
            MakeupBooking.room_id == room_id,
            MakeupBooking.teacher_id == teacher_id,
            MakeupBooking.batch_id == batch_id,
        ),
    )
    overlapping_bookings = list(db.scalars(active_booking_stmt).all())

    for existing in overlapping_bookings:
        time_window = f"{existing.start_time.strftime('%H:%M')}-{existing.end_time.strftime('%H:%M')}"
        is_exact_duplicate = (
            existing.start_time == start_time
            and existing.end_time == end_time
            and existing.room_id == room_id
            and existing.teacher_id == teacher_id
            and existing.batch_id == batch_id
            and existing.course_id == course_id
        )
        if is_exact_duplicate:
            conflicts.append(
                {
                    "type": "DUPLICATE_BOOKING",
                    "source": "makeup_booking",
                    "conflicting_id": existing.id,
                    "message": (
                        f"Identical makeup booking #{existing.id} already exists for "
                        f"{booking_date.isoformat()} ({time_window})."
                    ),
                }
            )
            continue

        if existing.room_id == room_id:
            conflicts.append(
                {
                    "type": "ROOM_BOOKING_CONFLICT",
                    "source": "makeup_booking",
                    "conflicting_id": existing.id,
                    "resource_id": room_id,
                    "message": (
                        f"Room {room_id} is already booked by makeup booking #{existing.id} "
                        f"on {booking_date.isoformat()} ({time_window})."
                    ),
                }
            )
        if existing.teacher_id == teacher_id:
            conflicts.append(
                {
                    "type": "TEACHER_BOOKING_CONFLICT",
                    "source": "makeup_booking",
                    "conflicting_id": existing.id,
                    "resource_id": teacher_id,
                    "message": (
                        f"Teacher {teacher_id} already has makeup booking #{existing.id} "
                        f"on {booking_date.isoformat()} ({time_window})."
                    ),
                }
            )
        if existing.batch_id == batch_id:
            conflicts.append(
                {
                    "type": "BATCH_BOOKING_CONFLICT",
                    "source": "makeup_booking",
                    "conflicting_id": existing.id,
                    "resource_id": batch_id,
                    "message": (
                        f"Student batch {batch_id} already has makeup booking #{existing.id} "
                        f"on {booking_date.isoformat()} ({time_window})."
                    ),
                }
            )

    timetable_overlaps = get_timetable_conflicts_for_date(
        db,
        target_date=booking_date,
        start_time=start_time,
        end_time=end_time,
        room_id=room_id,
        teacher_id=teacher_id,
        batch_id=batch_id,
    )
    weekday = date_to_day_of_week(booking_date)

    for slot in timetable_overlaps:
        time_window = f"{slot.start_time.strftime('%H:%M')}-{slot.end_time.strftime('%H:%M')}"
        if slot.room_id == room_id:
            conflicts.append(
                {
                    "type": "REGULAR_TIMETABLE_ROOM_CONFLICT",
                    "source": "regular_timetable",
                    "conflicting_id": slot.id,
                    "resource_id": room_id,
                    "message": (
                        f"Room {room_id} is occupied by regular timetable slot #{slot.id} "
                        f"every {weekday} ({time_window})."
                    ),
                }
            )
        if slot.teacher_id == teacher_id:
            conflicts.append(
                {
                    "type": "REGULAR_TIMETABLE_TEACHER_CONFLICT",
                    "source": "regular_timetable",
                    "conflicting_id": slot.id,
                    "resource_id": teacher_id,
                    "message": (
                        f"Teacher {teacher_id} has regular timetable slot #{slot.id} "
                        f"every {weekday} ({time_window})."
                    ),
                }
            )
        if slot.batch_id == batch_id:
            conflicts.append(
                {
                    "type": "REGULAR_TIMETABLE_BATCH_CONFLICT",
                    "source": "regular_timetable",
                    "conflicting_id": slot.id,
                    "resource_id": batch_id,
                    "message": (
                        f"Student batch {batch_id} has regular timetable slot #{slot.id} "
                        f"every {weekday} ({time_window})."
                    ),
                }
            )

    return conflicts


def ensure_no_booking_conflicts(
    db: Session,
    *,
    booking_date: date,
    start_time: time,
    end_time: time,
    room_id: int,
    teacher_id: int,
    batch_id: int,
    course_id: int,
) -> None:
    """Raise a 409 Conflict AppException if any booking or timetable clash exists."""
    conflicts = detect_booking_conflicts(
        db,
        booking_date=booking_date,
        start_time=start_time,
        end_time=end_time,
        room_id=room_id,
        teacher_id=teacher_id,
        batch_id=batch_id,
        course_id=course_id,
    )
    if conflicts:
        primary_message = conflicts[0]["message"]
        raise AppException(
            message=f"Booking conflict detected: {primary_message}",
            status_code=status.HTTP_409_CONFLICT,
            error_code="BOOKING_CONFLICT",
            details={"conflicts": conflicts},
        )
