from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import Severity


class FileDimensionsCheck(BaseCheck):
    check_id = "2.4"
    name = "Bestandsdimensies"
    phase = 2
    description = "Report file dimensions (rows and columns)"
    formats = None  # applies to all formats with a dataframe

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if ctx.dataframe is None:
            return []

        ctx.row_count = len(ctx.dataframe)
        ctx.column_count = len(ctx.dataframe.columns)

        return [Finding(
            severity=Severity.INFO,
            check_id=self.check_id,
            description=f"File has {ctx.row_count} rows and {ctx.column_count} columns",
            details={
                "row_count": ctx.row_count,
                "column_count": ctx.column_count,
            },
        )]
