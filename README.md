# Smart Campus Management System

A full-stack campus records system built as a second-year IT portfolio project. It manages students, lecturers, courses, marks, and attendance, with role-based authentication and a student self-service portal.

## Features

- **JWT authentication** with three roles:
  - **Admin** — full access, including deleting records
  - **Staff** — can view and create/edit records, cannot delete
  - **Student** — read-only access to their own marks and attendance
- **Full CRUD** for Students, Lecturers, Courses, Marks, and Attendance
- **Student self-service portal** — staff can grant a student a login when creating their record, and that student can then log in to view their own profile, marks, and attendance (nothing else)
- **Relational data model** — students belong to a course, courses have a lecturer, marks and attendance link a student to a course
- **Styled frontend** (single HTML file) that consumes the API directly — no build step required

## Tech stack

| Layer | Technology |
|---|---|
| Backend | FastAPI (Python) |
| Database | SQLite via SQLAlchemy ORM |
| Auth | JWT (python-jose) + bcrypt password hashing (passlib) |
| Frontend | Vanilla HTML / CSS / JavaScript (no framework, no build step) |

## Project structure

```
Smart campus management system/
├── app/
│   ├── main.py              # FastAPI app setup, CORS, router registration
│   ├── database.py          # SQLAlchemy engine/session setup
│   ├── models.py            # ORM models: Student, Lecturer, Course, Mark, Attendance, User
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── crud.py               # Database operations
│   ├── auth.py               # JWT creation/validation, role-based dependencies
│   ├── utils.py               # Password hashing helpers
│   └── routers/
│       ├── auth.py           # /auth/register, /auth/login
│       ├── students.py       # /students/ CRUD
│       ├── lecturers.py      # /lecturers/ CRUD
│       ├── courses.py        # /courses/ CRUD
│       ├── marks.py          # /marks/ CRUD
│       ├── attendance.py     # /attendance/ CRUD
│       └── me.py             # /me/* — student self-service (read-only)
├── database/
│   └── campus.db             # SQLite database (auto-created, not tracked in git)
├── venv/                     # Virtual environment (not tracked in git)
├── index.html                # Frontend — open directly in a browser
├── requirements.txt
└── README.md
```

## Setup

**use the link below to access the live deployed 
https://olwemiha.github.io/smart-campus-management-system/

**1. Clone the repo and enter the project folder:**
```powershell
git clone https://github.com/olwemiha/smart-campus-management-system.git
cd "smart-campus-management-system"
```

**2. Create and activate a virtual environment:**
```powershell
python -m venv venv
venv\Scripts\activate
```

**3. Install dependencies:**
```powershell
pip install -r requirements.txt
```

**4. Run the server:**
```powershell
uvicorn app.main:app --reload
```
The API will be running at `http://127.0.0.1:8000`. Interactive API docs are available at `http://127.0.0.1:8000/docs`.

**5. Open the frontend:**
Double-click `index.html` to open it directly in your browser (Chrome/Edge recommended). It talks to the API at `http://127.0.0.1:8000`, so the server must be running first.

## Using the app

1. **Register** a Staff or Admin account, then log in
2. Add a **Lecturer**, then a **Course** linked to that lecturer
3. Add a **Student**, linking them to the course. Optionally, give them a **portal username and password** in the same form — this creates a separate login for that student
4. Add **Marks** and **Attendance** records for the student
5. **Log out** and log back in as the student to see the read-only self-service view


## Notes
- The frontend keeps the login session in memory only — refreshing the page logs you out.  (browser storage APIs aren't used).
- `SECRET_KEY` in `app/auth.py` should be changed to a private random string before sharing or deploying this project publicly.
- The SQLite database file is created automatically on first run and is excluded from version control via `.gitignore`.

## Author

Olwemihla hlophe — https://linkedin.com/in/hlophe-olwemihla-bb3b88306
