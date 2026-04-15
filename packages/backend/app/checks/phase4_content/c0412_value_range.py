import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class ValueRangeCheck(BaseCheck):
    check_id = "4.12"
    name = "Waardebereik"
    phase = 4
    description = "Check that numeric values are within configured min/max range"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        if not config.column_rules:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No column_rules configured for range validation",
                details={},
            ))
            return findings

        df = ctx.dataframe
        col_names = [str(c) for c in df.columns]
        checked_any = False

        for col, rule in config.column_rules.items():
            if rule.min_value is None and rule.max_value is None:
                continue
            if col not in col_names:
                continue
            checked_any = True

            numeric = pd.to_numeric(df[col], errors="coerce")
            valid = numeric.dropna()

            out_of_range_mask = pd.Series([False] * len(df), index=df.index)
            if rule.min_value is not None:
                out_of_range_mask |= numeric.notna() & (numeric < rule.min_value)
            if rule.max_value is not None:
                out_of_range_mask |= numeric.notna() & (numeric > rule.max_value)

            out_count = int(out_of_range_mask.sum())
            if out_count > 0:
                example_rows = [int(i) for i in df.index[out_of_range_mask].tolist()[:10]]
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col,
                    description=f"Column '{col}' has {out_count} value(s) outside the configured range [{rule.min_value}, {rule.max_value}]",
                    details={
                        "column": col,
                        "out_of_range_count": out_count,
                        "min_value": rule.min_value,
                        "max_value": rule.max_value,
                        "example_rows": example_rows,
                    },
                ))
            else:
                findings.append(Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    column=col,
                    description=f"All values in column '{col}' are within the configured range",
                    details={"column": col, "min_value": rule.min_value, "max_value": rule.max_value},
                ))

        if not checked_any:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No columns have min_value or max_value configured",
                details={},
            ))

        return findings
