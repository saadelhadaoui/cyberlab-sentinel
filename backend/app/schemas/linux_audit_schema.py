from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LinuxAuditBase(BaseModel):
    machine_id: int | None = None
    score: int = 0
    findings: str = ""
    status: str = "completed"


class LinuxAuditCreate(LinuxAuditBase):
    pass


class LinuxAuditRead(LinuxAuditBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
