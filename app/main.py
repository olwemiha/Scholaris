import os
from fastapi import FastAPI
from fastapi.responses import FileResponse, RedirectResponse

from app.database import engine
from app.models import Base
from app.routers import (
    students, lecturers, courses, marks, attendance, auth, events, dashboard
)

Base.metadata.create_all(bind=engine)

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


@app.get("/")
def home():
    return {
        "platform": "Scholaris",
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "Running"}


@app.get("/login")
def login_page():
    return FileResponse(os.path.join(TEMPLATES_DIR, "login.html"))


@app.get("/dashboard")
def dashboard_page():
    return FileResponse(os.path.join(TEMPLATES_DIR, "dashboard.html"))
