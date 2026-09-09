from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.alert import Alert
from app.models.report import Report
from app.models.user import User
from app.services.recommendation_engine import collect_recommendations
from app.services.report_generator import render_report_html, summarize_report

router = APIRouter()

REPORTS_DIR = Path(__file__).resolve().parents[3] / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


class ReportGenerateRequest(BaseModel):
    title: str | None = None
    scope: str = "all"


@router.get("/")
def list_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reports = db.scalars(select(Report).order_by(desc(Report.created_at))).all()
    return {
        "message": "Reports loaded from generated records",
        "items": [
            {
                "id": report.id,
                "title": report.title,
                "summary": report.summary,
                "file_path": report.file_path,
                "generated_by": report.generated_by,
                "status": "ready" if report.file_path else "recorded",
                "created_at": report.created_at,
            }
            for report in reports
        ],
    }


@router.get("/{report_id}/html")
def get_report_html(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.get(Report, report_id)
    if not report or not report.file_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    path = Path(report.file_path)
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report file missing")
    return {"html": path.read_text(encoding="utf-8")}


@router.post("/generate")
def generate_report(
    payload: ReportGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alerts = db.scalars(select(Alert).order_by(desc(Alert.created_at)).limit(50)).all()
    # Same source as the /recommendations page: stored rows + one per unresolved alert.
    # render_report_html reads attributes via getattr, so wrap each dict in SimpleNamespace.
    recommendations = [SimpleNamespace(**item) for item in collect_recommendations(db)[:50]]

    title = (
        payload.title
        or f"CyberLab Sentinel Security Report - {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}"
    )
    summary = summarize_report(alerts, recommendations)

    rendered = render_report_html(
        title=title,
        summary=summary,
        alerts=alerts,
        recommendations=recommendations,
        generated_by=current_user.username,
    )

    safe_title = (
        "".join(c for c in title if c.isalnum() or c in "-_ ")[:80].strip().replace(" ", "_")
    )
    filename = f"report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{safe_title}.html"
    file_path = REPORTS_DIR / filename
    file_path.write_text(rendered, encoding="utf-8")

    report = Report(
        title=title,
        summary=summary,
        file_path=str(file_path),
        generated_by=current_user.username,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "id": report.id,
        "title": report.title,
        "summary": report.summary,
        "file_path": report.file_path,
        "generated_by": report.generated_by,
        "created_at": report.created_at,
        "alert_count": len(alerts),
        "recommendation_count": len(recommendations),
    }
