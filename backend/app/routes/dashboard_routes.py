from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def dashboard_summary():
    return {
        "machines": 24,
        "open_alerts": 7,
        "critical_alerts": 2,
        "average_security_score": 78,
        "message": "Dashboard metrics placeholder",
    }
