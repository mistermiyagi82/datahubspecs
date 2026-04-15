import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class RequiredColumnsFilledCheck(BaseCheck):
    check_id = "4.2"
    name = "Verplichte kolommen gevuld"
    phase = 4
    description = "Check that required columns have no empty values"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        if not config.required_columns:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No required columns configured",
                details={},
            ))
            return findings

        df = ctx.dataframe
        col_names = [str(c) for c in df.columns]

        for req_col in config.required_columns:
            if req_col not in col_names:
                findings.append(Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    column=req_col,
                    description=f"Required column '{req_col}' is missing from the dataset",
                    details={"column": req_col},
                ))
                continue

            series = df[req_col]
            is_empty = series.isna() | series.apply(
                lambda v: isinstance(v, str) and v.strip() == ""
            )
            empty_count = int(is_empty.sum())

            if empty_count > 0:
                example_rows = [int(i) for i in df.index[is_empty].tolist()[:5]]
                findings.append(Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    column=req_col,
                    description=f"Required column '{req_col}' has {empty_count} empty value(s)",
                    details={"column": req_col, "empty_count": empty_count, "example_rows": example_rows},
                ))
            else:
                findings.append(Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    column=req_col,
                    description=f"Required column '{req_col}' is fully populated",
                    details={"column": req_col},
                ))

        return findings
