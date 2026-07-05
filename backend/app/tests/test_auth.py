from app.services.auth_service import authenticate_user
from app.utils.password_hashing import hash_password


def test_authenticate_user_verifies_hash():
    password_hash = hash_password("password")
    assert authenticate_user("admin", "password", password_hash)["authenticated"] is True
    assert authenticate_user("admin", "wrong", password_hash)["authenticated"] is False
