from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LogEventBase(BaseModel):
    machine_id: int | None = Field(
        default=None,
        description="Associated machine ID",
        examples=[1],
    )
    event_type: str = Field(
        ...,
        description="Type of log event",
        examples=[
            "failed_password",
            "accepted_login",
            "invalid_user",
            "sudo_activity",
            "user_created",
        ],
    )
    source_ip: str | None = Field(
        default=None,
        description="Source IP address",
        examples=["192.168.1.100"],
    )
    username: str | None = Field(
        default=None,
        description="Username associated with the event",
        examples=["john.doe"],
        max_length=120,
    )
    raw_message: str = Field(
        ...,
        description="Raw log message",
        examples=["Failed password for john.doe from 192.168.1.100 port 22 ssh2"],
    )


class LogEventCreate(LogEventBase):
    pass


class LogEventRead(LogEventBase):
    id: int = Field(..., description="Unique identifier", examples=[1])
    occurred_at: datetime = Field(
        ..., description="Event timestamp", examples=["2024-01-15T10:30:00Z"]
    )

    model_config = ConfigDict(from_attributes=True)
