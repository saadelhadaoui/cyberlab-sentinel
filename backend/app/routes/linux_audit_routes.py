import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.linux_audit import LinuxAudit
from app.services.linux_auditor import run_linux_hardening_audit

router = APIRouter()


class LinuxAuditRequest(BaseModel):
    machine: str
    evidence: str


@router.get("/")
def linux_audit_status():
    return {
        "message": "Linux audit accepts submitted command and config evidence",
        "checks": ["ssh", "firewall", "updates", "permissions"],
    }


@router.post("/analyze")
def analyze_linux_evidence(payload: LinuxAuditRequest, db: Session = Depends(get_db)):
    result = run_linux_hardening_audit(payload.machine, payload.evidence)
    audit = LinuxAudit(
        score=result["score"],
        findings=json.dumps(result["groups"]),
        status="completed",
    )
    db.add(audit)
    db.commit()
    db.refresh(audit)
    return {**result, "id": audit.id, "created_at": audit.created_at}
