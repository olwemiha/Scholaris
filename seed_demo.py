"""Seed demo data. Run: python seed_demo.py"""
from datetime import date
from app.database import SessionLocal, engine
from app.models import Base
from app import crud, schemas

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if crud.get_students(db, limit=1):
    print("Demo data already exists, skipping.")
    raise SystemExit

# Lecturers
l1 = crud.create_lecturer(db, schemas.LecturerCreate(
    staff_number="L001", first_name="Grace", last_name="Mensah",
    email="grace.mensah@school.edu", department="Computer Science"))
l2 = crud.create_lecturer(db, schemas.LecturerCreate(
    staff_number="L002", first_name="Daniel", last_name="Osei",
    email="daniel.osei@school.edu", department="Mathematics"))

# Courses
c1 = crud.create_course(db, schemas.CourseCreate(
    course_code="CS101", course_name="Intro to Programming", credits=3, lecturer_id=l1.lecturer_id))
c2 = crud.create_course(db, schemas.CourseCreate(
    course_code="MA101", course_name="Calculus I", credits=3, lecturer_id=l2.lecturer_id))

# Students
s1 = crud.create_student(db, schemas.StudentCreate(
    student_number="S001", first_name="Ama", last_name="Kowalski",
    email="ama.k@school.edu", phone="0244000001", course_id=c1.course_id))
s2 = crud.create_student(db, schemas.StudentCreate(
    student_number="S002", first_name="Kwame", last_name="Boateng",
    email="kwame.b@school.edu", phone="0244000002", course_id=c1.course_id))
s3 = crud.create_student(db, schemas.StudentCreate(
    student_number="S003", first_name="Esi", last_name="Taylor",
    email="esi.t@school.edu", phone="0244000003", course_id=c2.course_id))

# Marks across terms
for term, score in [("2024-09", 72), ("2024-10", 80), ("2024-11", 85)]:
    crud.create_mark(db, schemas.MarkCreate(student_id=s1.student_id, course_id=c1.course_id, term=term, score=score))
for term, score in [("2024-09", 65), ("2024-10", 70), ("2024-11", 74)]:
    crud.create_mark(db, schemas.MarkCreate(student_id=s2.student_id, course_id=c1.course_id, term=term, score=score))
for term, score in [("2024-09", 58), ("2024-10", 62), ("2024-11", 60)]:
    crud.create_mark(db, schemas.MarkCreate(student_id=s3.student_id, course_id=c2.course_id, term=term, score=score))

# Attendance
for s in [s1, s2, s3]:
    for d, status in [(date(2024, 11, 4), "Present"), (date(2024, 11, 5), "Present"),
                      (date(2024, 11, 6), "Late"), (date(2024, 11, 7), "Absent")]:
        crud.create_attendance(db, schemas.AttendanceCreate(
            student_id=s.student_id, course_id=c1.course_id, date=d, status=status))

# Events
crud.create_event(db, schemas.EventCreate(
    title="School Annual Function", event_type="Academic",
    date=date(2025, 1, 15), description="Annual academic ceremony"))
crud.create_event(db, schemas.EventCreate(
    title="Sports Competition", event_type="Sports",
    date=date(2025, 1, 26), description="Inter-house sports day"))

db.close()
print("Demo data seeded.")