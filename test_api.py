import os
from datetime import date, timedelta
os.environ["SECRET_KEY"] = "test-secret"
os.environ["DATABASE_URL"] = "sqlite:///./test_scholaris.db"

from fastapi.testclient import TestClient
import pytest

from app.main import app, bootstrap_admin_user, initialize_database_and_admin_user
from app.database import Base, engine, SessionLocal
from app import crud, schemas
from app.auth import _login_attempts, create_access_token
from app.utils import grade_for, hash_password, verify_password

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    _login_attempts.clear()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    crud.create_user(db, schemas.UserCreate(username="admin", password="admin12345", role="admin"))
    crud.create_user(db, schemas.UserCreate(username="staff", password="staff12345", role="staff"))
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


def login(username, password):
    r = client.post("/auth/login", data={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "Running"


def test_root_redirects_to_login():
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/login"


def test_dashboard_page_uses_square_controls():
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert "button, input, select { border-radius: 0 !important; }" in response.text
    assert '@media (max-width: 650px)' in response.text
    assert 'id="sidebarBackdrop"' in response.text
    assert 'id="staffForm"' in response.text


def test_login_and_me():
    token = login("admin", "admin12345")
    r = client.get("/auth/me", headers=headers(token))
    assert r.status_code == 200
    assert r.json()["role"] == "admin"


def test_admin_bootstrap_creates_user_once(monkeypatch):
    Base.metadata.drop_all(bind=engine)
    monkeypatch.setenv("ADMIN_USERNAME", "portfolio-admin")
    monkeypatch.setenv("ADMIN_PASSWORD", "portfolio-password-1")

    initialize_database_and_admin_user()
    monkeypatch.setenv("ADMIN_PASSWORD", "changed-password-2")
    assert bootstrap_admin_user() is False

    db = SessionLocal()
    user = crud.get_user_by_username(db, "portfolio-admin")
    assert user is not None
    assert verify_password("portfolio-password-1", user.hashed_password)
    assert not verify_password("changed-password-2", user.hashed_password)
    db.close()


def test_render_admin_bootstrap_requires_credentials(monkeypatch):
    monkeypatch.setenv("RENDER_SERVICE_ID", "test-service")
    monkeypatch.delenv("ADMIN_USERNAME", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)

    with pytest.raises(RuntimeError, match="ADMIN_USERNAME and ADMIN_PASSWORD"):
        bootstrap_admin_user()


def test_login_rejects_bad_credentials_and_limits_attempts():
    for _ in range(5):
        response = client.post("/auth/login", data={"username": "admin", "password": "wrong"})
        assert response.status_code == 401

    response = client.post("/auth/login", data={"username": "admin", "password": "wrong"})
    assert response.status_code == 429


def test_me_rejects_non_string_token_subject():
    token = create_access_token({"sub": 123})
    response = client.get("/auth/me", headers=headers(token))
    assert response.status_code == 401


def test_password_hashing_and_grade_boundaries():
    hashed = hash_password("password123")
    assert hashed != "password123"
    assert verify_password("password123", hashed)
    assert not verify_password("incorrect", hashed)
    assert [grade_for(score) for score in (75, 65, 55, 50, 49.9)] == ["A", "B", "C", "D", "F"]


def test_staff_cannot_register():
    token = login("staff", "staff12345")
    r = client.post("/auth/register", json={"username": "newguy", "password": "password123", "role": "staff"}, headers=headers(token))
    assert r.status_code == 403


def test_admin_can_register():
    token = login("admin", "admin12345")
    r = client.post("/auth/register", json={"username": "newguy", "password": "password123", "role": "staff"}, headers=headers(token))
    assert r.status_code == 200
    staff_token = login("newguy", "password123")
    response = client.get("/auth/me", headers=headers(staff_token))
    assert response.status_code == 200
    assert response.json()["role"] == "staff"


def test_crud_student_and_report():
    token = login("admin", "admin12345")

    # create lecturer + course
    lec = client.post("/lecturers/", json={
        "staff_number": "L001", "first_name": "Ada", "last_name": "Lovelace",
        "email": "ada@school.edu", "department": "CS"
    }, headers=headers(token)).json()

    course = client.post("/courses/", json={
        "course_code": "CS101", "course_name": "Programming", "credits": 3,
        "lecturer_id": lec["lecturer_id"]
    }, headers=headers(token)).json()

    student = client.post("/students/", json={
        "student_number": "S001", "first_name": "Ama", "last_name": "K",
        "email": "ama@school.edu", "phone": "0244", "course_id": course["course_id"]
    }, headers=headers(token)).json()
    assert student["student_number"] == "S001"

    # add marks
    for score in (80, 90):
        client.post("/marks/", json={
            "student_id": student["student_id"], "course_id": course["course_id"],
            "term": "2024-11", "score": score
        }, headers=headers(token))

    # report
    report = client.get(f"/students/{student['student_id']}/report", headers=headers(token)).json()
    assert report["average"] == 85.0
    assert report["overall_grade"] == "A"


def test_delete_requires_admin():
    staff_token = login("staff", "staff12345")
    admin_token = login("admin", "admin12345")

    s = client.post("/students/", json={
        "student_number": "S002", "first_name": "Kojo", "last_name": "M",
        "email": "kojo@school.edu"
    }, headers=headers(admin_token)).json()

    # staff cannot delete
    r = client.delete(f"/students/{s['student_id']}", headers=headers(staff_token))
    assert r.status_code == 403

    # admin can
    r = client.delete(f"/students/{s['student_id']}", headers=headers(admin_token))
    assert r.status_code == 200


def test_dashboard_role_scoping():
    staff_token = login("staff", "staff12345")
    admin_token = login("admin", "admin12345")

    staff_d = client.get("/dashboard/stats", headers=headers(staff_token)).json()
    assert "monthly" not in staff_d
    assert "top_performers" not in staff_d

    admin_d = client.get("/dashboard/stats", headers=headers(admin_token)).json()
    assert "monthly" in admin_d
    assert "top_performers" in admin_d


def test_dashboard_only_lists_upcoming_events():
    db = SessionLocal()
    crud.create_event(db, schemas.EventCreate(
        title="Past event", event_type="General", date=date.today() - timedelta(days=1)
    ))
    crud.create_event(db, schemas.EventCreate(
        title="Upcoming event", event_type="General", date=date.today() + timedelta(days=1)
    ))
    db.close()

    token = create_access_token({"sub": "admin", "role": "admin"})
    response = client.get("/dashboard/stats", headers=headers(token))
    assert response.status_code == 200
    assert [event["title"] for event in response.json()["events"]] == ["Upcoming event"]