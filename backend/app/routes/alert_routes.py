from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert

router = APIRouter()


@router.get("/")
def list_alerts(db: Session = Depends(get_db)):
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
