import csv
import io

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity

CANDIDATE_DELIMITERS = [";", ",", "\t", "|"]


class DelimiterDetectionCheck(BaseCheck):
    check_id = "1.5"
    name = "Scheidingsteken detectie"
    phase = 1
    description = "Detect CSV delimiter"
    formats = [FileFormat.CSV]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        encoding = ctx.encoding or "utf-8"

        try:
            with open(ctx.file_path, "r", encoding=encoding, errors="replace") as f:
                sample_lines = []
                for i, line in enumerate(f):
                    if i >= 20:
                        break
                    sample_lines.append(line)
        except OSError as e:
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description=f"Could not read file for delimiter detection: {e}",
                )
            ]

        if not sample_lines:
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description="No lines found for delimiter detection",
                )
            ]

        sample = "".join(sample_lines)

        # Try csv.Sniffer first
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=";,\t|")
            ctx.delimiter = dialect.delimiter
            return [
                Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    description=f"Detected delimiter: {_format_delimiter(ctx.delimiter)}",
                    details={"delimiter": ctx.delimiter},
                )
            ]
        except csv.Error:
            pass

        # Fallback: count occurrences of candidate delimiters per line
        best_delimiter = None
        best_consistency = -1.0

        for delim in CANDIDATE_DELIMITERS:
            counts = [line.count(delim) for line in sample_lines if line.strip()]
            if not counts or max(counts) == 0:
                continue
            # Consistency = how stable the count is across lines
            avg = sum(counts) / len(counts)
            if avg == 0:
                continue
            variance = sum((c - avg) ** 2 for c in counts) / len(counts)
            consistency = avg / (1 + variance)
            if consistency > best_consistency:
                best_consistency = consistency
                best_delimiter = delim

        if best_delimiter is not None:
            ctx.delimiter = best_delimiter
            return [
                Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    description=f"Detected delimiter: {_format_delimiter(ctx.delimiter)}",
                    details={"delimiter": ctx.delimiter, "method": "frequency_analysis"},
                )
            ]

        # Could not detect
        ctx.delimiter = ","  # Default fallback
        return [
            Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description="Could not reliably detect delimiter, defaulting to comma",
                details={"delimiter": ","},
            )
        ]


def _format_delimiter(delim: str) -> str:
    """Human-readable delimiter name."""
    names = {";": "semicolon (;)", ",": "comma (,)", "\t": "tab", "|": "pipe (|)"}
    return names.get(delim, repr(delim))
