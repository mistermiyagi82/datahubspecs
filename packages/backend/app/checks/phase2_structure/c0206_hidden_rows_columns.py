from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class HiddenRowsColumnsCheck(BaseCheck):
    check_id = "2.6"
    name = "Verborgen rijen en kolommen"
    phase = 2
    description = "Detect hidden rows and columns in Excel"
    formats = [FileFormat.EXCEL]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        wb = ctx.metadata.get("workbook_with_formulas")
        if wb is None:
            # Try opening directly
            try:
                import openpyxl
                wb = openpyxl.load_workbook(ctx.file_path, data_only=False)
            except Exception:
                return findings

        hidden_count = 0
        per_sheet: dict[str, dict] = {}

        for ws in wb.worksheets:
            hidden_rows: list[int] = []
            hidden_cols: list[str] = []

            for row_idx, rd in ws.row_dimensions.items():
                if rd.hidden:
                    hidden_rows.append(row_idx)

            for col_letter, cd in ws.column_dimensions.items():
                if cd.hidden:
                    hidden_cols.append(col_letter)

            if hidden_rows or hidden_cols:
                per_sheet[ws.title] = {
                    "hidden_rows": hidden_rows,
                    "hidden_columns": hidden_cols,
                }
                hidden_count += len(hidden_rows) + len(hidden_cols)

        # Store count for check 2.13
        ctx.metadata["hidden_count"] = hidden_count

        if per_sheet:
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=f"Found {hidden_count} hidden row(s)/column(s)",
                details={"per_sheet": per_sheet},
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No hidden rows or columns found",
            ))

        return findings
