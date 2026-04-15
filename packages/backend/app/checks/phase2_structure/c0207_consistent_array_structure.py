from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class ConsistentArrayStructureCheck(BaseCheck):
    check_id = "2.7"
    name = "Consistente arraystructuur"
    phase = 2
    description = "Check that JSON arrays have consistent object keys"
    formats = [FileFormat.JSON]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.raw_json is None:
            return findings

        data = ctx.raw_json

        # If dict with a single key whose value is a list, use that list
        if isinstance(data, dict):
            lists = [v for v in data.values() if isinstance(v, list)]
            if len(lists) == 1:
                data = lists[0]
            else:
                return [Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    description="JSON is not an array of objects, skipping consistency check",
                )]

        if not isinstance(data, list) or not data:
            return [Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="JSON is not a non-empty array, skipping consistency check",
            )]

        # Filter to dicts only
        dicts = [(i, item) for i, item in enumerate(data) if isinstance(item, dict)]
        if not dicts:
            return [Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="JSON array contains no objects",
            )]

        reference_keys = set(dicts[0][1].keys())
        deviations: list[dict] = []

        for idx, item in dicts[1:]:
            item_keys = set(item.keys())
            missing = reference_keys - item_keys
            extra = item_keys - reference_keys

            if missing or extra:
                deviation: dict = {"index": idx}
                if missing:
                    deviation["missing_keys"] = sorted(missing)
                if extra:
                    deviation["extra_keys"] = sorted(extra)
                deviations.append(deviation)

        if deviations:
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=(
                    f"{len(deviations)} object(s) have keys that differ "
                    f"from the first object"
                ),
                details={
                    "reference_keys": sorted(reference_keys),
                    "deviations": deviations[:50],
                },
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="All objects in the JSON array have consistent keys",
            ))

        return findings
