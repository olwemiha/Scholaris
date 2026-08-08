from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import require_admin, require_staff_or_admin

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)


@router.post("/", response_model=schemas.AttendanceOut)
def create_attendance(
    record: schemas.AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff_or_admin),
):
    return crud.create_attendance(db, record)


@router.get("/", response_model=list[schemas.AttendanceOut])
def list_attendance(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_attendance_records(db, skip, limit)


@router.get("/{attendance_id}", response_model=schemas.AttendanceOut)
def get_attendance(attendance_id: int, db: Session = Depends(get_db)):
    record = crud.get_attendance_record(db, attendance_id)
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return record


@router.put("/{attendance_id}", response_model=schemas.AttendanceOut)
def update_attendance(
    attendance_id: int,
    record_update: schemas.AttendanceUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff_or_admin),
):
    record = crud.update_attendance(db, attendance_id, record_update)
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return record


@router.delete("/{attendance_id}")
def delete_attendance(
    attendance_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
):
    record = crud.delete_attendance(db, attendance_id)
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return {"message": f"Attendance record {attendance_id} deleted"}