import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class TextLengthCheck(BaseCheck):
    check_id = "3.7"
    name = "Tekstlengte"
    phase = 3
    description = "Compute text length statistics for string columns (informational)"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        text_lengths: dict[str, dict] = {}

        # Identify string columns from ctx.column_types if available
        string_cols = [
            col for col in df.columns
            if ctx.column_types.get(str(col)) == "string"
        ]

        # Fall back: use all non-numeric columns if column_types not populated
        if not string_cols and not ctx.column_types:
            string_cols = list(df.select_dtypes(include=["object"]).columns)

        for col in string_cols:
            col_str = str(col)
            lengths = df[col].dropna().apply(lambda v: len(str(v)))

            if len(lengths) == 0:
                continue

            text_lengths[col_str] = {
                "min": int(lengths.min()),
                "max": int(lengths.max()),
                "mean": round(float(lengths.mean()), 2),
            }

        ctx.metadata["text_lengths"] = text_lengths

        if text_lengths:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"Text length statistics computed for {len(text_lengths)} string column(s)",
                details={"text_lengths": text_lengths},
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No string columns found for text length analysis",
                details={},
            ))

        return findings
