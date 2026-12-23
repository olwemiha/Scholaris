import os
from fastapi import FastAPI
from fastapi.responses import FileResponse, RedirectResponse

from app import crud, schemas
from app.database import SessionLocal, engine
from app.models import Base
from app.routers import (
    students, lecturers, courses, marks, attendance, auth, events, dashboard
)

app = FastAPI(
    title="Scholaris — School Management Platform",
    description="A school management platform for administrators and staff.",
    version="2.0.0",
)

app.include_router(auth.router)
app.include_router(students.router)
app.include_router(lecturers.router)
app.include_router(courses.router)
app.include_router(marks.router)
app.include_router(attendance.router)
app.include_router(events.router)
app.include_router(dashboard.router)

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")


def bootstrap_admin_user() -> bool:
    username = os.getenv("ADMIN_USERNAME")
    password = os.getenv("ADMIN_PASSWORD")
    is_render = bool(os.getenv("RENDER_SERVICE_ID"))

    if not username and not password:
        if is_render:
            raise RuntimeError(
                "Set ADMIN_USERNAME and ADMIN_PASSWORD in the Render environment."
            )
        return False
    if not username or not password:
        raise RuntimeError("Set both ADMIN_USERNAME and ADMIN_PASSWORD.")

    with SessionLocal() as db:
        if crud.get_user_by_username(db, username):
            return False
        crud.create_user(
            db,
            schemas.UserCreate(username=username, password=password, role="admin"),
        )
    return True


@app.on_event("startup")
def initialize_database_and_admin_user():
    Base.metadata.create_all(bind=engine)
    bootstrap_admin_user()


from fastapi.responses import RedirectResponse

@app.get("/")
def home():
    return RedirectResponse(url="/login")


@app.get("/health")
def health():
    return {"status": "Running"}


@app.get("/login")
def login_page():
    return FileResponse(os.path.join(TEMPLATES_DIR, "login.html"))


@app.get("/dashboard")
def dashboard_page():
    return FileResponse(os.path.join(TEMPLATES_DIR, "dashboard.html"))
