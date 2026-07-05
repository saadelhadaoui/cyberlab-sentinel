from app.database import get_db


def get_current_user():
    raise NotImplementedError("Authenticated user resolution requires a validated bearer token.")
