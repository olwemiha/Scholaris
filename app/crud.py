from sqlalchemy.orm import Session
from app import models, schemas
from app.utils import hash_password, grade_for


# ---------- Audit ----------
def add_audit(db: Session, user: models.User | None, action: str, entity: str, entity_id: int | None):
    log = models.AuditLog(
        user_id=user.user_id if user else None,
        username=user.username if user else "system",
        action=action,
        entity=entity,
        entity_id=entity_id,
    )
    db.add(log)
    db.commit()


def get_audit_logs(db: Session, limit: int = 50):
    return (
        db.query(models.AuditLog)
        .order_by(models.AuditLog.timestamp.desc())
        .limit(limit)
        .all()
    )


# ---------- Student ----------
def create_student(db: Session, student: schemas.StudentCreate):
    new_student = models.Student(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


def get_students(db: Session, skip: int = 0, limit: int = 100, q: str | None = None, course_id: int | None = None):
    query = db.query(models.Student)
    if q:
        like = f"%{q}%"
        query = query.filter(
            models.Student.first_name.ilike(like)
            | models.Student.last_name.ilike(like)
            | models.Student.student_number.ilike(like)
            | models.Student.email.ilike(like)
        )
    if course_id:
        query = query.filter(models.Student.course_id == course_id)
    return query.offset(skip).limit(limit).all()


def count_students(db: Session, q: str | None = None, course_id: int | None = None) -> int:
    query = db.query(models.Student)
    if q:
        like = f"%{q}%"
        query = query.filter(
            models.Student.first_name.ilike(like)
            | models.Student.last_name.ilike(like)
            | models.Student.student_number.ilike(like)
            | models.Student.email.ilike(like)
        )
    if course_id:
        query = query.filter(models.Student.course_id == course_id)
    return query.count()


def get_student(db: Session, student_id: int):
    return db.query(models.Student).filter(models.Student.student_id == student_id).first()


def update_student(db: Session, student_id: int, student_update: schemas.StudentUpdate):
    student = get_student(db, student_id)
    if not student:
        return None
    for field, value in student_update.model_dump(exclude_unset=True).items():
        setattr(student, field, value)
    db.commit()
    db.refresh(student)
    return student


def delete_student(db: Session, student_id: int):
    student = get_student(db, student_id)
    if not student:
        return None
    db.delete(student)
    db.commit()
    return student


# ---------- Lecturer ----------
def create_lecturer(db: Session, lecturer: schemas.LecturerCreate):
    new_lecturer = models.Lecturer(**lecturer.model_dump())
    db.add(new_lecturer)
    db.commit()
    db.refresh(new_lecturer)
    return new_lecturer


def get_lecturers(db: Session, skip: int = 0, limit: int = 100, q: str | None = None):
    query = db.query(models.Lecturer)
    if q:
        like = f"%{q}%"
        query = query.filter(
            models.Lecturer.first_name.ilike(like)
            | models.Lecturer.last_name.ilike(like)
            | models.Lecturer.staff_number.ilike(like)
            | models.Lecturer.email.ilike(like)
        )
    return query.offset(skip).limit(limit).all()


def get_lecturer(db: Session, lecturer_id: int):
    return db.query(models.Lecturer).filter(models.Lecturer.lecturer_id == lecturer_id).first()


def update_lecturer(db: Session, lecturer_id: int, lecturer_update: schemas.LecturerUpdate):
    lecturer = get_lecturer(db, lecturer_id)
    if not lecturer:
        return None
    for field, value in lecturer_update.model_dump(exclude_unset=True).items():
        setattr(lecturer, field, value)
    db.commit()
    db.refresh(lecturer)
    return lecturer


def delete_lecturer(db: Session, lecturer_id: int):
    lecturer = get_lecturer(db, lecturer_id)
    if not lecturer:
        return None
    db.delete(lecturer)
    db.commit()
    return lecturer


# ---------- Course ----------
def create_course(db: Session, course: schemas.CourseCreate):
    new_course = models.Course(**course.model_dump())
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course


def get_courses(db: Session, skip: int = 0, limit: int = 100, q: str | None = None):
    query = db.query(models.Course)
    if q:
        like = f"%{q}%"
        query = query.filter(
            models.Course.course_code.ilike(like) | models.Course.course_name.ilike(like)
        )
    return query.offset(skip).limit(limit).all()


def get_course(db: Session, course_id: int):
    return db.query(models.Course).filter(models.Course.course_id == course_id).first()


def update_course(db: Session, course_id: int, course_update: schemas.CourseUpdate):
    course = get_course(db, course_id)
    if not course:
        return None
    for field, value in course_update.model_dump(exclude_unset=True).items():
        setattr(course, field, value)
    db.commit()
    db.refresh(course)
    return course


def delete_course(db: Session, course_id: int):
    course = get_course(db, course_id)
    if not course:
        return None
    db.delete(course)
    db.commit()
    return course


# ---------- Marks ----------
def create_mark(db: Session, mark: schemas.MarkCreate):
    new_mark = models.Mark(**mark.model_dump())
    db.add(new_mark)
    db.commit()
    db.refresh(new_mark)
    return new_mark


def get_marks(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Mark).offset(skip).limit(limit).all()


def get_mark(db: Session, mark_id: int):
    return db.query(models.Mark).filter(models.Mark.mark_id == mark_id).first()


def get_marks_for_student(db: Session, student_id: int):
    return db.query(models.Mark).filter(models.Mark.student_id == student_id).all()


def update_mark(db: Session, mark_id: int, mark_update: schemas.MarkUpdate):
    mark = get_mark(db, mark_id)
    if not mark:
        return None
    for field, value in mark_update.model_dump(exclude_unset=True).items():
        setattr(mark, field, value)
    db.commit()
    db.refresh(mark)
    return mark


def delete_mark(db: Session, mark_id: int):
    mark = get_mark(db, mark_id)
    if not mark:
        return None
    db.delete(mark)
    db.commit()
    return mark


def build_student_report(db: Session, student_id: int):
    student = get_student(db, student_id)
    if not student:
        return None
    marks = get_marks_for_student(db, student_id)
    rows = []
    for m in marks:
        rows.append(schemas.GradeRow(
            course=m.course.course_name if m.course else f"Course {m.course_id}",
            term=m.term,
            score=m.score,
            grade=grade_for(m.score),
        ))
    avg = sum(m.score for m in marks) / len(marks) if marks else 0
    return schemas.StudentReport(
        student_id=student.student_id,
        student_name=f"{student.first_name} {student.last_name}",
        average=round(avg, 1),
        overall_grade=grade_for(avg),
        marks=rows,
    )


# ---------- Attendance ----------
def create_attendance(db: Session, record: schemas.AttendanceCreate):
    new_record = models.Attendance(**record.model_dump())
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return new_record


def create_bulk_attendance(db: Session, records: list[schemas.AttendanceCreate]):
    created = []
    for r in records:
        rec = models.Attendance(**r.model_dump())
        db.add(rec)
        created.append(rec)
    db.commit()
    for rec in created:
        db.refresh(rec)
    return created


def get_attendance_records(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Attendance).offset(skip).limit(limit).all()


def get_attendance_record(db: Session, attendance_id: int):
    return db.query(models.Attendance).filter(models.Attendance.attendance_id == attendance_id).first()


def get_attendance_for_student(db: Session, student_id: int):
    return db.query(models.Attendance).filter(models.Attendance.student_id == student_id).all()


def update_attendance(db: Session, attendance_id: int, record_update: schemas.AttendanceUpdate):
    record = get_attendance_record(db, attendance_id)
    if not record:
        return None
    for field, value in record_update.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


def delete_attendance(db: Session, attendance_id: int):
    record = get_attendance_record(db, attendance_id)
    if not record:
        return None
    db.delete(record)
    db.commit()
    return record


def attendance_summary_for_student(db: Session, student_id: int):
    recs = get_attendance_for_student(db, student_id)
    total = len(recs)
    present = sum(1 for r in recs if r.status == "Present")
    late = sum(1 for r in recs if r.status == "Late")
    absent = total - present - late
    rate = round((present / total) * 100, 1) if total else 0
    return schemas.AttendanceSummary(
        total=total, present=present, late=late, absent=absent, rate=rate
    )


# ---------- Events ----------
def create_event(db: Session, event: schemas.EventCreate):
    new_event = models.Event(**event.model_dump())
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event


def get_events(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Event).order_by(models.Event.date.asc()).offset(skip).limit(limit).all()


def get_event(db: Session, event_id: int):
    return db.query(models.Event).filter(models.Event.event_id == event_id).first()


def update_event(db: Session, event_id: int, event_update: schemas.EventUpdate):
    event = get_event(db, event_id)
    if not event:
        return None
    for field, value in event_update.model_dump(exclude_unset=True).items():
        setattr(event, field, value)
    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int):
    event = get_event(db, event_id)
    if not event:
        return None
    db.delete(event)
    db.commit()
    return event


# ---------- Users ----------
def create_user(db: Session, user: schemas.UserCreate):
    new_user = models.User(
        username=user.username,
        hashed_password=hash_password(user.password),
        role=user.role or "staff",
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()
