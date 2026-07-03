from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReportBase(BaseModel):
    title: str
    summary: str = ""
    file_path: str | None = None
    generated_by: str | None = None


class ReportCreate(ReportBase):
    pass


class ReportRead(ReportBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
