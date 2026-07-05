from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.log_event import LogEvent
from app.services.detection_engine import detect_security_incidents
from app.services.log_analyzer import analyze_auth_log

router = APIRouter()


class LogAnalysisRequest(BaseModel):
    content: str


@router.get("/")
def log_status():
    return {"message": "SSH log analysis endpoint ready"}


@router.post("/analyze")
def analyze_logs(payload: LogAnalysisRequest, db: Session = Depends(get_db)):
    events = analyze_auth_log(payload.content)
    alerts = detect_security_incidents(events)

    for event in events:
        db.add(
            LogEvent(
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
    return {"events": events, "alerts": alerts}
