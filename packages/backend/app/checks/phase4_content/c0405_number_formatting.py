import re
import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity

# Patterns for detecting decimal notation style in string representations of numbers
_DOT_DECIMAL = re.compile(r"^\-?\d{1,3}(,\d{3})*\.\d+$")   # 1,234.56
_COMMA_DECIMAL = re.compile(r"^\-?\d{1,3}(\.\d{3})*,\d+$")  # 1.234,56


def _classify_notation(value: str) -> str | None:
    """Returns 'dot', 'comma', or None if unclassified."""
    v = value.strip()
    if _DOT_DECIMAL.match(v):
        return "dot"
    if _COMMA_DECIMAL.match(v):
        return "comma"
    return None


class NumberFormattingCheck(BaseCheck):
    check_id = "4.5"
    name = "Getalopmaak"
    phase = 4
    description = "Detect mixed decimal notation (comma vs dot) in numeric columns"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe

        # Identify candidate columns: numeric by type or by config
        numeric_types = {"integer", "float"}
        candidate_cols = [
            col for col in df.columns
            if ctx.column_types.get(str(col)) in numeric_types
               or str(col) in config.amount_columns
        ]

        # If no type info, scan all object/string columns
        if not candidate_cols and not ctx.column_types:
            candidate_cols = list(df.select_dtypes(include=["object"]).columns)

        for col in candidate_cols:
            col_str = str(col)
            str_values = df[col].dropna().apply(lambda v: str(v))
            notations = str_values.apply(_classify_notation)
            classified = notations.dropna()

            if len(classified) == 0:
                continue

            dot_count = int((classified == "dot").sum())
            comma_count = int((classified == "comma").sum())

            if dot_count > 0 and comma_count > 0:
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col_str,
                    description=f"Column '{col_str}' has mixed decimal notation: {dot_count} dot-decimal and {comma_count} comma-decimal values",
                    details={"column": col_str, "dot_decimal_count": dot_count, "comma_decimal_count": comma_count},
                ))

        if not findings:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No mixed decimal notation detected in numeric columns",
                details={},
            ))

        return findings
