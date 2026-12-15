# Scholaris

Scholaris is a school management application built with FastAPI, SQLAlchemy, and a vanilla JavaScript frontend. It provides an authenticated dashboard for managing academic records.

## Features

- JWT sign-in with administrator and staff roles
- Dashboard overview with student, lecturer, course, grade, attendance, and activity summaries
- Create and update students, lecturers, courses, marks, attendance records, and events
- Search and filter records, student reports, and CSV export
- Bulk attendance entry
- Administrator-only account management and record deletion
- Audit activity and API documentation

## Requirements

- Python 3.10 or newer
- `pip`
- Git

## Get the source

```bash
git clone https://github.com/olwemiha/Scholaris.git
cd Scholaris
```

## Install on Windows

Open PowerShell in the project directory and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python seed_admin.py
```

If PowerShell prevents environment activation, either allow scripts for the current terminal with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again, or run the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe seed_admin.py
```

## Install on macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python seed_admin.py
```

## Run the application

From the project directory, with the virtual environment active:

```bash
uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in a browser. The login page is at [http://127.0.0.1:8000/login](http://127.0.0.1:8000/login), and interactive API documentation is at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). Keep the terminal running while you use the app; press **Ctrl+C** to stop the server.

The initial administrator created by `seed_admin.py` is:

- Username: `admin`
- Password: `admin12345`

These are development credentials only. Do not use them with real or sensitive data. Before deployment, change the username and password in `seed_admin.py` before creating the first administrator. The seed script will not change credentials for an administrator that already exists.

To load sample academic records into an empty database, run this once from the project directory with the virtual environment active:

```text
python seed_demo.py
```

Scholaris creates its SQLite database at `database/scholaris.db` by default. Set the `DATABASE_URL` environment variable to use another SQLAlchemy database URL.

## Accounts and roles

Public self-registration is disabled. Sign in as an administrator to create staff or administrator accounts from the dashboard. Staff can manage academic records; administrator-only actions include account management, record deletion, and event management.

## Run tests

With the virtual environment active:

```bash
python -m pytest -q
```
