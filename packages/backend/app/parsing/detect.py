from pathlib import Path

from app.models.enums import FileFormat


_EXTENSION_MAP: dict[str, FileFormat] = {
    ".csv": FileFormat.CSV,
    ".xlsx": FileFormat.EXCEL,
    ".xls": FileFormat.EXCEL,
    ".json": FileFormat.JSON,
    ".xml": FileFormat.XML,
    ".txt": FileFormat.CSV,  # treat .txt as CSV by default
}


def detect_format(file_path: Path, original_filename: str) -> FileFormat:
    """Detect file format using magic bytes first, then file extension.

    Magic byte checks:
    - xlsx: PK zip header (0x504B0304)
    - xml:  starts with ``<?xml``
    - json: starts with ``{`` or ``[`` (after stripping whitespace)

    Falls back to extension mapping for .csv, .xlsx, .xls, .json, .xml, .txt.
    Returns FileFormat.UNKNOWN if nothing matches.
    """
    # Read first bytes for magic-byte detection
    try:
        header = file_path.read_bytes()[:8192]
    except OSError:
        header = b""

    # Check magic bytes
    if header[:4] == b"PK\x03\x04":
        return FileFormat.EXCEL

    stripped = header.lstrip()
    if stripped[:5] == b"<?xml":
        return FileFormat.XML

    if stripped and stripped[0:1] in (b"{", b"["):
        return FileFormat.JSON

    # Fall back to extension
    ext = Path(original_filename).suffix.lower()
    return _EXTENSION_MAP.get(ext, FileFormat.UNKNOWN)
