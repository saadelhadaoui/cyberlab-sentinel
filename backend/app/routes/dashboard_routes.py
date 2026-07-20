from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.scoring.severity_score import severity_weight
from app.database import get_db
from app.dependencies import get_current_user
from app.models.alert import Alert
from app.models.linux_audit import LinuxAudit
from app.models.machine import Machine
from app.models.user import User
from app.models.web_audit import WebAudit

router = APIRouter()

SEVERITY_PENALTY = {"low": 3, "medium": 7, "high": 15, "critical": 25}


@router.get("/")
def dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    machine_count = db.scalar(select(func.count(Machine.id))) or 0
    open_alerts = db.scalars(select(Alert).where(Alert.is_resolved.is_(False))).all()
    critical_alerts = sum(1 for alert in open_alerts if alert.severity == "critical")
    web_scores = db.scalars(select(WebAudit.score)).all()
    linux_scores = db.scalars(select(LinuxAudit.score)).all()
    audit_scores = [score for score in [*web_scores, *linux_scores] if score is not None]

    if audit_scores:
        average_security_score = int(sum(audit_scores) / len(audit_scores))
        score_source = "audit_scores"
    elif open_alerts:
        penalty = sum(
            SEVERITY_PENALTY.get(alert.severity, severity_weight(alert.severity) * 5)
            for alert in open_alerts
        )
        average_security_score = max(0, 100 - penalty)
        score_source = "open_alert_penalty"
    else:
        average_security_score = 100 if machine_count else 0
        score_source = "inventory_state"

    return {
        "machines": machine_count,
        "open_alerts": len(open_alerts),
        "critical_alerts": critical_alerts,
        "average_security_score": average_security_score,
        "score_source": score_source,
        "message": "Dashboard metrics calculated from current data",
    }
