import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class ValidDatesCheck(BaseCheck):
    check_id = "4.4"
    name = "Geldige datums"
    phase = 4
    description = "Check that date column values are parseable as valid dates"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        col_names = [str(c) for c in df.columns]

        # Collect date columns from config and detected types
        date_cols: list[str] = []
        for col in config.date_columns:
            if col in col_names and col not in date_cols:
                date_cols.append(col)
        for col in col_names:
            if ctx.column_types.get(col) == "date" and col not in date_cols:
                date_cols.append(col)

        if not date_cols:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No date columns found for validation",
                details={},
            ))
            return findings

        for col in date_cols:
            series = df[col]
            non_null = series.dropna()
            if len(non_null) == 0:
                continue

            parsed = pd.to_datetime(non_null, errors="coerce")
            bad_mask = parsed.isna()
            bad_count = int(bad_mask.sum())

            if bad_count > 0:
                bad_rows = [int(i) for i in non_null.index[bad_mask].tolist()[:10]]
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col,
                    description=f"Column '{col}' has {bad_count} unparseable date value(s)",
                    details={"column": col, "unparseable_count": bad_count, "example_rows": bad_rows},
                ))
            else:
                findings.append(Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    column=col,
                    description=f"All date values in column '{col}' are valid",
                    details={"column": col},
                ))

        return findings
