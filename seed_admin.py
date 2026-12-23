"""Create the first admin user. Run: python seed_admin.py"""
import os

from app.database import SessionLocal, engine
from app.models import Base
from app import crud, schemas

username = os.getenv("ADMIN_USERNAME")
password = os.getenv("ADMIN_PASSWORD")
is_render = bool(os.getenv("RENDER_SERVICE_ID"))

if bool(username) != bool(password):
    raise SystemExit("Set both ADMIN_USERNAME and ADMIN_PASSWORD, or neither.")
if not username:
    if is_render:
        raise SystemExit("Set ADMIN_USERNAME and ADMIN_PASSWORD in the Render environment.")
    username, password = "admin", "admin12345"

Base.metadata.create_all(bind=engine)

with SessionLocal() as db:
    if crud.get_user_by_username(db, username):
        print(f"User '{username}' already exists; no changes made.")
    else:
        crud.create_user(
            db,
            schemas.UserCreate(username=username, password=password, role="admin"),
        )
        print(f"Created administrator user '{username}'.")