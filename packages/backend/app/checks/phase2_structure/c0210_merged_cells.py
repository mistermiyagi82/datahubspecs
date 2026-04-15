from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class MergedCellsCheck(BaseCheck):
    check_id = "2.10"
    name = "Samengevoegde cellen"
    phase = 2
    description = "Detect merged cells in Excel"
    formats = [FileFormat.EXCEL]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        wb = ctx.metadata.get("workbook_with_formulas")
        if wb is None:
            try:
                import openpyxl
                wb = openpyxl.load_workbook(ctx.file_path, data_only=False)
            except Exception:
                return findings

        merged_count = 0
        per_sheet: dict[str, list[str]] = {}

        for ws in wb.worksheets:
            ranges = [str(r) for r in ws.merged_cells.ranges]
            if ranges:
                per_sheet[ws.title] = ranges
                merged_count += len(ranges)

        # Store count for check 2.13
        ctx.metadata["merged_count"] = merged_count

        if per_sheet:
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=f"Found {merged_count} merged cell range(s)",
                details={"per_sheet": per_sheet},
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No merged cells found",
            ))

        return findings
