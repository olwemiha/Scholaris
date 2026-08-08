from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
# Prefer python-jose but fall back to PyJWT when available so the app
# still imports even if the environment is missing one of the packages.
try:
    from jose import JWTError, jwt  # type: ignore
except Exception:
    try:
        import jwt as _pyjwt  # type: ignore

        class JWTError(Exception):
            pass

        class _JWTAdapter:
            @staticmethod
            def encode(payload, key, algorithm=None, **kwargs):
                # PyJWT uses 'algorithm' kwarg; keep a compatible signature.
                return _pyjwt.encode(payload, key, algorithm=algorithm or kwargs.get('algorithm'))

            @staticmethod
            def decode(token, key, algorithms=None, **kwargs):
                return _pyjwt.decode(token, key, algorithms=algorithms or [])

        jwt = _JWTAdapter()
    except Exception:
        raise RuntimeError("Missing JWT library: install 'python-jose' or 'PyJWT'")

from sqlalchemy.orm import Session

from app.database import get_db
from app import models

# ---- Config ----
# NOTE: for a real deployment, move SECRET_KEY into an environment variable.
# For a portfolio project this is fine, just don't reuse this exact string publicly.
SECRET_KEY = "change-this-to-a-long-random-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise credentials_exception
    return user


def require_admin(current_user: models.User = Depends(get_current_user)) -> models.User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


def require_staff_or_admin(current_user: models.User = Depends(get_current_user)) -> models.User:
    if current_user.role not in ("admin", "staff"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Staff or admin access required",
        )
    return current_user


def require_student(current_user: models.User = Depends(get_current_user)) -> models.User:
    if current_user.role != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student access only",
        )
    return current_user