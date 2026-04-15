from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from app.models.file_context import FileContext
from app.models.finding import Finding


class QualityScoreCheck(BaseCheck):
    check_id = "7.5"
    name = "Datakwaliteitsscore"
    phase = 7
    description = "Berekent een totaalscore (0-100) op basis van bevindingen uit eerdere fasen"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        all_findings = ctx.metadata.get("all_findings", [])
        errors = warnings = 0
        for f in all_findings:
            sev = f.get("severity") if isinstance(f, dict) else getattr(f, "severity", None)
            if sev in ("ERROR", Severity.ERROR):
                errors += 1
            elif sev in ("WARNING", Severity.WARNING):
                warnings += 1
        score = max(0, 100 - errors * 20 - warnings * 5)
        ctx.metadata["quality_score"] = score
        return [Finding(severity=Severity.INFO, check_id=self.check_id,
            description=f"Datakwaliteitsscore: {score}/100",
            details={"score": score, "errors": errors, "warnings": warnings,
                     "deductions": errors * 20 + warnings * 5})]
