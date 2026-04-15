import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from app.models.file_context import FileContext
from app.models.finding import Finding


class DateOrderCheck(BaseCheck):
    check_id = "5.1"
    name = "Datumvolgorde"
    phase = 5
    description = "Startdatum moet voor of gelijk zijn aan einddatum"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if not config.start_date_column or not config.end_date_column:
            return [Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="Datumvolgorde niet geconfigureerd (start_date_column / end_date_column ontbreekt)",
            )]
        if ctx.dataframe is None:
            return []
        df = ctx.dataframe
        start_col, end_col = config.start_date_column, config.end_date_column
        if start_col not in df.columns or end_col not in df.columns:
            return [Finding(severity=Severity.WARNING, check_id=self.check_id,
                description=f"Geconfigureerde datumkolommen niet gevonden: '{start_col}', '{end_col}'")]
        start_dates = pd.to_datetime(df[start_col], errors="coerce")
        end_dates = pd.to_datetime(df[end_col], errors="coerce")
        mask = start_dates.notna() & end_dates.notna() & (start_dates > end_dates)
        violations = df.index[mask].tolist()
        if not violations:
            return []
        return [Finding(severity=Severity.ERROR, check_id=self.check_id,
            description=f"{len(violations)} rijen hebben een startdatum na de einddatum",
            details={"start_column": start_col, "end_column": end_col, "violation_count": len(violations)},
            rows=[int(r) for r in violations[:50]])]
