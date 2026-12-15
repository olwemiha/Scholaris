from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app import models, schemas
from app.database import get_db
from app.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats")
def stats(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    total_students = db.query(func.count(models.Student.student_id)).scalar() or 0
    total_lecturers = db.query(func.count(models.Lecturer.lecturer_id)).scalar() or 0
    total_courses = db.query(func.count(models.Course.course_id)).scalar() or 0
    avg_score = db.query(func.avg(models.Mark.score)).scalar() or 0

    att = db.query(models.Attendance).all()
    present = sum(1 for a in att if a.status == "Present")
    attendance_pct = round((present / len(att)) * 100, 1) if att else 0

    data = {
        "students": total_students,
        "lecturers": total_lecturers,
        "courses": total_courses,
        "avg_score": round(avg_score, 1),
        "attendance_pct": attendance_pct,
        "role": user.role,
        "username": user.username,
    }

    if user.role == "admin":
        # Monthly average (use term if numeric month, else just group by term)
        monthly_rows = (
            db.query(models.Mark.term, func.avg(models.Mark.score))
            .group_by(models.Mark.term)
            .order_by(models.Mark.term)
            .all()
        )
        data["monthly"] = [
            {"label": str(term), "avg": round(avg or 0, 1)}
            for term, avg in monthly_rows
        ]

        top = (
            db.query(
                models.Student.first_name,
                models.Student.last_name,
                func.avg(models.Mark.score).label("avg_score"),
            )
            .join(models.Mark, models.Mark.student_id == models.Student.student_id)
            .group_by(models.Student.student_id)
            .order_by(func.avg(models.Mark.score).desc())
            .limit(5)
            .all()
        )
        data["top_performers"] = [
            {"name": f"{f} {l}", "score": round(s, 1)} for f, l, s in top
        ]

        events = (
            db.query(models.Event)
            .filter(models.Event.date >= date.today())
            .order_by(models.Event.date)
            .limit(5)
            .all()
        )
        data["events"] = [
            {"title": e.title, "date": str(e.date), "type": e.event_type}
            for e in events
        ]

        recent = (
            db.query(models.AuditLog)
            .order_by(models.AuditLog.timestamp.desc())
            .limit(8)
            .all()
        )
        data["recent_activity"] = [
            {
                "username": r.username,
                "action": r.action,
                "entity": r.entity,
                "entity_id": r.entity_id,
                "timestamp": r.timestamp.isoformat(),
            }
            for r in recent
        ]

    return data


@router.get("/audit-logs", response_model=list[schemas.AuditLogOut])
def audit_logs(
    limit: int = 50,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if user.role != "admin":
        return []
    from app import crud
    return crud.get_audit_logs(db, limit)