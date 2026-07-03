from datetime import datetime

from pydantic import BaseModel, ConfigDict


class WebAuditBase(BaseModel):
    target_url: str
    score: int = 0
    missing_headers: str = ""
    status: str = "completed"


class WebAuditCreate(WebAuditBase):
    pass


class WebAuditRead(WebAuditBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
