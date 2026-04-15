import pandas as pd

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import Severity


class EmptyRowsColumnsCheck(BaseCheck):
    check_id = "2.3"
    name = "Lege rijen en kolommen"
    phase = 2
    description = "Detect and report fully empty rows and columns"
    formats = None  # applies to all formats with a dataframe

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe

        # Detect empty rows: all values are empty string, NaN, or None
        def is_empty_value(v: object) -> bool:
            if v is None:
                return True
            if isinstance(v, float) and pd.isna(v):
                return True
            if isinstance(v, str) and v.strip() == "":
                return True
            return False

        empty_row_indices: list[int] = []
        for idx in range(len(df)):
            row = df.iloc[idx]
            if all(is_empty_value(v) for v in row):
                empty_row_indices.append(idx + 1)  # 1-indexed

        # Detect empty columns
        empty_columns: list[str] = []
        for col in df.columns:
            if all(is_empty_value(v) for v in df[col]):
                empty_columns.append(str(col))

        if empty_row_indices or empty_columns:
            details: dict = {}
            description_parts = []

            if empty_row_indices:
                details["empty_rows"] = empty_row_indices[:100]
                details["empty_row_count"] = len(empty_row_indices)
                description_parts.append(f"{len(empty_row_indices)} empty row(s)")

            if empty_columns:
                details["empty_columns"] = empty_columns
                description_parts.append(
                    f"{len(empty_columns)} empty column(s): {empty_columns}"
                )

            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description="Found " + " and ".join(description_parts),
                details=details,
                rows=empty_row_indices[:100],
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No fully empty rows or columns found",
            ))

        return findings
