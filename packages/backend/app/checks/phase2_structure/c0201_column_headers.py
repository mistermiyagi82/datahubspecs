import re

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import Severity

AUTO_GENERATED_PATTERNS = [
    re.compile(r"^Unnamed:\s*\d+$", re.IGNORECASE),
    re.compile(r"^Column\s*\d+$", re.IGNORECASE),
    re.compile(r"^col\d+$", re.IGNORECASE),
    re.compile(r"^field\d+$", re.IGNORECASE),
    re.compile(r"^f\d+$", re.IGNORECASE),
    re.compile(r"^\d+$"),
]


class ColumnHeadersCheck(BaseCheck):
    check_id = "2.1"
    name = "Kolomkoppen"
    phase = 2
    description = "Check that column headers exist and are meaningful"
    formats = None  # applies to all formats with a dataframe

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        columns = list(ctx.dataframe.columns)

        # Check for empty/whitespace-only column names
        empty_cols = []
        for i, col in enumerate(columns):
            col_str = str(col).strip()
            if col_str == "" or col_str == "nan":
                empty_cols.append(i)

        if empty_cols:
            findings.append(Finding(
                severity=Severity.ERROR,
                check_id=self.check_id,
                description=f"Empty or whitespace-only column names at positions: {empty_cols}",
                details={"empty_column_positions": empty_cols},
            ))

        # Check for duplicate column names
        seen: dict[str, list[int]] = {}
        for i, col in enumerate(columns):
            key = str(col)
            seen.setdefault(key, []).append(i)

        duplicates = {k: v for k, v in seen.items() if len(v) > 1}
        if duplicates:
            findings.append(Finding(
                severity=Severity.ERROR,
                check_id=self.check_id,
                description=f"Duplicate column names found: {list(duplicates.keys())}",
                details={"duplicates": {k: v for k, v in duplicates.items()}},
            ))

        # Check for auto-generated headers
        auto_generated = []
        for col in columns:
            col_str = str(col)
            if any(p.match(col_str) for p in AUTO_GENERATED_PATTERNS):
                auto_generated.append(col_str)

        if auto_generated:
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=f"Possibly auto-generated column headers detected: {auto_generated}",
                details={"auto_generated_headers": auto_generated},
            ))

        # Set context fields
        ctx.column_names = [str(c) for c in columns]
        ctx.column_count = len(columns)

        if not findings:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"All {len(columns)} column headers are valid",
                details={"column_names": ctx.column_names},
            ))

        return findings
