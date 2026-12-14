from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import get_current_user, require_admin

router = APIRouter(prefix="/marks", tags=["Marks"])


@router.post("/", response_model=schemas.MarkOut)
def create_mark(
    mark: schemas.MarkCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    created = crud.create_mark(db, mark)
    crud.add_audit(db, current_user, "create", "mark", created.mark_id)
    return created


@router.get("/", response_model=list[schemas.MarkOut])
def list_marks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_marks(db, skip, limit)


@router.get("/{mark_id}", response_model=schemas.MarkOut)
def get_mark(mark_id: int, db: Session = Depends(get_db)):
    mark = crud.get_mark(db, mark_id)
    if not mark:
        raise HTTPException(status_code=404, detail="Mark not found")
    return mark


@router.put("/{mark_id}", response_model=schemas.MarkOut)
def update_mark(
    mark_id: int,
    mark_update: schemas.MarkUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    mark = crud.update_mark(db, mark_id, mark_update)
    if not mark:
        raise HTTPException(status_code=404, detail="Mark not found")
    crud.add_audit(db, current_user, "update", "mark", mark_id)
    return mark


@router.delete("/{mark_id}")
def delete_mark(
    mark_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
):
    mark = crud.delete_mark(db, mark_id)
    if not mark:
        raise HTTPException(status_code=404, detail="Mark not found")
    crud.add_audit(db, current_user, "delete", "mark", mark_id)
    return {"message": f"Mark {mark_id} deleted"}
