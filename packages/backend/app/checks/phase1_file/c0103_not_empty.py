from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import Severity


class NotEmptyCheck(BaseCheck):
    check_id = "1.3"
    name = "Niet leeg"
    phase = 1
    description = "Verify that the file is not empty"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if ctx.file_size_bytes == 0:
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description="File is empty (0 bytes)",
                )
            ]

        # Check if file is only whitespace
        try:
            with open(ctx.file_path, "rb") as f:
                first_kb = f.read(1024)
            if first_kb.strip() == b"":
                return [
                    Finding(
                        severity=Severity.ERROR,
                        check_id=self.check_id,
                        description="File contains only whitespace",
                    )
                ]
        except OSError:
            pass  # If we can't read, other checks will catch it

        return [
            Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"File has content ({ctx.file_size_bytes} bytes)",
                details={"size_bytes": ctx.file_size_bytes},
            )
        ]
