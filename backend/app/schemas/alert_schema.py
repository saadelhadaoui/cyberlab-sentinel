from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AlertBase(BaseModel):
    title: str
    severity: str
    source_ip: str | None = None
    description: str
    is_resolved: bool = False


class AlertCreate(AlertBase):
    pass


class AlertRead(AlertBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
