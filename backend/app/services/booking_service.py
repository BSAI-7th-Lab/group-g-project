"""Service layer for creating, querying, and cancelling makeup class bookings."""

from datetime import date, datetime, timezone
from typing import List, Optional

from fastapi import status
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import AppException
from app.models.booking import BookingStatus, MakeupBooking
from app.schemas.booking import MakeupBookingCancel, MakeupBookingCreate
from app.services.academic_service import (
    get_batch_or_404,
    get_course_or_404,
    get_teacher_or_404,
)
from app.services.conflict_service import ensure_no_booking_conflicts
from app.services.room_service import get_classroom_or_404
from app.services.timetable_service import get_timetable_entry_or_404


def _acquire_sqlite_write_lock(db: Session) -> None:
    """Acquire an immediate write lock on SQLite to prevent concurrent double-booking races."""
    bind = db.get_bind()
    if bind is not None and bind.dialect.name == "sqlite" and not db.in_transaction():
        db.execute(text("BEGIN IMMEDIATE"))


def create_makeup_booking(
    db: Session, payload: MakeupBookingCreate
) -> MakeupBooking:
    """Validate entities & schedule conflicts, then persist a makeup booking."""
    _acquire_sqlite_write_lock(db)
    try:
        get_teacher_or_404(db, payload.teacher_id)
        get_course_or_404(db, payload.course_id)
        get_batch_or_404(db, payload.batch_id)
        classroom = get_classroom_or_404(db, payload.room_id)
        if not classroom.is_active:
            raise AppException(
                message=f"Classroom {payload.room_id} is currently inactive.",
                status_code=status.HTTP_409_CONFLICT,
                error_code="CLASSROOM_INACTIVE",
            )

        if payload.regular_timetable_id is not None:
            get_timetable_entry_or_404(db, payload.regular_timetable_id)

        ensure_no_booking_conflicts(
            db,
            booking_date=payload.booking_date,
            start_time=payload.start_time,
            end_time=payload.end_time,
            room_id=payload.room_id,
            teacher_id=payload.teacher_id,
            batch_id=payload.batch_id,
            course_id=payload.course_id,
        )

        booking = MakeupBooking(
            booking_date=payload.booking_date,
            start_time=payload.start_time,
            end_time=payload.end_time,
            teacher_id=payload.teacher_id,
            course_id=payload.course_id,
            batch_id=payload.batch_id,
            room_id=payload.room_id,
            regular_timetable_id=payload.regular_timetable_id,
            reason=payload.reason,
            status=BookingStatus.SCHEDULED.value,
        )
        db.add(booking)
        db.commit()
    except AppException:
        db.rollback()
        raise
    except IntegrityError as exc:
        db.rollback()
        raise AppException(
            message="Booking could not be saved due to a database constraint conflict.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="BOOKING_CONSTRAINT_CONFLICT",
        ) from exc

    return get_booking_or_404(db, booking.id)


def list_bookings(
    db: Session,
    *,
    booking_date: Optional[date] = None,
    teacher_id: Optional[int] = None,
    batch_id: Optional[int] = None,
    course_id: Optional[int] = None,
    room_id: Optional[int] = None,
    booking_status: Optional[BookingStatus] = None,
) -> List[MakeupBooking]:
    """List makeup bookings with optional filters."""
    stmt = select(MakeupBooking).options(
        joinedload(MakeupBooking.teacher),
        joinedload(MakeupBooking.course),
        joinedload(MakeupBooking.batch),
        joinedload(MakeupBooking.room),
        joinedload(MakeupBooking.regular_timetable),
    )

    if booking_date is not None:
        stmt = stmt.where(MakeupBooking.booking_date == booking_date)
    if teacher_id is not None:
        stmt = stmt.where(MakeupBooking.teacher_id == teacher_id)
    if batch_id is not None:
        stmt = stmt.where(MakeupBooking.batch_id == batch_id)
    if course_id is not None:
        stmt = stmt.where(MakeupBooking.course_id == course_id)
    if room_id is not None:
        stmt = stmt.where(MakeupBooking.room_id == room_id)
    if booking_status is not None:
        stmt = stmt.where(MakeupBooking.status == booking_status.value)

    stmt = stmt.order_by(MakeupBooking.booking_date, MakeupBooking.start_time)
    return list(db.scalars(stmt).unique().all())


def get_booking_or_404(db: Session, booking_id: int) -> MakeupBooking:
    """Retrieve a single makeup booking with related records or raise 404."""
    stmt = (
        select(MakeupBooking)
        .options(
            joinedload(MakeupBooking.teacher),
            joinedload(MakeupBooking.course),
            joinedload(MakeupBooking.batch),
            joinedload(MakeupBooking.room),
            joinedload(MakeupBooking.regular_timetable),
        )
        .where(MakeupBooking.id == booking_id)
    )
    booking = db.scalars(stmt).unique().first()
    if not booking:
        raise AppException(
            message=f"Makeup booking with id {booking_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="BOOKING_NOT_FOUND",
        )
    return booking


def cancel_makeup_booking(
    db: Session,
    booking_id: int,
    payload: Optional[MakeupBookingCancel] = None,
) -> MakeupBooking:
    """Cancel a scheduled makeup booking so its slot becomes available again."""
    booking = get_booking_or_404(db, booking_id)
    if booking.status == BookingStatus.CANCELLED.value:
        raise AppException(
            message=f"Makeup booking {booking_id} is already cancelled.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="BOOKING_ALREADY_CANCELLED",
        )

    booking.status = BookingStatus.CANCELLED.value
    booking.cancelled_at = datetime.now(timezone.utc)
    if payload and payload.cancellation_reason:
        booking.cancellation_reason = payload.cancellation_reason

    db.commit()
    return get_booking_or_404(db, booking_id)
