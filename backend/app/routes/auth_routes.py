from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def auth_status():
    return {"message": "Auth module ready", "jwt": "structure prepared"}


@router.post("/login")
def login():
    return {"message": "Login placeholder", "access_token": "demo-token", "token_type": "bearer"}


@router.post("/register")
def register():
    return {"message": "Register placeholder"}
