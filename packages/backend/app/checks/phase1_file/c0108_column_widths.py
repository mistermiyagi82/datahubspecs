from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class ColumnWidthsCheck(BaseCheck):
    check_id = "1.8"
    name = "Kolombreedtes"
    phase = 1
    description = "Check consistent column widths for fixed-width format"
    formats = [FileFormat.FIXED_WIDTH]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        encoding = ctx.encoding or "utf-8"

        try:
            with open(ctx.file_path, "r", encoding=encoding, errors="replace") as f:
                lines = f.readlines()
        except OSError as e:
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description=f"Could not read file: {e}",
                )
            ]

        if not lines:
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description="No lines found in file",
                )
            ]

        # Check that all non-empty lines have the same length
        lengths = [len(line.rstrip("\n\r")) for line in lines if line.strip()]
        if not lengths:
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description="No non-empty lines found",
                )
            ]

        unique_lengths = set(lengths)
        if len(unique_lengths) == 1:
            return [
                Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    description=f"All rows have consistent width: {lengths[0]} characters",
                    details={"width": lengths[0], "row_count": len(lengths)},
                )
            ]

        return [
            Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=(
                    f"Inconsistent row widths detected: "
                    f"{len(unique_lengths)} different widths found"
                ),
                details={
                    "unique_widths": sorted(unique_lengths),
                    "row_count": len(lengths),
                },
            )
        ]
