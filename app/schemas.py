from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, Literal
from datetime import date, datetime


# ---------- Student ----------
class StudentBase(BaseModel):
    student_number: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    course_id: Optional[int] = None


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    student_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    course_id: Optional[int] = None


class StudentOut(StudentBase):
    student_id: int

    class Config:
        from_attributes = True


# ---------- Lecturer ----------
class LecturerBase(BaseModel):
    staff_number: str
    first_name: str
    last_name: str
    email: EmailStr
    department: Optional[str] = None


class LecturerCreate(LecturerBase):
    pass


class LecturerUpdate(BaseModel):
    staff_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None


class LecturerOut(LecturerBase):
    lecturer_id: int

    class Config:
        from_attributes = True


# ---------- Course ----------
class CourseBase(BaseModel):
    course_code: str
    course_name: str
    credits: int = 0
    lecturer_id: Optional[int] = None


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    course_code: Optional[str] = None
    course_name: Optional[str] = None
    credits: Optional[int] = None
    lecturer_id: Optional[int] = None


class CourseOut(CourseBase):
    course_id: int

    class Config:
        from_attributes = True


# ---------- Marks ----------
class MarkBase(BaseModel):
    student_id: int
    course_id: int
    term: str
    score: float = Field(ge=0, le=100)


class MarkCreate(MarkBase):
    pass


class MarkUpdate(BaseModel):
    term: Optional[str] = None
    score: Optional[float] = Field(default=None, ge=0, le=100)


class MarkOut(MarkBase):
    mark_id: int

    class Config:
        from_attributes = True


# ---------- Attendance ----------
AttendanceStatus = Literal["Present", "Absent", "Late"]


class AttendanceBase(BaseModel):
    student_id: int
    course_id: int
    date: date
    status: AttendanceStatus


class AttendanceCreate(AttendanceBase):
    pass


class AttendanceUpdate(BaseModel):
    date: Optional[date] = None
    status: Optional[AttendanceStatus] = None


class AttendanceOut(AttendanceBase):
    attendance_id: int

    class Config:
        from_attributes = True


class BulkAttendance(BaseModel):
    records: list[AttendanceCreate]


# ---------- Event ----------
class EventBase(BaseModel):
    title: str
    event_type: Literal["Academic", "Sports", "Holiday", "General"] = "General"
    date: date
    description: Optional[str] = None


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = None
    event_type: Optional[Literal["Academic", "Sports", "Holiday", "General"]] = None
    date: Optional[date] = None
    description: Optional[str] = None


class EventOut(EventBase):
    event_id: int

    class Config:
        from_attributes = True


# ---------- Auth ----------
UserRole = Literal["admin", "staff"]


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)
    role: UserRole = "staff"


class UserOut(BaseModel):
    user_id: int
    username: str
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Reports ----------
class GradeRow(BaseModel):
    course: str
    term: str
    score: float
    grade: str


class StudentReport(BaseModel):
    student_id: int
    student_name: str
    average: float
    overall_grade: str
    marks: list[GradeRow]


class AttendanceSummary(BaseModel):
    total: int
    present: int
    late: int
    absent: int
    rate: float


class AuditLogOut(BaseModel):
    log_id: int
    username: Optional[str]
    action: str
    entity: str
    entity_id: Optional[int]
    timestamp: datetime

    class Config:
        from_attributes = True
