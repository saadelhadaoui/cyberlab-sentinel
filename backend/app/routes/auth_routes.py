from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.utils.jwt_handler import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_token_type,
)
from app.utils.password_hashing import hash_password, verify_password

router = APIRouter()


def get_limiter(request: Request) -> Any:
    """Get the limiter from app state, or a no-op limiter if disabled."""
    if hasattr(request.app.state, "limiter") and request.app.state.limiter.enabled:
        return request.app.state.limiter

    # Return a no-op limiter
    class NoOpLimiter:
        def limit(self, *args, **kwargs):
            def decorator(func):
                return func

            return decorator

    return NoOpLimiter()


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


@router.get("/")
def auth_status():
    return {"message": "Auth module ready", "jwt": "enabled", "refresh": "enabled"}


@router.get("/me")
def current_user_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at,
    }


@router.post("/login")
def login(request: Request, payload: LoginRequest, db: Session = Depends(get_db)):
    limiter = get_limiter(request)
    limiter.limit("5/minute")(lambda: None)  # type: ignore
    user = db.scalar(select(User).where(User.username == payload.username))
    invalid_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password",
    )
    if not user or not user.is_active:
        raise invalid_error

    try:
        password_ok = verify_password(payload.password, user.hashed_password)
    except ValueError as exc:
        raise invalid_error from exc

    if not password_ok:
        raise invalid_error

    access_token = create_access_token({"sub": user.username, "role": user.role})
    refresh_token = create_refresh_token({"sub": user.username, "role": user.role})
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@router.post("/refresh")
def refresh_token(request: Request, payload: RefreshRequest):
    limiter = get_limiter(request)
    limiter.limit("10/minute")(lambda: None)  # type: ignore
    try:
        token_data = decode_token(payload.refresh_token)
        if not verify_token_type(payload.refresh_token, "refresh"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
            )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        ) from exc

    username = token_data.get("sub")
    role = token_data.get("role", "analyst")
    new_access_token = create_access_token({"sub": username, "role": role})
    new_refresh_token = create_refresh_token({"sub": username, "role": role})
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
    }


@router.post("/register")
def register(request: Request, payload: RegisterRequest, db: Session = Depends(get_db)):
    limiter = get_limiter(request)
    limiter.limit("3/minute")(lambda: None)  # type: ignore
    user = User(
        username=payload.username,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role="analyst",
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exists",
        ) from exc
    db.refresh(user)
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at,
    }
