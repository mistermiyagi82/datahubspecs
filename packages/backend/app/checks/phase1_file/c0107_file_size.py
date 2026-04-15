from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import Severity


class FileSizeCheck(BaseCheck):
    check_id = "1.7"
    name = "Bestandsgrootte"
    phase = 1
    description = "Check that file size is within configured limits"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        max_bytes = config.max_file_size_mb * 1024 * 1024

        if ctx.file_size_bytes > max_bytes:
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description=(
                        f"File size ({_format_size(ctx.file_size_bytes)}) exceeds "
                        f"limit ({config.max_file_size_mb} MB)"
                    ),
                    details={
                        "file_size_bytes": ctx.file_size_bytes,
                        "max_size_bytes": max_bytes,
                        "max_size_mb": config.max_file_size_mb,
                    },
                )
            ]

        return [
            Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"File size: {_format_size(ctx.file_size_bytes)}",
                details={
                    "file_size_bytes": ctx.file_size_bytes,
                    "max_size_mb": config.max_file_size_mb,
                },
            )
        ]


def _format_size(size_bytes: int) -> str:
    """Format bytes into human-readable size."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
