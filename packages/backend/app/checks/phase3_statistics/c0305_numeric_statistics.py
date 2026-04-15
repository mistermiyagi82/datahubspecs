import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class NumericStatisticsCheck(BaseCheck):
    check_id = "3.5"
    name = "Numerieke statistieken"
    phase = 3
    description = "Compute min/max/mean/median/stddev for numeric columns (informational)"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        numeric_stats: dict[str, dict] = {}

        # Identify numeric columns from ctx.column_types if available
        numeric_cols = [
            col for col in df.columns
            if ctx.column_types.get(str(col)) in ("integer", "float")
        ]

        # Fall back to pandas numeric detection if column_types not populated
        if not numeric_cols and not ctx.column_types:
            for col in df.columns:
                numeric_series = pd.to_numeric(df[col], errors="coerce")
                if numeric_series.notna().sum() > 0:
                    numeric_cols.append(col)

        for col in numeric_cols:
            col_str = str(col)
            numeric_series = pd.to_numeric(df[col], errors="coerce").dropna()

            if len(numeric_series) == 0:
                continue

            stats = {
                "min": float(numeric_series.min()),
                "max": float(numeric_series.max()),
                "mean": float(numeric_series.mean()),
                "median": float(numeric_series.median()),
                "std": float(numeric_series.std()) if len(numeric_series) > 1 else 0.0,
            }
            numeric_stats[col_str] = stats

        ctx.metadata["numeric_stats"] = numeric_stats

        if numeric_stats:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"Numeric statistics computed for {len(numeric_stats)} column(s)",
                details={"numeric_stats": numeric_stats},
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No numeric columns found for statistics",
                details={},
            ))

        return findings
