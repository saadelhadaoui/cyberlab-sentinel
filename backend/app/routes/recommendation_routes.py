from fastapi import APIRouter

from app.services.recommendation_engine import recommend_for_missing_headers, recommend_for_ssh_bruteforce

router = APIRouter()


@router.get("/")
def list_recommendations():
    return {
        "message": "Recommendations endpoint ready",
        "items": recommend_for_ssh_bruteforce("203.0.113.14", 8)
        + recommend_for_missing_headers(["Content-Security-Policy"]),
    }
