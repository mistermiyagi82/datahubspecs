import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class UniquenessCheck(BaseCheck):
    check_id = "3.3"
    name = "Uniciteit"
    phase = 3
    description = "Compute uniqueness ratio per column (informational)"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        total_rows = len(df)

        if total_rows == 0:
            return findings

        uniqueness: dict[str, float] = {}

        for col in df.columns:
            col_str = str(col)
            n_unique = df[col].nunique(dropna=False)
            ratio = round(n_unique / total_rows, 4)
            uniqueness[col_str] = ratio
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                column=col_str,
                description=f"Column '{col_str}' has uniqueness ratio {ratio:.1%} ({n_unique} unique values out of {total_rows} rows)",
                details={"column": col_str, "uniqueness_rate": ratio, "unique_count": int(n_unique), "total_rows": total_rows},
            ))

        ctx.metadata["uniqueness"] = uniqueness

        return findings
