from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class EventInput(BaseModel):
    source_type: str = Field(default="generic", max_length=40)
    event_type: str | None = Field(default=None, max_length=80)
    severity: str = Field(default="info", max_length=30)
    source_ip: str | None = Field(default=None, max_length=45)
    destination_ip: str | None = Field(default=None, max_length=45)
    hostname: str | None = Field(default=None, max_length=120)
    username: str | None = Field(default=None, max_length=120)
    raw_message: str = Field(min_length=1, max_length=20000)
    occurred_at: datetime | None = None
    data: dict[str, Any] = Field(default_factory=dict)


class EventBatchInput(BaseModel):
    machine: str = Field(min_length=1, max_length=120)
    events: list[EventInput] = Field(min_length=1, max_length=500)
