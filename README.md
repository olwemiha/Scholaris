# Scholaris — School Management Platform

A school management platform built with FastAPI, SQLAlchemy and vanilla JS.
Supports **admin** and **staff** roles with role-scoped dashboards.

## Features

- JWT authentication with role-based access (admin / staff)
- Students, Lecturers, Courses, Marks, Attendance, Events management
- Search & filtering on list endpoints
- Student report card with computed grades
- Attendance summaries + bulk attendance marking
- CSV export for students
- Role-scoped dashboard with charts (Chart.js)
- Audit log of create / update / delete actions
- Login rate limiting
- Pytest test suite

## Setup

```bash
git clone <repo>
cd scholaris
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python seed_admin.py            # creates admin / admin12345
python seed_demo.py             # optional demo data
uvicorn app.main:app --reload