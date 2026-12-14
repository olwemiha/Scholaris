"""Create the first admin user. Run: python seed_admin.py"""
from app.database import SessionLocal, engine
from app.models import Base
from app import crud, schemas

Base.metadata.create_all(bind=engine)

db = SessionLocal()

username = "admin"
password = "admin12345"  # change after first login via API if you want

if crud.get_user_by_username(db, username):
    print(f"User '{username}' already exists.")
else:
    crud.create_user(
        db,
        schemas.UserCreate(username=username, password=password, role="admin"),
    )
    print(f"Created admin user: {username} / {password}")

db.close()