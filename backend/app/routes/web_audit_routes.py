from fastapi import APIRouter
from pydantic import BaseModel

from app.services.web_auditor import check_security_headers

router = APIRouter()


class HeaderAuditRequest(BaseModel):
    headers: dict[str, str]


@router.get("/")
def web_audit_status():
    return {"message": "Web security audit endpoint ready"}


@router.post("/headers")
def audit_headers(payload: HeaderAuditRequest):
    return check_security_headers(payload.headers)
