from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class ConsistentColumnCountCheck(BaseCheck):
    check_id = "2.2"
    name = "Consistent kolomaantal"
    phase = 2
    description = "Check that all rows have the same number of columns"
    formats = [FileFormat.CSV]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.file_path is None:
            return findings

        delimiter = ctx.delimiter or ","
        encoding = ctx.encoding or "utf-8"

        try:
            with open(ctx.file_path, "r", encoding=encoding, errors="replace") as f:
                lines = f.readlines()
        except Exception:
            return findings

        if not lines:
            return findings

        # Count delimiters in the header line
        header_count = lines[0].count(delimiter)
        deviating_rows: list[int] = []

        for i, line in enumerate(lines[1:], start=2):  # 1-indexed, skip header
            stripped = line.strip()
            if not stripped:
                continue
            line_count = stripped.count(delimiter)
            if line_count != header_count:
                deviating_rows.append(i)

        if deviating_rows:
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=(
                    f"{len(deviating_rows)} row(s) have a different number of "
                    f"columns than the header"
                ),
                details={
                    "expected_delimiters": header_count,
                    "deviating_row_count": len(deviating_rows),
                },
                rows=deviating_rows[:100],  # cap at 100 to avoid huge output
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="All rows have a consistent column count",
            ))

        return findings
