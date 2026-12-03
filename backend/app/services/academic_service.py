"""Service layer for managing Teachers, Courses, and Student Batches."""

from typing import List, Optional

from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.models.academic import Course, StudentBatch, Teacher
from app.schemas.academic import CourseCreate, StudentBatchCreate, TeacherCreate


def create_teacher(db: Session, payload: TeacherCreate) -> Teacher:
    """Create a new teacher record if employee_code and email are unique."""
    existing = db.scalar(
        select(Teacher).where(
            (Teacher.employee_code == payload.employee_code)
            | (Teacher.email == payload.email)
        )
    )
    if existing:
        raise AppException(
            message="A teacher with this employee_code or email already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="TEACHER_ALREADY_EXISTS",
        )

    teacher = Teacher(**payload.model_dump())
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher


def list_teachers(db: Session) -> List[Teacher]:
    """Return all teachers ordered by full name."""
    return list(db.scalars(select(Teacher).order_by(Teacher.full_name)).all())


def get_teacher_or_404(db: Session, teacher_id: int) -> Teacher:
    """Fetch a teacher by ID or raise 404."""
    teacher = db.get(Teacher, teacher_id)
    if not teacher:
        raise AppException(
            message=f"Teacher with id {teacher_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="TEACHER_NOT_FOUND",
        )
    return teacher


def create_course(db: Session, payload: CourseCreate) -> Course:
    """Create a new course record if the course code is unique."""
    existing = db.scalar(select(Course).where(Course.code == payload.code))
    if existing:
        raise AppException(
            message=f"Course with code '{payload.code}' already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="COURSE_ALREADY_EXISTS",
        )

    course = Course(**payload.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


def list_courses(db: Session) -> List[Course]:
    """Return all courses ordered by course code."""
    return list(db.scalars(select(Course).order_by(Course.code)).all())


def get_course_or_404(db: Session, course_id: int) -> Course:
    """Fetch a course by ID or raise 404."""
    course = db.get(Course, course_id)
    if not course:
        raise AppException(
            message=f"Course with id {course_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )
    return course


def create_student_batch(db: Session, payload: StudentBatchCreate) -> StudentBatch:
    """Create a new student batch if batch_code and (program, semester, section) are unique."""
    existing = db.scalar(
        select(StudentBatch).where(
            (StudentBatch.batch_code == payload.batch_code)
            | (
                (StudentBatch.program_name == payload.program_name)
                & (StudentBatch.semester == payload.semester)
                & (StudentBatch.section == payload.section)
            )
        )
    )
    if existing:
        raise AppException(
            message="A student batch with this batch_code or program/semester/section already exists.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="BATCH_ALREADY_EXISTS",
        )

    batch = StudentBatch(**payload.model_dump())
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return batch


def list_student_batches(
    db: Session,
    *,
    program_name: Optional[str] = None,
    semester: Optional[int] = None,
) -> List[StudentBatch]:
    """Return student batches optionally filtered by program and semester."""
    stmt = select(StudentBatch)
    if program_name is not None:
        stmt = stmt.where(StudentBatch.program_name == program_name)
    if semester is not None:
        stmt = stmt.where(StudentBatch.semester == semester)
    stmt = stmt.order_by(StudentBatch.program_name, StudentBatch.semester, StudentBatch.section)
    return list(db.scalars(stmt).all())


def get_batch_or_404(db: Session, batch_id: int) -> StudentBatch:
    """Fetch a student batch by ID or raise 404."""
    batch = db.get(StudentBatch, batch_id)
    if not batch:
        raise AppException(
            message=f"Student batch with id {batch_id} was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="BATCH_NOT_FOUND",
        )
    return batch
