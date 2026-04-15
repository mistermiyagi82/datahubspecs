from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class FormulasInCellsCheck(BaseCheck):
    check_id = "2.11"
    name = "Formules in cellen"
    phase = 2
    description = "Detect formulas in Excel cells"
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

        formula_cells: list[str] = []

        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        formula_cells.append(f"{ws.title}!{cell.coordinate}")

        formula_count = len(formula_cells)
        ctx.metadata["formula_count"] = formula_count

        if formula_cells:
            # Truncate to 50 for reporting
            reported = formula_cells[:50]
            truncated = formula_count > 50

            description = f"Found {formula_count} cell(s) containing formulas"
            if truncated:
                description += f" (showing first 50)"

            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=description,
                details={
                    "formula_count": formula_count,
                    "formula_cells": reported,
                    "truncated": truncated,
                },
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No formulas found in cells",
            ))

        return findings
