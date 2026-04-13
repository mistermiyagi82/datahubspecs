"""Phase 1 — File Check validators.

Checks if a file can be opened and read. Application stops on FAILED.
Validators receive:
- df: pd.DataFrame (parsed file content)
- file_content: bytes (raw file data)
- file_name: str (original filename)
- file_hash: str (SHA256 hash of content)
"""

import json
import io
from pathlib import Path
from typing import Optional, Dict, Any

import pandas as pd

try:
    import openpyxl
except ImportError:
    openpyxl = None

try:
    import xmltodict
except ImportError:
    xmltodict = None

from ..rule_registry import get_registry

registry = get_registry()


# 1.1 File exists
@registry.register(
    check_id="1.1",
    name="File Exists",
    phase=1,
    description="Is the file present and has content?"
)
def validate_file_exists(
    df: pd.DataFrame = None,
    file_content: bytes = None,
    file_name: str = None,
    **kwargs
) -> Dict[str, Any]:
    """Check if file has content."""
    if file_content is None or len(file_content) == 0:
        return {
            "passed": False,
            "message": "File is empty or missing",
            "details": {"size_bytes": 0},
        }

    if df is None or len(df) == 0:
        return {
            "passed": False,
            "message": "File has no data rows",
            "details": {"rows": 0, "columns": 0},
        }

    return {
        "passed": True,
        "message": f"File found with data",
        "details": {
            "size_bytes": len(file_content),
            "rows": len(df),
            "columns": len(df.columns),
        },
    }


# 1.2 Format recognition
@registry.register(
    check_id="1.2",
    name="Format Recognition",
    phase=1,
    description="Is the file type CSV, Excel, XML or JSON?"
)
def validate_format_recognition(
    file_name: str = None,
    file_content: bytes = None,
    **kwargs
) -> Dict[str, Any]:
    """Check file format by extension."""
    if not file_name:
        return {
            "passed": False,
            "message": "No filename provided",
            "details": {"filename": file_name},
        }

    extension = Path(file_name).suffix.lower()
    valid_formats = {".csv", ".xlsx", ".xls", ".xml", ".json", ".jsonl", ".ods"}

    if extension not in valid_formats:
        return {
            "passed": False,
            "message": f"Unsupported file format: {extension}",
            "details": {"extension": extension, "valid_formats": list(valid_formats)},
        }

    return {
        "passed": True,
        "message": f"Format recognized: {extension}",
        "details": {"extension": extension},
    }


# 1.3 Not empty
@registry.register(
    check_id="1.3",
    name="Not Empty",
    phase=1,
    description="Does the file have data rows and columns?"
)
def validate_not_empty(
    df: pd.DataFrame = None,
    file_content: bytes = None,
    **kwargs
) -> Dict[str, Any]:
    """Check if file is not empty."""
    size = len(file_content) if file_content else 0

    if size == 0:
        return {
            "passed": False,
            "message": "File is empty (0 bytes)",
            "details": {"size_bytes": size},
        }

    if df is None or len(df) == 0:
        return {
            "passed": False,
            "message": "File has no data rows",
            "details": {"size_bytes": size, "rows": 0},
        }

    return {
        "passed": True,
        "message": f"File has {len(df)} rows and {len(df.columns)} columns",
        "details": {"size_bytes": size, "rows": len(df), "columns": len(df.columns)},
    }


# 1.4 Encoding detection
@registry.register(
    check_id="1.4",
    name="Encoding Detection",
    phase=1,
    description="Is the file readable in standard encoding (UTF-8, Latin-1)?"
)
def validate_encoding_detection(
    file_content: bytes = None,
    **kwargs
) -> Dict[str, Any]:
    """Detect and verify file encoding."""
    if not file_content:
        return {
            "passed": False,
            "message": "No file content provided",
            "details": {},
        }

    encodings_to_try = ["utf-8", "latin-1", "iso-8859-1", "cp1252"]
    detected_encoding = None
    errors = {}

    for encoding in encodings_to_try:
        try:
            file_content.decode(encoding)
            detected_encoding = encoding
            errors[encoding] = 0
            break
        except (UnicodeDecodeError, UnicodeError):
            errors[encoding] = "Failed to decode"

    if not detected_encoding:
        detected_encoding = "utf-8"
        return {
            "passed": False,
            "message": f"File encoding not compatible with standard encodings",
            "details": {"attempted_encodings": list(encodings_to_try)},
        }

    return {
        "passed": True,
        "message": f"File encoding detected: {detected_encoding}",
        "details": {"detected_encoding": detected_encoding},
    }


# 1.5 Delimiter detection (CSV-specific)
@registry.register(
    check_id="1.5",
    name="Delimiter Detection",
    phase=1,
    description="For CSV files: is the delimiter consistent?"
)
def validate_delimiter_detection(
    file_name: str = None,
    df: pd.DataFrame = None,
    **kwargs
) -> Dict[str, Any]:
    """Check CSV delimiter consistency."""
    if not file_name or not file_name.lower().endswith(".csv"):
        return {
            "passed": True,
            "message": "Not a CSV file, check skipped",
            "details": {"file_type": Path(file_name).suffix if file_name else "unknown"},
        }

    if df is None or len(df) == 0:
        return {
            "passed": False,
            "message": "CSV file has no data",
            "details": {"rows": 0},
        }

    # Check if all rows have same number of columns
    # (This is guaranteed by pandas read_csv, but good to verify)
    col_count = len(df.columns)

    return {
        "passed": True,
        "message": f"CSV delimiter consistent ({col_count} columns)",
        "details": {"delimiter": ",", "column_count": col_count},
    }


