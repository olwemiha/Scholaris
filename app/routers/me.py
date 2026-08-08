
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import require_student

router = APIRouter(
    prefix="/me",
    tags=["Student Portal"]
)


def _my_student_record(db: Session, current_user: models.User) -> models.Student:
    student = crud.get_student_by_user_id(db, current_user.user_id)
    if not student:
        raise HTTPException(status_code=404, detail="No student record is linked to this account")
    return student


@router.get("/profile", response_model=schemas.StudentOut)
def my_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_student),
):
    return _my_student_record(db, current_user)


@router.get("/marks", response_model=list[schemas.MarkOut])
def my_marks(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_student),
):
    student = _my_student_record(db, current_user)
    return crud.get_marks_for_student(db, student.student_id)


@router.get("/attendance", response_model=list[schemas.AttendanceOut])
def my_attendance(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_student),
):
    student = _my_student_record(db, current_user)
    return crud.get_attendance_for_student(db, student.student_id)