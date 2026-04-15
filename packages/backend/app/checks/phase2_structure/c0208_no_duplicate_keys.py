import json

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class NoDuplicateKeysCheck(BaseCheck):
    check_id = "2.8"
    name = "Geen dubbele sleutels"
    phase = 2
    description = "Check for duplicate keys in JSON objects"
    formats = [FileFormat.JSON]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        duplicate_keys: list[str] = []

        def detect_duplicates(pairs: list[tuple[str, object]]) -> dict:
            seen: dict[str, int] = {}
            result = {}
            for key, value in pairs:
                if key in seen:
                    seen[key] += 1
                    if seen[key] == 2:  # only report on first duplicate
                        duplicate_keys.append(key)
                else:
                    seen[key] = 1
                result[key] = value
            return result

        encoding = ctx.encoding or "utf-8"
        try:
            with open(ctx.file_path, "r", encoding=encoding, errors="replace") as f:
                raw = f.read()
            json.loads(raw, object_pairs_hook=detect_duplicates)
        except (json.JSONDecodeError, OSError):
            return findings

        if duplicate_keys:
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=f"Found {len(duplicate_keys)} duplicate key(s) in JSON",
                details={"duplicate_keys": duplicate_keys[:50]},
            ))
        else:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No duplicate keys found in JSON",
            ))

        return findings
