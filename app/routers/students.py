import csv
import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import get_current_user, require_admin

router = APIRouter(prefix="/students", tags=["Students"])


@router.post("/", response_model=schemas.StudentOut)
def create_student(
    student: schemas.StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    created = crud.create_student(db, student)
    crud.add_audit(db, current_user, "create", "student", created.student_id)
    return created


@router.get("/", response_model=list[schemas.StudentOut])
def list_students(
    q: str | None = None,
    course_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return crud.get_students(db, skip=skip, limit=limit, q=q, course_id=course_id)


@router.get("/export/csv")
def export_students_csv(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    students = crud.get_students(db, limit=10000)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "student_number", "first_name", "last_name", "email", "phone", "course_id"])
    for s in students:
        w.writerow([s.student_id, s.student_number, s.first_name, s.last_name,
                    s.email, s.phone, s.course_id])
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=students.csv"},
    )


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
    current_user: models.User = Depends(get_current_user),
):
    student = crud.update_student(db, student_id, student_update)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    crud.add_audit(db, current_user, "update", "student", student_id)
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
    crud.add_audit(db, current_user, "delete", "student", student_id)
    return {"message": f"Student {student_id} deleted"}


@router.get("/{student_id}/marks", response_model=list[schemas.MarkOut])
def get_student_marks(student_id: int, db: Session = Depends(get_db)):
    return crud.get_marks_for_student(db, student_id)


@router.get("/{student_id}/attendance", response_model=list[schemas.AttendanceOut])
def get_student_attendance(student_id: int, db: Session = Depends(get_db)):
    return crud.get_attendance_for_student(db, student_id)


@router.get("/{student_id}/report", response_model=schemas.StudentReport)
def student_report(student_id: int, db: Session = Depends(get_db)):
    report = crud.build_student_report(db, student_id)
    if not report:
        raise HTTPException(status_code=404, detail="Student not found")
    return report


@router.get("/{student_id}/attendance-summary", response_model=schemas.AttendanceSummary)
def student_attendance_summary(student_id: int, db: Session = Depends(get_db)):
    if not crud.get_student(db, student_id):
        raise HTTPException(status_code=404, detail="Student not found")
    return crud.attendance_summary_for_student(db, student_id)
