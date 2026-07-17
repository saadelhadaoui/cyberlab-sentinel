from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.alert import Alert
from app.models.log_event import LogEvent
from app.models.user import User
from app.services.detection_engine import detect_security_incidents
from app.services.log_analyzer import analyze_auth_log
from app.services.machine_resolver import resolve_machine

router = APIRouter()


class LogAnalysisRequest(BaseModel):
    content: str
    machine: str | None = None


@router.get("/")
def log_status(current_user: User = Depends(get_current_user)):
    return {"message": "SSH log analysis endpoint ready"}


@router.post("/analyze")
def analyze_logs(
    payload: LogAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    events = analyze_auth_log(payload.content)
    alerts = detect_security_incidents(events)

    machine = resolve_machine(db, payload.machine) if payload.machine else None
    machine_id = machine.id if machine else None

    for event in events:
        db.add(
            LogEvent(
                machine_id=machine_id,
                event_type=event["event_type"],
                source_ip=event.get("source_ip"),
                username=event.get("username"),
                raw_message=event.get("raw_message") or "",
            )
        )

    for alert in alerts:
        db.add(
            Alert(
                title=alert["title"],
                severity=alert["severity"],
                source_ip=alert.get("source_ip"),
                description=alert["description"],
            )
        )

    db.commit()
    return {
        "events": events,
        "alerts": alerts,
        "machine": {"id": machine_id, "hostname": machine.hostname if machine else None},
    }
