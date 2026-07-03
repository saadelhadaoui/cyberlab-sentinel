from app.services.auth_service import authenticate_user


def test_authenticate_user_placeholder():
    assert authenticate_user("admin", "password")["authenticated"] is True
