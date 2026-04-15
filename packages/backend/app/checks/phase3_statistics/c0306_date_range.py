import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class DateRangeCheck(BaseCheck):
    check_id = "3.6"
    name = "Datumbereik"
    phase = 3
    description = "Compute date range for date columns (informational)"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        date_ranges: dict[str, dict] = {}

        # Identify date columns from ctx.column_types if available
        date_cols = [
            col for col in df.columns
            if ctx.column_types.get(str(col)) == "date"
        ]

        # Fall back: try all columns if column_types not populated
        if not date_cols and not ctx.column_types:
            for col in df.columns:
                parsed = pd.to_datetime(df[col], errors="coerce")
                if parsed.notna().sum() / max(len(df), 1) >= 0.9:
                    date_cols.append(col)

        for col in date_cols:
            col_str = str(col)
            parsed = pd.to_datetime(df[col], errors="coerce").dropna()

            if len(parsed) == 0:
                continue

            date_ranges[col_str] = {
                "min": str(parsed.min().date()),
                "max": str(parsed.max().date()),
            }

        ctx.metadata["date_ranges"] = date_ranges

        if date_ranges:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"Date ranges computed for {len(date_ranges)} column(s)",
                details={"date_ranges": date_ranges},
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No date columns found for range computation",
                details={},
            ))

        return findings
