from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class ManualEditingSignsCheck(BaseCheck):
    check_id = "2.13"
    name = "Handmatige bewerkingssporen"
    phase = 2
    description = "Detect signs of manual editing in Excel files"
    formats = [FileFormat.EXCEL]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        signals: list[str] = []

        formula_count = ctx.metadata.get("formula_count", 0)
        hidden_count = ctx.metadata.get("hidden_count", 0)
        merged_count = ctx.metadata.get("merged_count", 0)

        if formula_count > 0:
            signals.append(f"{formula_count} formula(s)")
        if hidden_count > 0:
            signals.append(f"{hidden_count} hidden row(s)/column(s)")
        if merged_count > 0:
            signals.append(f"{merged_count} merged cell range(s)")

        if len(signals) >= 2:
            return [Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=(
                    f"Detected {len(signals)} signs of manual editing: "
                    + ", ".join(signals)
                ),
                details={
                    "signal_count": len(signals),
                    "signals": signals,
                    "formula_count": formula_count,
                    "hidden_count": hidden_count,
                    "merged_count": merged_count,
                },
            )]
        else:
            return [Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=(
                    f"Few signs of manual editing detected "
                    f"({len(signals)} signal(s))"
                ),
                details={
                    "signal_count": len(signals),
                    "signals": signals,
                },
            )]
