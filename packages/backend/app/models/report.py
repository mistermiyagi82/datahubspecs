from datetime import datetime

from pydantic import BaseModel

from app.models.enums import PhaseStatus, ReportStatus
from app.models.finding import Finding


class PhaseResult(BaseModel):
    phase: int
    name: str
    status: PhaseStatus
    summary: str
    statistics: dict = {}
    findings: list[Finding] = []


class Totals(BaseModel):
    errors: int = 0
    warnings: int = 0
    info: int = 0


class ValidationReport(BaseModel):
    file: str
    generated_at: datetime
    status: ReportStatus
    summary: str
    totals: Totals
    phases: list[PhaseResult]
