from app.utils.jwt_handler import create_access_token
from app.utils.password_hashing import verify_password


def authenticate_user(username: str, password: str, hashed_password: str | None = None) -> dict:
    if not username or not password or not hashed_password:
        return {"username": username, "authenticated": False}
    try:
        authenticated = verify_password(password, hashed_password)
    except ValueError:
        authenticated = False
    return {"username": username, "authenticated": authenticated}


def create_user_token(username: str, role: str = "analyst") -> dict:
    return {
        "access_token": create_access_token({"sub": username, "role": role}),
        "token_type": "bearer",
    }
