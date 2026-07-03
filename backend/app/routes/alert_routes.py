from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def list_alerts():
    return {
        "message": "Alerts endpoint ready",
        "items": [
            {
                "id": 1,
                "title": "Repeated SSH failures",
                "severity": "high",
                "source_ip": "203.0.113.14",
                "is_resolved": False,
            }
        ],
    }