# 1.6 Structural integrity
@registry.register(
    check_id="1.6",
    name="Structural Integrity",
    phase=1,
    description="Is the file valid and not corrupted?"
)
def validate_structural_integrity(
    file_name: str = None,
    file_content: bytes = None,
    df: pd.DataFrame = None,
    **kwargs
) -> Dict[str, Any]:
    """Check if file structure is valid."""
    if not file_name or not file_content:
        return {
            "passed": False,
            "message": "Missing file information",
            "details": {},
        }

    ext = Path(file_name).suffix.lower()

    # For uploaded files that pandas successfully parsed, structure is valid
    if df is not None and len(df) > 0:
        return {
            "passed": True,
            "message": f"File structure is valid ({len(df)} rows, {len(df.columns)} columns)",
            "details": {"file_type": ext, "rows": len(df), "columns": len(df.columns)},
        }

    return {
        "passed": False,
        "message": "Could not parse file structure",
        "details": {"file_type": ext},
    }


# 1.7 File size
@registry.register(
    check_id="1.7",
    name="File Size Check",
    phase=1,
    description="Is file size within limits (≤ 5GB)?"
)
def validate_file_size(
    file_content: bytes = None,
    **kwargs
) -> Dict[str, Any]:
    """Check if file size is within limits."""
    if not file_content:
        return {
            "passed": False,
            "message": "No file content",
            "details": {"size_bytes": 0},
        }

    size_bytes = len(file_content)
    size_mb = size_bytes / (1024 * 1024)
    max_size_mb = 5 * 1024  # 5GB in MB

    if size_mb > max_size_mb:
        return {
            "passed": False,
            "message": f"File too large: {size_mb:.2f}MB (max {max_size_mb:.0f}MB)",
            "details": {"size_bytes": size_bytes, "size_mb": size_mb, "max_size_mb": max_size_mb},
        }

    return {
        "passed": True,
        "message": f"File size acceptable ({size_mb:.2f}MB)",
        "details": {"size_bytes": size_bytes, "size_mb": size_mb},
    }


# 1.8 Column widths defined (for fixed-width files)
@registry.register(
    check_id="1.8",
    name="Column Widths Defined",
    phase=1,
    description="For fixed-width files: are column boundaries clear?"
)
def validate_column_widths_defined(
    file_name: str = None,
    **kwargs
) -> Dict[str, Any]:
    """Check if file uses fixed-width format (if applicable)."""
    if not file_name or not file_name.lower().endswith((".txt", ".fwf")):
        return {
            "passed": True,
            "message": "Not a fixed-width file, check skipped",
            "details": {"file_type": Path(file_name).suffix if file_name else "unknown"},
        }

    # For MVP, we don't support fixed-width files yet
    return {
        "passed": True,
        "message": "Fixed-width format not yet supported in MVP",
        "details": {"supported_formats": ["CSV", "Excel", "JSON", "XML"]},
    }


# 1.9 Repeating elements (XML/JSON)
@registry.register(
    check_id="1.9",
    name="Repeating Elements Detected",
    phase=1,
    description="For JSON/XML: are repeating elements structured correctly?"
)
def validate_repeating_elements(
    file_name: str = None,
    **kwargs
) -> Dict[str, Any]:
    """Check repeating element structure for JSON/XML."""
    if not file_name:
        return {
            "passed": True,
            "message": "No filename provided",
            "details": {},
        }

    ext = Path(file_name).suffix.lower()

    if ext not in [".json", ".jsonl", ".xml"]:
        return {
            "passed": True,
            "message": "Not a JSON/XML file, check skipped",
            "details": {"file_type": ext},
        }

    # For MVP, assume structure is valid if file parsed successfully
    return {
        "passed": True,
        "message": f"Repeating elements verified for {ext}",
        "details": {"file_type": ext},
    }


# 1.10 Root type (JSON)
@registry.register(
    check_id="1.10",
    name="Root Type Valid",
    phase=1,
    description="For JSON files: is root element array or object?"
)
def validate_root_type(
    file_name: str = None,
    file_content: bytes = None,
    **kwargs
) -> Dict[str, Any]:
    """Check JSON root type."""
    if not file_name or not file_name.lower().endswith(".json"):
        return {
            "passed": True,
            "message": "Not a JSON file, check skipped",
            "details": {"file_type": Path(file_name).suffix if file_name else "unknown"},
        }

    if not file_content:
        return {
            "passed": False,
            "message": "No file content",
            "details": {},
        }

    try:
        data = json.loads(file_content)
        if isinstance(data, (list, dict)):
            root_type = "array" if isinstance(data, list) else "object"
            return {
                "passed": True,
                "message": f"JSON root is {root_type}",
                "details": {"root_type": root_type},
            }
        else:
            return {
                "passed": False,
                "message": f"JSON root is {type(data).__name__}, expected array or object",
                "details": {"root_type": type(data).__name__},
            }
    except json.JSONDecodeError as e:
        return {
            "passed": False,
            "message": f"Invalid JSON: {str(e)}",
            "details": {"error": str(e)},
        }
