import pandas as pd

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class SheetsValidatedCheck(BaseCheck):
    check_id = "2.5"
    name = "Tabbladen gevalideerd"
    phase = 2
    description = "Validate Excel has sheets and they are accessible"
    formats = [FileFormat.EXCEL]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if not ctx.sheets:
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description="Workbook has no data sheets",
            ))
            return findings

        sheet_names = list(ctx.sheets.keys())
        non_empty_sheets: list[str] = []
        empty_sheets: list[str] = []

        for name, df in ctx.sheets.items():
            if df is not None and len(df) > 0 and not df.empty:
                non_empty_sheets.append(name)
            else:
                empty_sheets.append(name)

        details: dict = {
            "total_sheets": len(sheet_names),
            "sheet_names": sheet_names,
            "non_empty_sheets": non_empty_sheets,
            "empty_sheets": empty_sheets,
        }

        findings.append(Finding(
            severity=Severity.INFO,
            check_id=self.check_id,
            description=(
                f"Workbook has {len(sheet_names)} sheet(s): "
                f"{len(non_empty_sheets)} with data, "
                f"{len(empty_sheets)} empty"
            ),
            details=details,
        ))

        return findings
