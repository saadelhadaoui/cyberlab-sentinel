from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LinuxAuditBase(BaseModel):
    machine_id: int | None = Field(
        default=None,
        description="Associated machine ID",
        examples=[1],
    )
    score: int = Field(
        default=0,
        description="Hardening score (0-100)",
        examples=[75],
        ge=0,
        le=100,
    )
    findings: str = Field(
        default="",
        description="JSON string of audit findings",
        examples=['{"ssh": {"root_login": true}, "firewall": {"enabled": false}}'],
    )
    status: str = Field(
        default="completed",
        description="Audit status",
        examples=["completed", "pending", "failed"],
    )


class LinuxAuditCreate(LinuxAuditBase):
    pass


class LinuxAuditRead(LinuxAuditBase):
    id: int = Field(..., description="Unique identifier", examples=[1])
    created_at: datetime = Field(
        ..., description="Creation timestamp", examples=["2024-01-15T10:30:00Z"]
    )

    model_config = ConfigDict(from_attributes=True)
