from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReportBase(BaseModel):
    title: str = Field(
        ...,
        description="Report title",
        examples=["CyberLab Sentinel Security Report - 2024-01-15"],
        min_length=1,
        max_length=180,
    )
    summary: str = Field(
        default="",
        description="Report summary",
        examples=["Found 5 alerts (2 critical, 3 high) and 8 recommendations."],
    )
    file_path: str | None = Field(
        default=None,
        description="Path to generated report file",
        examples=["/reports/report_20240115_103000.html"],
        max_length=500,
    )
    generated_by: str | None = Field(
        default=None,
        description="Username who generated the report",
        examples=["analyst_john"],
        max_length=120,
    )


class ReportCreate(ReportBase):
    pass


class ReportRead(ReportBase):
    id: int = Field(..., description="Unique identifier", examples=[1])
    created_at: datetime = Field(
        ..., description="Creation timestamp", examples=["2024-01-15T10:30:00Z"]
    )

    model_config = ConfigDict(from_attributes=True)
