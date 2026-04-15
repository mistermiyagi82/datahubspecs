from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class RepeatedHeaderRowsCheck(BaseCheck):
    check_id = "2.12"
    name = "Herhaalde headerrijen"
    phase = 2
    description = "Detect repeated header rows in data"
    formats = [FileFormat.CSV, FileFormat.EXCEL]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None or ctx.dataframe.empty:
            return findings

        df = ctx.dataframe
        header_values = [str(c) for c in df.columns]

        repeated_rows: list[int] = []
        for idx in range(len(df)):
            row_values = [str(v) for v in df.iloc[idx]]
            if row_values == header_values:
                repeated_rows.append(idx + 2)  # +2: 1-indexed + header row

        if repeated_rows:
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=(
                    f"Header row is repeated at {len(repeated_rows)} position(s) "
                    f"in the data (common in paginated exports)"
                ),
                details={"repeated_at_rows": repeated_rows},
                rows=repeated_rows,
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No repeated header rows found",
            ))

        return findings
