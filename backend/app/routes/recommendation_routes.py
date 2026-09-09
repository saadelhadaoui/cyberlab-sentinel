from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.alert import Alert
from app.models.recommendation import Recommendation
from app.models.user import User
from app.services.recommendation_engine import (
    collect_recommendations,
    recommend_for_ssh_bruteforce,
)

router = APIRouter()


@router.get("/")
def list_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return {
        "message": "Recommendations generated from stored items and unresolved alerts",
        "items": collect_recommendations(db),
    }


@router.post("/generate")
def generate_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Derive actionable recommendations from the latest alerts and persist them."""
    unresolved_alerts = db.scalars(
        select(Alert).where(Alert.is_resolved.is_(False)).order_by(desc(Alert.created_at))
    ).all()

    generated = []
    for alert in unresolved_alerts:
        if alert.title and "brute" in alert.title.lower() and alert.source_ip:
            attempts = (
                int((alert.description or "").split(" ")[0] or 0)
                if (alert.description or "")[:1].isdigit()
                else 6
            )
            generated.extend(recommend_for_ssh_bruteforce(alert.source_ip, attempts))

    persisted = []
    existing_titles = {row.title for row in db.scalars(select(Recommendation.title)).all()}
    for generated_rec in generated:
        if generated_rec["title"] in existing_titles:
            continue
        recommendation = Recommendation(
            category=generated_rec["category"],
            title=generated_rec["title"],
            description=generated_rec["description"],
            priority=generated_rec["priority"],
        )
        db.add(recommendation)
        persisted.append(recommendation)
        existing_titles.add(generated_rec["title"])

    db.commit()
    for persisted_rec in persisted:
        db.refresh(persisted_rec)

    return {
        "message": "Recommendations generated and persisted",
        "generated": [
            {
                "id": rec.id,
                "category": rec.category,
                "title": rec.title,
                "description": rec.description,
                "priority": rec.priority,
                "created_at": rec.created_at,
            }
            for rec in persisted
        ],
    }
