from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import get_current_user, require_admin

router = APIRouter(prefix="/lecturers", tags=["Lecturers"])


@router.post("/", response_model=schemas.LecturerOut)
def create_lecturer(
    lecturer: schemas.LecturerCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    created = crud.create_lecturer(db, lecturer)
    crud.add_audit(db, current_user, "create", "lecturer", created.lecturer_id)
    return created


@router.get("/", response_model=list[schemas.LecturerOut])
def list_lecturers(
    q: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return crud.get_lecturers(db, skip=skip, limit=limit, q=q)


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
    current_user: models.User = Depends(get_current_user),
):
    lecturer = crud.update_lecturer(db, lecturer_id, lecturer_update)
    if not lecturer:
        raise HTTPException(status_code=404, detail="Lecturer not found")
    crud.add_audit(db, current_user, "update", "lecturer", lecturer_id)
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
    crud.add_audit(db, current_user, "delete", "lecturer", lecturer_id)
    return {"message": f"Lecturer {lecturer_id} deleted"}
