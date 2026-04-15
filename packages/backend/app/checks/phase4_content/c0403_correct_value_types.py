import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity

_MISMATCH_THRESHOLD = 0.05  # warn if > 5% of values can't be parsed


class CorrectValueTypesCheck(BaseCheck):
    check_id = "4.3"
    name = "Correcte waardetypen"
    phase = 4
    description = "Check that values in configured columns match their expected type"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        col_names = [str(c) for c in df.columns]
        checked_any = False

        # Check date columns
        for col in config.date_columns:
            if col not in col_names:
                continue
            checked_any = True
            series = df[col].dropna()
            if len(series) == 0:
                continue
            parsed = pd.to_datetime(series, errors="coerce", infer_datetime_format=True)
            fail_rate = parsed.isna().sum() / len(series)
            if fail_rate > _MISMATCH_THRESHOLD:
                bad_count = int(parsed.isna().sum())
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col,
                    description=f"Column '{col}' (date): {bad_count} value(s) ({fail_rate:.1%}) cannot be parsed as date",
                    details={"column": col, "expected_type": "date", "unparseable_count": bad_count, "fail_rate": round(float(fail_rate), 4)},
                ))
            else:
                findings.append(Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    column=col,
                    description=f"Column '{col}' values are consistent with date type",
                    details={"column": col, "expected_type": "date"},
                ))

        # Check amount columns
        for col in config.amount_columns:
            if col not in col_names:
                continue
            checked_any = True
            series = df[col].dropna()
            if len(series) == 0:
                continue
            # Normalize Dutch decimal notation before parsing
            normalized = series.apply(
                lambda v: str(v).replace(".", "").replace(",", ".") if isinstance(v, str) else v
            )
            parsed = pd.to_numeric(normalized, errors="coerce")
            fail_rate = parsed.isna().sum() / len(series)
            if fail_rate > _MISMATCH_THRESHOLD:
                bad_count = int(parsed.isna().sum())
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col,
                    description=f"Column '{col}' (amount): {bad_count} value(s) ({fail_rate:.1%}) cannot be parsed as number",
                    details={"column": col, "expected_type": "amount", "unparseable_count": bad_count, "fail_rate": round(float(fail_rate), 4)},
                ))
            else:
                findings.append(Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    column=col,
                    description=f"Column '{col}' values are consistent with numeric (amount) type",
                    details={"column": col, "expected_type": "amount"},
                ))

        if not checked_any:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No date_columns or amount_columns configured for type validation",
                details={},
            ))

        return findings
