"""API routes for Floors, Classrooms, and Room Availability / Slot Retrieval (Aiman)."""

from datetime import date, time
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.room import (
    AvailabilityResponse,
    ClassroomAvailabilityRead,
    ClassroomCreate,
    ClassroomRead,
    ClassroomUpdate,
    ClassroomWithFloorRead,
    FloorCreate,
    FloorRead,
    FloorUpdate,
    FloorWithClassroomsRead,
)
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

router = APIRouter(tags=["Floors & Classrooms"])


# --- Floor Management ---


@router.post(
    "/floors",
    response_model=FloorRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create Floor",
)
def create_floor_endpoint(
    payload: FloorCreate,
    db: Session = Depends(get_db),
) -> FloorRead:
    """Create a university floor."""
    return create_floor(db, payload)


@router.get(
    "/floors",
    response_model=List[FloorWithClassroomsRead],
    status_code=status.HTTP_200_OK,
    summary="List Floors",
)
def list_floors_endpoint(
    db: Session = Depends(get_db),
) -> List[FloorWithClassroomsRead]:
    """List all floors with their classrooms."""
    return list_floors(db)


@router.get(
    "/floors/{floor_id}",
    response_model=FloorWithClassroomsRead,
    status_code=status.HTTP_200_OK,
    summary="Get Floor Details",
)
def get_floor_endpoint(
    floor_id: int,
    db: Session = Depends(get_db),
) -> FloorWithClassroomsRead:
    """Retrieve a single floor and its classrooms."""
    return get_floor_or_404(db, floor_id)


@router.patch(
    "/floors/{floor_id}",
    response_model=FloorWithClassroomsRead,
    status_code=status.HTTP_200_OK,
    summary="Update Floor",
)
def update_floor_endpoint(
    floor_id: int,
    payload: FloorUpdate,
    db: Session = Depends(get_db),
) -> FloorWithClassroomsRead:
    """Update floor details."""
    return update_floor(db, floor_id, payload)


@router.delete(
    "/floors/{floor_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Floor",
)
def delete_floor_endpoint(
    floor_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Delete a floor when no classrooms are referenced by timetables or bookings."""
    delete_floor(db, floor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Classroom Management ---


@router.post(
    "/classrooms",
    response_model=ClassroomWithFloorRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create Classroom",
)
def create_classroom_endpoint(
    payload: ClassroomCreate,
    db: Session = Depends(get_db),
) -> ClassroomWithFloorRead:
    """Create a classroom on an existing floor."""
    return create_classroom(db, payload)


@router.get(
    "/classrooms",
    response_model=List[ClassroomWithFloorRead],
    status_code=status.HTTP_200_OK,
    summary="List Classrooms",
)
def list_classrooms_endpoint(
    floor_id: Optional[int] = Query(default=None, ge=1),
    is_active: Optional[bool] = Query(default=None),
    min_capacity: Optional[int] = Query(default=None, ge=1),
    room_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> List[ClassroomWithFloorRead]:
    """List classrooms with optional floor, active status, capacity, and type filters."""
    return list_classrooms(
        db,
        floor_id=floor_id,
        is_active=is_active,
        min_capacity=min_capacity,
        room_type=room_type,
    )


@router.post(
    "/classrooms/seed",
    response_model=Dict[str, int],
    status_code=status.HTTP_200_OK,
    summary="Seed 3 Floors and 12 Classrooms",
)
def seed_classrooms_endpoint(db: Session = Depends(get_db)) -> Dict[str, int]:
    """Idempotently seed 3 university floors with 4 classrooms per floor."""
    return seed_floors_and_classrooms(db)


@router.get(
    "/classrooms/{classroom_id}",
    response_model=ClassroomWithFloorRead,
    status_code=status.HTTP_200_OK,
    summary="Get Classroom Details",
)
def get_classroom_endpoint(
    classroom_id: int,
    db: Session = Depends(get_db),
) -> ClassroomWithFloorRead:
    """Retrieve a single classroom by ID."""
    return get_classroom_or_404(db, classroom_id)


@router.patch(
    "/classrooms/{classroom_id}",
    response_model=ClassroomWithFloorRead,
    status_code=status.HTTP_200_OK,
    summary="Update Classroom",
)
def update_classroom_endpoint(
    classroom_id: int,
    payload: ClassroomUpdate,
    db: Session = Depends(get_db),
) -> ClassroomWithFloorRead:
    """Update classroom attributes."""
    return update_classroom(db, classroom_id, payload)


@router.delete(
    "/classrooms/{classroom_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Classroom",
)
def delete_classroom_endpoint(
    classroom_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Delete a classroom if not referenced by timetables or bookings."""
    delete_classroom(db, classroom_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# --- Room Availability & Slot Retrieval ---


@router.get(
    "/rooms/availability",
    response_model=AvailabilityResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Available Floors, Classrooms, and Time Slots",
)
def room_availability_endpoint(
    target_date: date = Query(..., description="Makeup class date (YYYY-MM-DD)."),
    floor_id: Optional[int] = Query(default=None, ge=1),
    start_time: Optional[time] = Query(default=None),
    end_time: Optional[time] = Query(default=None),
    min_capacity: Optional[int] = Query(default=None, ge=1),
    only_available: bool = Query(
        default=False,
        description="If true, return only classrooms/floors with at least one free slot.",
    ),
    db: Session = Depends(get_db),
) -> AvailabilityResponse:
    """Retrieve floor/classroom slot availability against regular timetables and active bookings."""
    return get_room_availability(
        db,
        target_date=target_date,
        floor_id=floor_id,
        start_time=start_time,
        end_time=end_time,
        min_capacity=min_capacity,
        only_available=only_available,
    )


@router.get(
    "/classrooms/{classroom_id}/slots",
    response_model=ClassroomAvailabilityRead,
    status_code=status.HTTP_200_OK,
    summary="Get Classroom Time Slots for a Date",
)
def classroom_slots_endpoint(
    classroom_id: int,
    target_date: date = Query(..., description="Makeup class date (YYYY-MM-DD)."),
    db: Session = Depends(get_db),
) -> ClassroomAvailabilityRead:
    """Retrieve standard slot availability for a single classroom on the specified date."""
    return get_classroom_slots(db, classroom_id=classroom_id, target_date=target_date)
