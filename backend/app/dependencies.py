from app.database import get_db


def get_current_user_placeholder():
    return {"id": 1, "username": "admin", "role": "admin"}
