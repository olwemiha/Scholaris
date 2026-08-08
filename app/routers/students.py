from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import require_admin, require_staff_or_admin

router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


@router.post("/", response_model=schemas.StudentOut)
def create_student(
    student: schemas.StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff_or_admin),
):
    try:
        return crud.create_student(db, student)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=list[schemas.StudentOut])
def list_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_students(db, skip, limit)


@router.get("/{student_id}", response_model=schemas.StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = crud.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.put("/{student_id}", response_model=schemas.StudentOut)
def update_student(
    student_id: int,
    student_update: schemas.StudentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff_or_admin),
):
    student = crud.update_student(db, student_id, student_update)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
):
    student = crud.delete_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": f"Student {student_id} deleted"}


@router.get("/{student_id}/marks", response_model=list[schemas.MarkOut])
def get_student_marks(student_id: int, db: Session = Depends(get_db)):
    return crud.get_marks_for_student(db, student_id)


@router.get("/{student_id}/attendance", response_model=list[schemas.AttendanceOut])
def get_student_attendance(student_id: int, db: Session = Depends(get_db)):
    return crud.get_attendance_for_student(db, student_id)


@router.post("/{student_id}/create-login", response_model=schemas.StudentOut)
def create_student_login(
    student_id: int,
    login: schemas.StudentLoginCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff_or_admin),
):
    student = crud.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    try:
        return crud.create_login_for_student(db, student, login.username, login.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))