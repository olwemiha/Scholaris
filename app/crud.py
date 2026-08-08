from sqlalchemy.orm import Session
from app import models, schemas
from app.utils import hash_password


# ---------- Student ----------
def create_student(db: Session, student: schemas.StudentCreate):
    data = student.dict()
    username = data.pop("username", None)
    password = data.pop("password", None)

    if username:
        if get_user_by_username(db, username):
            raise ValueError(f"Username '{username}' is already taken")

    new_student = models.Student(**data)
    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    if username and password:
        user = models.User(
            username=username,
            hashed_password=hash_password(password),
            role="student",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        new_student.user_id = user.user_id
        db.commit()
        db.refresh(new_student)

    return new_student


def create_login_for_student(db: Session, student: models.Student, username: str, password: str):
    if student.user_id:
        raise ValueError("This student already has a login")
    if get_user_by_username(db, username):
        raise ValueError(f"Username '{username}' is already taken")
    user = models.User(
        username=username,
        hashed_password=hash_password(password),
        role="student",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    student.user_id = user.user_id
    db.commit()
    db.refresh(student)
    return student


def get_student_by_user_id(db: Session, user_id: int):
    return db.query(models.Student).filter(models.Student.user_id == user_id).first()


def get_students(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Student).offset(skip).limit(limit).all()


def get_student(db: Session, student_id: int):
    return db.query(models.Student).filter(models.Student.student_id == student_id).first()


def update_student(db: Session, student_id: int, student_update: schemas.StudentUpdate):
    student = get_student(db, student_id)
    if not student:
        return None
    for field, value in student_update.dict(exclude_unset=True).items():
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
    new_lecturer = models.Lecturer(**lecturer.dict())
    db.add(new_lecturer)
    db.commit()
    db.refresh(new_lecturer)
    return new_lecturer


def get_lecturers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Lecturer).offset(skip).limit(limit).all()


def get_lecturer(db: Session, lecturer_id: int):
    return db.query(models.Lecturer).filter(models.Lecturer.lecturer_id == lecturer_id).first()


def update_lecturer(db: Session, lecturer_id: int, lecturer_update: schemas.LecturerUpdate):
    lecturer = get_lecturer(db, lecturer_id)
    if not lecturer:
        return None
    for field, value in lecturer_update.dict(exclude_unset=True).items():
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
    new_course = models.Course(**course.dict())
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course


def get_courses(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Course).offset(skip).limit(limit).all()


def get_course(db: Session, course_id: int):
    return db.query(models.Course).filter(models.Course.course_id == course_id).first()


def update_course(db: Session, course_id: int, course_update: schemas.CourseUpdate):
    course = get_course(db, course_id)
    if not course:
        return None
    for field, value in course_update.dict(exclude_unset=True).items():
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
    new_mark = models.Mark(**mark.dict())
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
    for field, value in mark_update.dict(exclude_unset=True).items():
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


# ---------- Attendance ----------
def create_attendance(db: Session, record: schemas.AttendanceCreate):
    new_record = models.Attendance(**record.dict())
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return new_record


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
    for field, value in record_update.dict(exclude_unset=True).items():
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


# ---------- Users (Auth) ----------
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