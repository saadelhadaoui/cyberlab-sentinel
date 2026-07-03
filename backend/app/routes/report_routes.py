from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def list_reports():
    return {
        "message": "Reports endpoint ready",
        "items": [{"id": 1, "title": "Weekly CyberLab Security Report", "status": "generated"}],
    }
