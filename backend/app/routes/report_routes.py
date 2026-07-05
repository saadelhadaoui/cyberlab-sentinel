from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.report import Report

router = APIRouter()


@router.get("/")
def list_reports(db: Session = Depends(get_db)):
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
