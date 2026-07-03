from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LogEventBase(BaseModel):
    machine_id: int | None = None
    event_type: str
    source_ip: str | None = None
    username: str | None = None
    raw_message: str


class LogEventCreate(LogEventBase):
    pass


class LogEventRead(LogEventBase):
    id: int
    occurred_at: datetime

    model_config = ConfigDict(from_attributes=True)
