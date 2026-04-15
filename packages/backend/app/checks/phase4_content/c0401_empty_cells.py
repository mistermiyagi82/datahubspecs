import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class EmptyCellsCheck(BaseCheck):
    check_id = "4.1"
    name = "Lege cellen"
    phase = 4
    description = "Detect empty or whitespace-only cells per column"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe

        for col in df.columns:
            col_str = str(col)
            series = df[col]
            # A cell is empty if it is NaN/None or a whitespace-only string
            is_empty = series.isna() | series.apply(
                lambda v: isinstance(v, str) and v.strip() == ""
            )
            empty_indices = df.index[is_empty].tolist()
            empty_count = len(empty_indices)

            if empty_count > 0:
                example_rows = [int(i) for i in empty_indices[:5]]
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col_str,
                    description=f"Column '{col_str}' has {empty_count} empty cell(s)",
                    details={"column": col_str, "empty_count": empty_count, "example_rows": example_rows},
                ))

        if not findings:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No empty cells detected",
                details={},
            ))

        return findings
