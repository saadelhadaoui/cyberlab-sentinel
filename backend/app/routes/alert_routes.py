from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.alert import Alert
from app.models.user import User

router = APIRouter()


@router.get("/")
def list_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alerts = db.scalars(select(Alert).order_by(desc(Alert.created_at))).all()
    return {
        "message": "Alerts loaded from stored detections",
        "items": [
            {
                "id": alert.id,
                "title": alert.title,
                "severity": alert.severity,
                "source_ip": alert.source_ip,
                "description": alert.description,
                "is_resolved": alert.is_resolved,
                "created_at": alert.created_at,
            }
            for alert in alerts
        ],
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
