"""API routes for regular university timetable management."""

from datetime import date
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.timetable import DayOfWeek
from app.schemas.timetable import (
    RegularTimetableCreate,
    RegularTimetableRead,
    RegularTimetableUpdate,
)
from app.services.seed_service import seed_university_data
from app.services.timetable_service import (
    create_timetable_entry,
    delete_timetable_entry,
    get_timetable_entry_or_404,
    list_timetable_entries,
    update_timetable_entry,
)

router = APIRouter(prefix="/timetables", tags=["Regular Timetables"])


@router.post(
    "",
    response_model=RegularTimetableRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create Regular Timetable Entry",
)
def create_timetable_endpoint(
    payload: RegularTimetableCreate,
    db: Session = Depends(get_db),
) -> RegularTimetableRead:
    """Create a recurring regular timetable slot with clash validation."""
    return create_timetable_entry(db, payload)


@router.get(
    "",
    response_model=List[RegularTimetableRead],
    status_code=status.HTTP_200_OK,
    summary="List Regular Timetable Entries",
)
def list_timetables_endpoint(
    day_of_week: Optional[DayOfWeek] = Query(default=None),
    target_date: Optional[date] = Query(
        default=None,
        description="Optional calendar date; filters timetable by that date's weekday.",
    ),
    room_id: Optional[int] = Query(default=None, ge=1),
    teacher_id: Optional[int] = Query(default=None, ge=1),
    batch_id: Optional[int] = Query(default=None, ge=1),
    course_id: Optional[int] = Query(default=None, ge=1),
    db: Session = Depends(get_db),
) -> List[RegularTimetableRead]:
    """Retrieve regular timetable slots filtered by weekday, date, room, teacher, batch, or course."""
    return list_timetable_entries(
        db,
        day_of_week=day_of_week,
        target_date=target_date,
        room_id=room_id,
        teacher_id=teacher_id,
        batch_id=batch_id,
        course_id=course_id,
    )


@router.get(
    "/{timetable_id}",
    response_model=RegularTimetableRead,
    status_code=status.HTTP_200_OK,
    summary="Get Regular Timetable Entry",
)
def get_timetable_endpoint(
    timetable_id: int,
    db: Session = Depends(get_db),
) -> RegularTimetableRead:
    """Retrieve details for a single regular timetable entry."""
    return get_timetable_entry_or_404(db, timetable_id)


@router.patch(
    "/{timetable_id}",
    response_model=RegularTimetableRead,
    status_code=status.HTTP_200_OK,
    summary="Update Regular Timetable Entry",
)
def update_timetable_endpoint(
    timetable_id: int,
    payload: RegularTimetableUpdate,
    db: Session = Depends(get_db),
) -> RegularTimetableRead:
    """Update an existing regular timetable slot with clash validation."""
    return update_timetable_entry(db, timetable_id, payload)


@router.delete(
    "/{timetable_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Regular Timetable Entry",
)
def delete_timetable_endpoint(
    timetable_id: int,
    db: Session = Depends(get_db),
) -> Response:
    """Delete a regular timetable entry by ID."""
    delete_timetable_entry(db, timetable_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/seed",
    response_model=Dict[str, int],
    status_code=status.HTTP_200_OK,
    summary="Seed Sample University Timetable Data",
)
def seed_timetable_data_endpoint(db: Session = Depends(get_db)) -> Dict[str, int]:
    """Idempotently populate sample teachers, courses, batches, and timetable slots."""
    return seed_university_data(db)
