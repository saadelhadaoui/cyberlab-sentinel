import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.linux_audit import LinuxAudit
from app.models.user import User
from app.services.linux_auditor import run_linux_hardening_audit
from app.services.machine_resolver import resolve_machine

router = APIRouter()


class LinuxAuditRequest(BaseModel):
    machine: str
    evidence: str


@router.get("/")
def linux_audit_status(current_user: User = Depends(get_current_user)):
    return {
        "message": "Linux audit accepts submitted command and config evidence",
        "checks": ["ssh", "firewall", "updates", "permissions"],
    }


@router.post("/analyze")
def analyze_linux_evidence(
    payload: LinuxAuditRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = run_linux_hardening_audit(payload.machine, payload.evidence)
    machine = resolve_machine(db, payload.machine)
    audit = LinuxAudit(
        machine_id=machine.id if machine else None,
        score=result["score"],
        findings=json.dumps(result["groups"]),
        status="completed",
    )
    db.add(audit)
    db.commit()
    db.refresh(audit)
    return {
        **result,
        "id": audit.id,
        "machine_id": audit.machine_id,
        "created_at": audit.created_at,
    }
