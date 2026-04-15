from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import Severity


class FileExistsCheck(BaseCheck):
    check_id = "1.1"
    name = "Bestand aanwezig"
    phase = 1
    description = "Verify that the file exists and is readable"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if not ctx.file_path.exists():
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description=f"File does not exist: {ctx.file_path}",
                )
            ]

        if not ctx.file_path.is_file():
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description=f"Path is not a file: {ctx.file_path}",
                )
            ]

        return [
            Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"File exists: {ctx.file_path.name}",
            )
        ]
