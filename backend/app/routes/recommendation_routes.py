from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.alert import Alert
from app.models.recommendation import Recommendation
from app.models.user import User
from app.services.recommendation_engine import (
    recommend_for_missing_headers,
    recommend_for_ssh_bruteforce,
)

router = APIRouter()


@router.get("/")
def list_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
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


@router.post("/generate")
def generate_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Derive actionable recommendations from the latest alerts and web audits and persist them."""
    from app.models.web_audit import WebAudit

    unresolved_alerts = db.scalars(
        select(Alert).where(Alert.is_resolved.is_(False)).order_by(desc(Alert.created_at))
    ).all()
    recent_web_audits = db.scalars(
        select(WebAudit).order_by(desc(WebAudit.created_at)).limit(10)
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

    seen_missing = set()
    for audit in recent_web_audits:
        missing = [h.strip() for h in (audit.missing_headers or "").split(",") if h.strip()]
        new_missing = [h for h in missing if h not in seen_missing]
        if new_missing:
            generated.extend(recommend_for_missing_headers(new_missing))
            seen_missing.update(new_missing)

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
