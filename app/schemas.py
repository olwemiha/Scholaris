from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date


# ---------- Student ----------
class StudentBase(BaseModel):
    student_number: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    course_id: Optional[int] = None


class StudentCreate(StudentBase):
    # Optional: if provided, a linked student-portal login is created automatically.
    username: Optional[str] = None
    password: Optional[str] = None


class StudentUpdate(BaseModel):
    student_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    course_id: Optional[int] = None


class StudentOut(StudentBase):
    student_id: int
    user_id: Optional[int] = None

    class Config:
        from_attributes = True


class StudentLoginCreate(BaseModel):
    username: str
    password: str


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
    score: float


class MarkCreate(MarkBase):
    pass


class MarkUpdate(BaseModel):
    term: Optional[str] = None
    score: Optional[float] = None


class MarkOut(MarkBase):
    mark_id: int

    class Config:
        from_attributes = True


# ---------- Attendance ----------
class AttendanceBase(BaseModel):
    student_id: int
    course_id: int
    date: date
    status: str


class AttendanceCreate(AttendanceBase):
    pass


class AttendanceUpdate(BaseModel):
    date: Optional[date] = None
    status: Optional[str] = None


class AttendanceOut(AttendanceBase):
    attendance_id: int

    class Config:
        from_attributes = True


# ---------- Auth ----------
class UserCreate(BaseModel):
    username: str
    password: str
    role: Optional[str] = "staff"  # "admin" or "staff"


class UserOut(BaseModel):
    user_id: int
    username: str
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"