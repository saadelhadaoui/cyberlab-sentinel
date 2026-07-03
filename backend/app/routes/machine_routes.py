from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def list_machines():
    return {
        "message": "Machines endpoint ready",
        "items": [
            {"id": 1, "hostname": "lab-pc-01", "ip_address": "192.168.10.21", "status": "active"}
        ],
    }
