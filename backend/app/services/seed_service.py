"""Idempotent sample data seeding for BS AI & BS CS (5th & 7th semester) timetables."""

from datetime import time
from typing import Dict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.academic import Course, StudentBatch, Teacher
from app.models.timetable import DayOfWeek, RegularTimetable


def seed_university_data(db: Session) -> Dict[str, int]:
    """Populate initial batches, teachers, courses, and sample regular timetable entries.

    Assumes 3 university floors with 4 classrooms per floor (room_id 1..12) managed
    by Aiman's room module. Safe to run multiple times without creating duplicates.
    """
    teachers_spec = [
        ("FAC-101", "Dr. Ayesha Khan", "ayesha.khan@university.edu", "Artificial Intelligence"),
        ("FAC-102", "Prof. Bilal Ahmed", "bilal.ahmed@university.edu", "Computer Science"),
        ("FAC-103", "Dr. Sana Tariq", "sana.tariq@university.edu", "Artificial Intelligence"),
        ("FAC-104", "Mr. Usman Raza", "usman.raza@university.edu", "Computer Science"),
    ]
    teacher_by_code: Dict[str, Teacher] = {}
    teachers_created = 0
    for code, name, email, dept in teachers_spec:
        teacher = db.scalar(select(Teacher).where(Teacher.employee_code == code))
        if not teacher:
            teacher = Teacher(
                employee_code=code, full_name=name, email=email, department=dept
            )
            db.add(teacher)
            db.flush()
            teachers_created += 1
        teacher_by_code[code] = teacher

    courses_spec = [
        ("AI-301", "Machine Learning", 3),
        ("AI-401", "Deep Learning", 3),
        ("CS-302", "Operating Systems", 3),
        ("CS-402", "Compiler Construction", 3),
    ]
    course_by_code: Dict[str, Course] = {}
    courses_created = 0
    for code, title, credits in courses_spec:
        course = db.scalar(select(Course).where(Course.code == code))
        if not course:
            course = Course(code=code, title=title, credit_hours=credits)
            db.add(course)
            db.flush()
            courses_created += 1
        course_by_code[code] = course

    batches_spec = [
        ("BS Artificial Intelligence", 5, "A", "BSAI-5A", 45),
        ("BS Artificial Intelligence", 7, "A", "BSAI-7A", 40),
        ("BS Computer Science", 5, "A", "BSCS-5A", 48),
        ("BS Computer Science", 7, "A", "BSCS-7A", 42),
    ]
    batch_by_code: Dict[str, StudentBatch] = {}
    batches_created = 0
    for program, semester, section, batch_code, count in batches_spec:
        batch = db.scalar(select(StudentBatch).where(StudentBatch.batch_code == batch_code))
        if not batch:
            batch = StudentBatch(
                program_name=program,
                semester=semester,
                section=section,
                batch_code=batch_code,
                student_count=count,
            )
            db.add(batch)
            db.flush()
            batches_created += 1
        batch_by_code[batch_code] = batch

    # Sample regular timetable across floors 1..3 (room_id 1..12)
    timetable_spec = [
        (DayOfWeek.MONDAY.value, time(9, 0), time(10, 30), "FAC-101", "AI-301", "BSAI-5A", 1),
        (DayOfWeek.MONDAY.value, time(10, 30), time(12, 0), "FAC-103", "AI-401", "BSAI-7A", 5),
        (DayOfWeek.TUESDAY.value, time(9, 0), time(10, 30), "FAC-102", "CS-302", "BSCS-5A", 2),
        (DayOfWeek.WEDNESDAY.value, time(11, 0), time(12, 30), "FAC-104", "CS-402", "BSCS-7A", 9),
    ]
    timetables_created = 0
    for day, start, end, t_code, c_code, b_code, room_id in timetable_spec:
        t_id = teacher_by_code[t_code].id
        c_id = course_by_code[c_code].id
        b_id = batch_by_code[b_code].id
        exists = db.scalar(
            select(RegularTimetable).where(
                RegularTimetable.day_of_week == day,
                RegularTimetable.start_time == start,
                RegularTimetable.end_time == end,
                RegularTimetable.room_id == room_id,
            )
        )
        if not exists:
            db.add(
                RegularTimetable(
                    day_of_week=day,
                    start_time=start,
                    end_time=end,
                    teacher_id=t_id,
                    course_id=c_id,
                    batch_id=b_id,
                    room_id=room_id,
                )
            )
            timetables_created += 1

    db.commit()
    return {
        "teachers_created": teachers_created,
        "courses_created": courses_created,
        "batches_created": batches_created,
        "timetables_created": timetables_created,
    }
