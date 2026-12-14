from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import get_current_user, require_admin

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.post("/", response_model=schemas.AttendanceOut)
def create_attendance(
    record: schemas.AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    created = crud.create_attendance(db, record)
    crud.add_audit(db, current_user, "create", "attendance", created.attendance_id)
    return created


@router.post("/bulk")
def bulk_attendance(
    payload: schemas.BulkAttendance,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    created = crud.create_bulk_attendance(db, payload.records)
    crud.add_audit(db, current_user, "create-bulk", "attendance", None)
    return {"created": len(created)}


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
    current_user: models.User = Depends(get_current_user),
):
    record = crud.update_attendance(db, attendance_id, record_update)
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    crud.add_audit(db, current_user, "update", "attendance", attendance_id)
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
    crud.add_audit(db, current_user, "delete", "attendance", attendance_id)
    return {"message": f"Attendance record {attendance_id} deleted"}
