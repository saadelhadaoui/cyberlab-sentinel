import requests
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.web_audit import WebAudit
from app.services.web_auditor import check_security_headers

router = APIRouter()


class HeaderAuditRequest(BaseModel):
    headers: dict[str, str]


class UrlAuditRequest(BaseModel):
    target_url: str


@router.get("/")
def web_audit_status(current_user: User = Depends(get_current_user)):
    return {"message": "Web security audit endpoint ready"}


@router.post("/headers")
def audit_headers(
    payload: HeaderAuditRequest,
    current_user: User = Depends(get_current_user),
):
    return check_security_headers(payload.headers)


@router.post("/scan")
def scan_url(
    payload: UrlAuditRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not payload.target_url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=400, detail="target_url must start with http:// or https://"
        )

    try:
        response = requests.get(payload.target_url, timeout=10, allow_redirects=True)
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Could not fetch target URL: {exc}") from exc

    result = check_security_headers(dict(response.headers))
    audit = WebAudit(
        target_url=payload.target_url,
        score=result["score"],
        missing_headers=", ".join(result["actionable_headers"]),
        status=result["status"],
    )
    db.add(audit)
    db.commit()
    db.refresh(audit)

    return {
        **result,
        "id": audit.id,
        "target_url": payload.target_url,
        "http_status": response.status_code,
        "final_url": response.url,
        "checked_headers": sorted(response.headers.keys()),
        "created_at": audit.created_at,
    }
