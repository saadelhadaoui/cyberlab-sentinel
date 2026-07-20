import json
import time

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal, get_db
from app.dependencies import get_current_user
from app.models.alert import Alert
from app.models.user import User

router = APIRouter()


def _serialize_alert(alert: Alert) -> dict:
    return {
        "id": alert.id,
        "rule_id": alert.rule_id,
        "machine_id": alert.machine_id,
        "title": alert.title,
        "severity": alert.severity,
        "source_ip": alert.source_ip,
        "description": alert.description,
        "is_resolved": alert.is_resolved,
        "created_at": alert.created_at,
    }


@router.get("/stream")
def stream_alerts(
    after_id: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
):
    def event_stream():
        cursor = after_id
        while True:
            with SessionLocal() as stream_db:
                alerts = stream_db.scalars(
                    select(Alert).where(Alert.id > cursor).order_by(Alert.id).limit(100)
                ).all()
            if alerts:
                for alert in alerts:
                    cursor = alert.id
                    payload = json.dumps(_serialize_alert(alert), default=str)
                    yield f"id: {alert.id}\nevent: alert\ndata: {payload}\n\n"
            else:
                yield ": keepalive\n\n"
            time.sleep(settings.alert_stream_poll_seconds)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/")
def list_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alerts = db.scalars(select(Alert).order_by(desc(Alert.created_at))).all()
    return {
        "message": "Alerts loaded from stored detections",
        "items": [_serialize_alert(alert) for alert in alerts],
    }


class AlertResolutionRequest(BaseModel):
    is_resolved: bool


@router.patch("/{alert_id}")
def update_alert_resolution(
    alert_id: int,
    payload: AlertResolutionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alert = db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    alert.is_resolved = payload.is_resolved
    db.commit()
    db.refresh(alert)
    return {
        "id": alert.id,
        "is_resolved": alert.is_resolved,
        "title": alert.title,
        "severity": alert.severity,
    }
