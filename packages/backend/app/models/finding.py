from pydantic import BaseModel

from app.models.enums import Severity


class Finding(BaseModel):
    severity: Severity
    check_id: str
    column: str | None = None
    description: str
    details: dict = {}
    rows: list[int] = []
