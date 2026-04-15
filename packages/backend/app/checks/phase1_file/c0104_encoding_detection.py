import chardet

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity

# Encodings considered normal (no warning)
NORMAL_ENCODINGS = {"utf-8", "ascii", "latin-1", "iso-8859-1", "windows-1252"}


class EncodingDetectionCheck(BaseCheck):
    check_id = "1.4"
    name = "Encoding detectie"
    phase = 1
    description = "Detect file encoding using chardet"
    formats = [FileFormat.CSV, FileFormat.XML, FileFormat.JSON]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        try:
            with open(ctx.file_path, "rb") as f:
                raw = f.read(100 * 1024)  # First 100KB
        except OSError as e:
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description=f"Could not read file for encoding detection: {e}",
                )
            ]

        result = chardet.detect(raw)
        encoding = (result.get("encoding") or "utf-8").lower()
        confidence = result.get("confidence", 0.0)

        # Normalize encoding names
        if encoding in ("iso-8859-1", "windows-1252"):
            encoding = "latin-1"

        ctx.encoding = encoding

        # Determine severity based on encoding
        normalized = encoding.replace("-", "").replace("_", "")
        is_normal = any(
            normalized == e.replace("-", "").replace("_", "")
            for e in NORMAL_ENCODINGS
        )

        if normalized not in ("utf8", "ascii") and is_normal:
            # Non-UTF-8 but still a known encoding (e.g. latin-1)
            findings.append(
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description=f"Non-UTF-8 encoding detected: {encoding}",
                    details={"encoding": encoding, "confidence": confidence},
                )
            )
        elif not is_normal:
            findings.append(
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description=f"Unusual encoding detected: {encoding}",
                    details={"encoding": encoding, "confidence": confidence},
                )
            )

        findings.append(
            Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"Encoding: {encoding} (confidence: {confidence:.0%})",
                details={"encoding": encoding, "confidence": confidence},
            )
        )

        return findings
