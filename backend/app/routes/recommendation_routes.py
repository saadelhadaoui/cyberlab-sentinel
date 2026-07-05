from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.recommendation import Recommendation

router = APIRouter()


@router.get("/")
def list_recommendations(db: Session = Depends(get_db)):
    stored_recommendations = db.scalars(
        select(Recommendation).order_by(desc(Recommendation.created_at))
    ).all()
    unresolved_alerts = db.scalars(
        select(Alert).where(Alert.is_resolved.is_(False)).order_by(desc(Alert.created_at))
    ).all()

    items = [
        {
            "id": recommendation.id,
            "category": recommendation.category,
            "priority": recommendation.priority,
            "title": recommendation.title,
            "description": recommendation.description,
            "created_at": recommendation.created_at,
            "source": "stored",
        }
        for recommendation in stored_recommendations
    ]

    for alert in unresolved_alerts:
        items.append(
            {
                "id": f"alert-{alert.id}",
                "category": "alert",
                "priority": alert.severity,
                "title": f"Investigate: {alert.title}",
                "description": alert.description,
                "created_at": alert.created_at,
                "source": "unresolved_alert",
                "affects": alert.source_ip or "environment",
            }
        )

    return {
        "message": "Recommendations generated from stored items and unresolved alerts",
        "items": items,
    }
