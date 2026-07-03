def authenticate_user(username: str, password: str) -> dict:
    return {"username": username, "authenticated": bool(username and password)}


def create_user_token(username: str) -> dict:
    return {"access_token": f"demo-token-for-{username}", "token_type": "bearer"}
