"""Pydantic schemas for Teachers, Courses, and Student Batches."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SupportedProgram = Literal[
    "BS Artificial Intelligence",
    "BS Computer Science",
]


class TeacherCreate(BaseModel):
    """Payload to register a teacher."""

    employee_code: str = Field(..., min_length=2, max_length=30, examples=["FAC-101"])
    full_name: str = Field(..., min_length=2, max_length=120, examples=["Dr. Ayesha Khan"])
    email: str = Field(..., min_length=5, max_length=150, examples=["ayesha.khan@university.edu"])
    department: str = Field(
        default="Computer Science", min_length=2, max_length=100
    )


class TeacherRead(BaseModel):
    """Serialized teacher response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_code: str
    full_name: str
    email: str
    department: str
    created_at: datetime


class CourseCreate(BaseModel):
    """Payload to register a course/subject."""

    code: str = Field(..., min_length=2, max_length=20, examples=["AI-301"])
    title: str = Field(..., min_length=2, max_length=150, examples=["Machine Learning"])
    credit_hours: int = Field(default=3, ge=1, le=6)


class CourseRead(BaseModel):
    """Serialized course response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    title: str
    credit_hours: int
    created_at: datetime


class StudentBatchCreate(BaseModel):
    """Payload to register a student batch (e.g., BS AI 5th/7th, BS CS 5th/7th)."""

    program_name: SupportedProgram = Field(
        ..., examples=["BS Artificial Intelligence"]
    )
    semester: Literal[5, 7] = Field(..., examples=[5])
    section: str = Field(default="A", min_length=1, max_length=10)
    batch_code: str = Field(..., min_length=2, max_length=40, examples=["BSAI-5A"])
    student_count: int = Field(default=40, ge=1, le=200)


class StudentBatchRead(BaseModel):
    """Serialized student batch response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    program_name: str
    semester: int
    section: str
    batch_code: str
    student_count: int
    created_at: datetime
