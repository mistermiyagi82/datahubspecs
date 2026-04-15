from pathlib import Path

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity

# Extension-to-format mapping
EXTENSION_MAP: dict[str, FileFormat] = {
    ".csv": FileFormat.CSV,
    ".xlsx": FileFormat.EXCEL,
    ".xls": FileFormat.EXCEL,
    ".json": FileFormat.JSON,
    ".jsonl": FileFormat.JSON,
    ".xml": FileFormat.XML,
}


def _detect_format_by_magic(file_path: Path) -> FileFormat | None:
    """Attempt format detection via magic bytes."""
    try:
        import filetype

        kind = filetype.guess(str(file_path))
        if kind is not None:
            mime = kind.mime
            if mime in (
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "application/vnd.ms-excel",
            ):
                return FileFormat.EXCEL
            if mime == "application/xml" or mime == "text/xml":
                return FileFormat.XML
            if mime == "application/json":
                return FileFormat.JSON
    except ImportError:
        pass
    except Exception:
        pass
    return None


def _detect_format_by_extension(original_filename: str) -> FileFormat:
    """Detect format from file extension."""
    ext = Path(original_filename).suffix.lower()
    return EXTENSION_MAP.get(ext, FileFormat.UNKNOWN)


def detect_format(file_path: Path, original_filename: str) -> FileFormat:
    """Detect file format using magic bytes first, then extension fallback."""
    magic_result = _detect_format_by_magic(file_path)
    if magic_result is not None:
        return magic_result
    return _detect_format_by_extension(original_filename)


class FormatRecognitionCheck(BaseCheck):
    check_id = "1.2"
    name = "Formaat herkenning"
    phase = 1
    description = "Detect file format using magic bytes and file extension"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        detected = detect_format(ctx.file_path, ctx.original_filename)
        ctx.format = detected

        if detected == FileFormat.UNKNOWN:
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description="Could not determine file format",
                    details={
                        "extension": Path(ctx.original_filename).suffix.lower(),
                    },
                )
            ]

        return [
            Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"Detected format: {detected.value}",
                details={
                    "format": detected.value,
                    "extension": Path(ctx.original_filename).suffix.lower(),
                },
            )
        ]
