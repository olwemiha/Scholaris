from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import require_admin, require_staff_or_admin

router = APIRouter(
    prefix="/lecturers",
    tags=["Lecturers"]
)


@router.post("/", response_model=schemas.LecturerOut)
def create_lecturer(
    lecturer: schemas.LecturerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff_or_admin),
):
    return crud.create_lecturer(db, lecturer)


@router.get("/", response_model=list[schemas.LecturerOut])
def list_lecturers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_lecturers(db, skip, limit)


@router.get("/{lecturer_id}", response_model=schemas.LecturerOut)
def get_lecturer(lecturer_id: int, db: Session = Depends(get_db)):
    lecturer = crud.get_lecturer(db, lecturer_id)
    if not lecturer:
        raise HTTPException(status_code=404, detail="Lecturer not found")
    return lecturer


@router.put("/{lecturer_id}", response_model=schemas.LecturerOut)
def update_lecturer(
    lecturer_id: int,
    lecturer_update: schemas.LecturerUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_staff_or_admin),
):
    lecturer = crud.update_lecturer(db, lecturer_id, lecturer_update)
    if not lecturer:
        raise HTTPException(status_code=404, detail="Lecturer not found")
    return lecturer


@router.delete("/{lecturer_id}")
def delete_lecturer(
    lecturer_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
):
    lecturer = crud.delete_lecturer(db, lecturer_id)
    if not lecturer:
        raise HTTPException(status_code=404, detail="Lecturer not found")
    return {"message": f"Lecturer {lecturer_id} deleted"}