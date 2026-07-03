from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def linux_audit_status():
    return {
        "message": "Linux hardening audit endpoint ready",
        "checks": ["ssh", "firewall", "updates", "permissions"],
    }
