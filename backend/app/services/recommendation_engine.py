from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.recommendation import Recommendation


def collect_recommendations(db: Session) -> list[dict]:
    """Single source of truth for the Recommendations feed.

    Returns stored recommendations plus one dynamic item per unresolved alert.
    Both the /recommendations endpoint and the report generator consume this,
    so the UI list and the generated report always agree.
    """
    stored = db.scalars(select(Recommendation).order_by(desc(Recommendation.created_at))).all()
    unresolved_alerts = db.scalars(
        select(Alert).where(Alert.is_resolved.is_(False)).order_by(desc(Alert.created_at))
    ).all()

    items: list[dict] = [
        {
            "id": rec.id,
            "category": rec.category,
            "priority": rec.priority,
            "title": rec.title,
            "description": rec.description,
            "created_at": rec.created_at,
            "source": "stored",
        }
        for rec in stored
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
    return items


def recommend_for_ssh_bruteforce(source_ip: str, attempts: int) -> list[dict]:
    if attempts <= 5:
        return []

    return [
        {
            "category": "ssh",
            "priority": "high",
            "title": "Reduce SSH brute-force exposure",
            "description": (
                f"IP {source_ip} generated {attempts} failed attempts. Review access logs, "
                "enforce strong authentication, enable rate limiting, and consider blocking the source."
            ),
        }
    ]
