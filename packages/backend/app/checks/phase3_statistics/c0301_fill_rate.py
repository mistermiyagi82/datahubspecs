from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class FillRateCheck(BaseCheck):
    check_id = "3.1"
    name = "Vulgraad"
    phase = 3
    description = "Compute fill rate per column and warn for columns below threshold"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        total_rows = len(df)

        if total_rows == 0:
            return findings

        threshold = config.fill_rate_threshold
        fill_rates: dict[str, float] = {}

        for col in df.columns:
            col_str = str(col)
            # Count non-empty values: not NaN, not whitespace-only strings
            series = df[col]
            non_empty = series.apply(
                lambda v: not (
                    (hasattr(v, "__class__") and type(v).__name__ == "float" and v != v)
                    or (isinstance(v, float) and v != v)
                    or (isinstance(v, str) and v.strip() == "")
                    or v is None
                )
            )
            # Use pandas isna for NaN detection
            import pandas as pd
            non_null = ~pd.isna(series)
            # Also exclude empty strings
            is_empty_str = series.apply(lambda v: isinstance(v, str) and v.strip() == "")
            effective_non_empty = non_null & ~is_empty_str
            rate = effective_non_empty.sum() / total_rows
            fill_rates[col_str] = round(float(rate), 4)

        ctx.metadata["fill_rates"] = fill_rates

        for col, rate in fill_rates.items():
            severity = Severity.WARNING if rate < threshold else Severity.INFO
            description = (
                f"Column '{col}' has fill rate {rate:.1%}, below threshold {threshold:.1%}"
                if rate < threshold
                else f"Column '{col}' fill rate: {rate:.1%}"
            )
            findings.append(Finding(
                severity=severity,
                check_id=self.check_id,
                column=col,
                description=description,
                details={"column": col, "fill_rate": rate},
            ))

        return findings
