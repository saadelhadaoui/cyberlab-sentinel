from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CisSummary(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    total: int = Field(ge=0)
    passed: int = Field(alias="pass", ge=0)
    fail: int = Field(ge=0)
    warn: int = Field(ge=0)
    skip: int = Field(default=0, ge=0)
    score_percent: float | None = Field(default=None, ge=0, le=100)
    level1_score: float | None = Field(default=None, ge=0, le=100)
    level2_score: float | None = Field(default=None, ge=0, le=100)


class CisSection(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str
    passed: int = Field(alias="pass", ge=0)
    fail: int = Field(ge=0)
    warn: int = Field(ge=0)
    skip: int = Field(default=0, ge=0)
    score_percent: float | None = Field(default=None, ge=0, le=100)


class CisControl(BaseModel):
    id: str
    section: str
    title: str
    level: int = Field(ge=1, le=2)
    scored: bool = True
    status: str
    evidence: str = ""
    remediation: str = ""


class CisReportInput(BaseModel):
    version: str
    cis_benchmark: str
    timestamp: datetime
    hostname: str
    os_id: str
    os_version: str
    summary: CisSummary
    sections: list[CisSection]
    controls: list[CisControl]
