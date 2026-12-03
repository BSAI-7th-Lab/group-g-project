"""API routes for makeup class booking management and cancellation."""

from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Body, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.booking import BookingStatus
from app.schemas.booking import (
    MakeupBookingCancel,
    MakeupBookingCreate,
    MakeupBookingRead,
)
from app.services.booking_service import (
    cancel_makeup_booking,
    create_makeup_booking,
    get_booking_or_404,
    list_bookings,
)

router = APIRouter(prefix="/bookings", tags=["Makeup Bookings"])


@router.post(
    "",
    response_model=MakeupBookingRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create Makeup Class Booking",
)
def create_booking_endpoint(
    payload: MakeupBookingCreate,
    db: Session = Depends(get_db),
) -> MakeupBookingRead:
    """Create a makeup class booking after validating room, teacher, batch, and timetable conflicts."""
    return create_makeup_booking(db, payload)


@router.get(
    "",
    response_model=List[MakeupBookingRead],
    status_code=status.HTTP_200_OK,
    summary="List Makeup Class Bookings",
)
def list_bookings_endpoint(
    booking_date: Optional[date] = Query(default=None),
    teacher_id: Optional[int] = Query(default=None, ge=1),
    batch_id: Optional[int] = Query(default=None, ge=1),
    course_id: Optional[int] = Query(default=None, ge=1),
    room_id: Optional[int] = Query(default=None, ge=1),
    booking_status: Optional[BookingStatus] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
) -> List[MakeupBookingRead]:
    """Retrieve makeup class bookings with optional filters."""
    return list_bookings(
        db,
        booking_date=booking_date,
        teacher_id=teacher_id,
        batch_id=batch_id,
        course_id=course_id,
        room_id=room_id,
        booking_status=booking_status,
    )


@router.get(
    "/{booking_id}",
    response_model=MakeupBookingRead,
    status_code=status.HTTP_200_OK,
    summary="Get Makeup Booking Details",
)
def get_booking_endpoint(
    booking_id: int,
    db: Session = Depends(get_db),
) -> MakeupBookingRead:
    """Retrieve detailed information for a specific makeup booking."""
    return get_booking_or_404(db, booking_id)


@router.patch(
    "/{booking_id}/cancel",
    response_model=MakeupBookingRead,
    status_code=status.HTTP_200_OK,
    summary="Cancel Makeup Class Booking",
)
def cancel_booking_endpoint(
    booking_id: int,
    payload: Optional[MakeupBookingCancel] = Body(default=None),
    db: Session = Depends(get_db),
) -> MakeupBookingRead:
    """Cancel an active makeup booking and release the scheduled slot."""
    return cancel_makeup_booking(db, booking_id, payload)
