from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app.models import Base
from app.routers import students, lecturers, courses, marks, attendance, auth, me

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Campus Management System",
    description="A second-year IT portfolio project built with FastAPI.",
    version="1.0.0"
)

# Allow the frontend (running in a browser, possibly on a different origin)
# to call this API. Wide open here since this is a local portfolio project.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(me.router)
app.include_router(students.router)
app.include_router(lecturers.router)
app.include_router(courses.router)
app.include_router(marks.router)
app.include_router(attendance.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Campus Management System API",
        "developer": "Your Name"
    }


@app.get("/health")
def health():
    return {
        "status": "Running"
    }