import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_collector_key
from app.models.linux_audit import LinuxAudit
from app.models.user import User
from app.schemas.cis_schema import CisReportInput
from app.services.cis_importer import import_cis_report
from app.services.linux_auditor import run_linux_hardening_audit
from app.services.machine_resolver import resolve_machine
from app.services.machine_service import record_machine_heartbeat

router = APIRouter()


class LinuxAuditRequest(BaseModel):
    machine: str
    evidence: str


def _import_report(report: CisReportInput, db: Session, *, heartbeat: bool = False):
    machine = resolve_machine(db, report.hostname)
    if not machine:
        raise HTTPException(
            status_code=404,
            detail="Register the report hostname before importing its CIS audit",
        )
    if heartbeat:
        record_machine_heartbeat(machine)
    return import_cis_report(db, machine, report)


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


@router.post("/import")
def import_cis_audit(
    report: CisReportInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _import_report(report, db)


@router.post("/collector-import")
def collector_import_cis_audit(
    report: CisReportInput,
    db: Session = Depends(get_db),
    collector_key: str = Depends(require_collector_key),
):
    return _import_report(report, db, heartbeat=True)
