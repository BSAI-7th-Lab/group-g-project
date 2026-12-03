"""API routes for managing Teachers, Courses, and Student Batches."""

from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.academic import (
    CourseCreate,
    CourseRead,
    StudentBatchCreate,
    StudentBatchRead,
    TeacherCreate,
    TeacherRead,
)
from app.services.academic_service import (
    create_course,
    create_student_batch,
    create_teacher,
    list_courses,
    list_student_batches,
    list_teachers,
)

router = APIRouter(tags=["Academic Data"])


@router.post(
    "/teachers",
    response_model=TeacherRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create Teacher",
)
def create_teacher_endpoint(
    payload: TeacherCreate,
    db: Session = Depends(get_db),
) -> TeacherRead:
    """Register a new teacher."""
    return create_teacher(db, payload)


@router.get(
    "/teachers",
    response_model=List[TeacherRead],
    status_code=status.HTTP_200_OK,
    summary="List Teachers",
)
def list_teachers_endpoint(db: Session = Depends(get_db)) -> List[TeacherRead]:
    """Retrieve all registered teachers."""
    return list_teachers(db)


@router.post(
    "/courses",
    response_model=CourseRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create Course",
)
def create_course_endpoint(
    payload: CourseCreate,
    db: Session = Depends(get_db),
) -> CourseRead:
    """Register a new course/subject."""
    return create_course(db, payload)


@router.get(
    "/courses",
    response_model=List[CourseRead],
    status_code=status.HTTP_200_OK,
    summary="List Courses",
)
def list_courses_endpoint(db: Session = Depends(get_db)) -> List[CourseRead]:
    """Retrieve all registered courses."""
    return list_courses(db)


@router.post(
    "/batches",
    response_model=StudentBatchRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create Student Batch",
)
def create_batch_endpoint(
    payload: StudentBatchCreate,
    db: Session = Depends(get_db),
) -> StudentBatchRead:
    """Register a student batch (e.g., BS AI 5th/7th, BS CS 5th/7th)."""
    return create_student_batch(db, payload)


@router.get(
    "/batches",
    response_model=List[StudentBatchRead],
    status_code=status.HTTP_200_OK,
    summary="List Student Batches",
)
def list_batches_endpoint(
    program_name: Optional[str] = Query(default=None),
    semester: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
) -> List[StudentBatchRead]:
    """Retrieve registered student batches with optional program/semester filtering."""
    return list_student_batches(db, program_name=program_name, semester=semester)
