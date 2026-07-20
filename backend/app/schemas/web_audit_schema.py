from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WebAuditBase(BaseModel):
    target_url: str = Field(
        ...,
        description="Target URL to audit",
        examples=["https://example.com"],
        min_length=1,
        max_length=500,
    )
    score: int = Field(
        default=0,
        description="Security score (0-100)",
        examples=[85],
        ge=0,
        le=100,
    )
    missing_headers: str = Field(
        default="",
        description="Comma-separated list of missing security headers",
        examples=["X-Frame-Options, Content-Security-Policy, Referrer-Policy"],
    )
    status: str = Field(
        default="completed",
        description="Audit status",
        examples=["completed", "pending", "failed"],
    )


class WebAuditCreate(WebAuditBase):
    pass


class WebAuditRead(WebAuditBase):
    id: int = Field(..., description="Unique identifier", examples=[1])
    created_at: datetime = Field(
        ..., description="Creation timestamp", examples=["2024-01-15T10:30:00Z"]
    )

    model_config = ConfigDict(from_attributes=True)
