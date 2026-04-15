from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class RootTypeCheck(BaseCheck):
    check_id = "1.10"
    name = "Root-type herkenning"
    phase = 1
    description = "Check JSON root type (array or object)"
    formats = [FileFormat.JSON]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        raw = ctx.raw_json
        if raw is None:
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description="No parsed JSON data available (parsing may have failed)",
                )
            ]

        if isinstance(raw, list):
            root_type = "array"
        elif isinstance(raw, dict):
            root_type = "object"
        else:
            root_type = type(raw).__name__
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description=f"JSON root is a primitive type: {root_type}",
                    details={"root_type": root_type},
                )
            ]

        ctx.metadata["json_root_type"] = root_type

        return [
            Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"JSON root type: {root_type}",
                details={"root_type": root_type},
            )
        ]
