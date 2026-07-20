from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AlertBase(BaseModel):
    title: str = Field(
        ...,
        description="Alert title",
        examples=["Possible SSH brute-force activity"],
        min_length=1,
        max_length=160,
    )
    severity: str = Field(
        ...,
        description="Alert severity level",
        examples=["high"],
        pattern=r"^(low|medium|high|critical)$",
    )
    source_ip: str | None = Field(
        default=None,
        description="Source IP address",
        examples=["192.168.1.100"],
    )
    description: str = Field(
        ...,
        description="Detailed description of the alert",
        examples=["50 failed SSH password attempts detected from 192.168.1.100."],
    )
    is_resolved: bool = Field(
        default=False,
        description="Whether the alert has been resolved",
        examples=[False],
    )


class AlertCreate(AlertBase):
    pass


class AlertRead(AlertBase):
    id: int = Field(..., description="Unique identifier", examples=[1])
    created_at: datetime = Field(
        ..., description="Creation timestamp", examples=["2024-01-15T10:30:00Z"]
    )

    model_config = ConfigDict(from_attributes=True)
