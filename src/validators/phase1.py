"""Phase 1 — File Check validators.

Checks if a file can be opened and read. Application stops on FAILED.
"""

import os
import json
import csv
from pathlib import Path
from typing import Optional, Dict, Any, Union

try:
    import openpyxl
except ImportError:
    openpyxl = None

try:
    import xmltodict
except ImportError:
    xmltodict = None

try:
    import magic
except ImportError:
    magic = None

from src.rule_registry import get_registry

registry = get_registry()


# 1.1 File exists
@registry.register(
    check_id="1.1",
    name="File Exists",
    phase=1,
    description="Is the specified path present and accessible?"
)
def validate_file_exists(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Check if file exists and is accessible."""
    file_path = Path(file_path)
    exists = file_path.exists()
    is_file = file_path.is_file()
    is_readable = os.access(file_path, os.R_OK) if exists else False

    if not exists or not is_file:
        return {
            "passed": False,
            "message": f"File not found or is not a file: {file_path}",
            "details": {"path": str(file_path)},
        }

    if not is_readable:
        return {
            "passed": False,
            "message": f"File exists but is not readable: {file_path}",
            "details": {"path": str(file_path)},
        }

    return {
        "passed": True,
        "message": f"File found and is accessible: {file_path}",
        "details": {"path": str(file_path), "size_bytes": file_path.stat().st_size},
    }


# 1.2 Format recognition
@registry.register(
    check_id="1.2",
    name="Format Recognition",
    phase=1,
    description="Is the file type CSV, Excel, XML or JSON?"
)
def validate_format_recognition(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Check file format by extension and magic bytes."""
    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    valid_formats = {".csv", ".xlsx", ".xls", ".xml", ".json", ".jsonl", ".ods", ".yaml", ".yml"}

    if extension not in valid_formats:
        return {
            "passed": False,
            "message": f"Unsupported file format: {extension}. Supported: {sorted(valid_formats)}",
            "details": {"extension": extension},
        }

    # Try magic bytes detection if available
    detected_mime = None
    if magic:
        try:
            detected_mime = magic.from_file(str(file_path), mime=True)
        except Exception:
            pass

    return {
        "passed": True,
        "message": f"Format recognized: {extension}",
        "details": {"extension": extension, "mime_type": detected_mime},
    }


# 1.3 Not empty
@registry.register(
    check_id="1.3",
    name="Not Empty",
    phase=1,
    description="Does the file have more than 0 bytes? Are there rows present?"
)
def validate_not_empty(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Check if file is not empty."""
    file_path = Path(file_path)
    size = file_path.stat().st_size

    if size == 0:
        return {
            "passed": False,
            "message": "File is empty (0 bytes)",
            "details": {"size_bytes": size},
        }

    return {
        "passed": True,
        "message": f"File is not empty ({size} bytes)",
        "details": {"size_bytes": size},
    }


# 1.4 Encoding detection
@registry.register(
    check_id="1.4",
    name="Encoding Detection",
    phase=1,
    description="Which character set (UTF-8, Latin-1)? Are there unreadable characters?"
)
def validate_encoding_detection(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Detect file encoding and check for encoding errors."""
    file_path = Path(file_path)
    encodings_to_try = ["utf-8", "latin-1", "iso-8859-1", "cp1252"]
    detected_encoding = None
    errors_found = {}

    for encoding in encodings_to_try:
        try:
            with open(file_path, "r", encoding=encoding) as f:
                errors = []
                for line_num, line in enumerate(f, 1):
                    try:
                        line.encode(encoding).decode(encoding)
                    except (UnicodeEncodeError, UnicodeDecodeError):
                        errors.append(line_num)
                        if len(errors) >= 10:
                            break
                errors_found[encoding] = errors

                if not errors:
                    detected_encoding = encoding
                    break
        except Exception:
            pass

    if detected_encoding is None:
        detected_encoding = "utf-8"

    has_errors = bool(errors_found.get(detected_encoding))

    if has_errors:
        error_rows = errors_found[detected_encoding][:5]
        return {
            "passed": False,
            "message": f"{detected_encoding}: {len(errors_found[detected_encoding])} encoding errors detected (first rows: {error_rows})",
            "details": {
                "detected_encoding": detected_encoding,
                "error_count": len(errors_found[detected_encoding]),
                "error_rows": error_rows,
            },
        }

    return {
        "passed": True,
        "message": f"Encoding detected: {detected_encoding}",
        "details": {"detected_encoding": detected_encoding, "error_count": 0},
    }


# 1.5 Delimiter detection
@registry.register(
    check_id="1.5",
    name="Delimiter Detection",
    phase=1,
    description="Which separator (,;tab)? Is it consistent?"
)
def validate_delimiter_detection(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Detect CSV delimiter and check consistency."""
    file_path = Path(file_path)

    # Only applies to CSV files
    if file_path.suffix.lower() != ".csv":
        return {
            "passed": True,
            "message": "Not a CSV file, delimiter detection skipped",
            "details": {"file_type": file_path.suffix},
        }

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            sample = f.read(4096)

        sniffer = csv.Sniffer()
        delimiter = sniffer.sniff(sample).delimiter

        # Check consistency
        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f, delimiter=delimiter)
            headers = next(reader)
            col_count = len(headers)
            inconsistent_rows = []

            for row_num, row in enumerate(reader, 2):
                if len(row) != col_count:
                    inconsistent_rows.append(row_num)
                    if len(inconsistent_rows) >= 5:
                        break

        if inconsistent_rows:
            return {
                "passed": False,
                "message": f"Delimiter '{delimiter}' detected but inconsistent at rows: {inconsistent_rows}",
                "details": {
                    "delimiter": delimiter,
                    "inconsistent_rows": inconsistent_rows,
                    "expected_columns": col_count,
                },
            }

        return {
            "passed": True,
            "message": f"Delimiter '{delimiter}' consistent across all rows",
            "details": {"delimiter": delimiter, "column_count": col_count},
        }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not detect delimiter: {str(e)}",
            "details": {"error": str(e)},
        }


# 1.6 Structural integrity
@registry.register(
    check_id="1.6",
    name="Structural Integrity",
    phase=1,
    description="Is the file undamaged (corrupt Excel, invalid JSON, malformed XML)?"
)
def validate_structural_integrity(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Check if file structure is valid."""
    file_path = Path(file_path)
    ext = file_path.suffix.lower()

    try:
        if ext in [".xlsx", ".xls"]:
            if openpyxl:
                openpyxl.load_workbook(file_path, data_only=True)
            else:
                return {
                    "passed": True,
                    "message": "Excel parsing skipped (openpyxl not installed)",
                    "details": {"file_type": ext},
                }

        elif ext in [".json", ".jsonl"]:
            with open(file_path, "r", encoding="utf-8") as f:
                if ext == ".json":
                    json.load(f)
                else:
                    for line in f:
                        if line.strip():
                            json.loads(line)

        elif ext == ".xml":
            if xmltodict:
                with open(file_path, "r", encoding="utf-8") as f:
                    xmltodict.parse(f.read())
            else:
                return {
                    "passed": True,
                    "message": "XML parsing skipped (xmltodict not installed)",
                    "details": {"file_type": ext},
                }

        elif ext == ".csv":
            with open(file_path, "r", encoding="utf-8") as f:
                csv.reader(f).dialect

        return {
            "passed": True,
            "message": "File structure is valid",
            "details": {"file_type": ext},
        }

    except json.JSONDecodeError as e:
        return {
            "passed": False,
            "message": f"JSON syntax error at position {e.pos}: {e.msg}",
            "details": {"error": str(e), "position": e.pos},
        }
    except Exception as e:
        return {
            "passed": False,
            "message": f"File structure is invalid: {str(e)}",
            "details": {"error": str(e)},
        }


# 1.7 File size
@registry.register(
    check_id="1.7",
    name="File Size",
    phase=1,
    description="Does the size fall within expected limits?"
)
def validate_file_size(file_path: Union[str, Path], max_size_mb: int = 50) -> Dict[str, Any]:
    """Check if file size is within limits."""
    file_path = Path(file_path)
    size_bytes = file_path.stat().st_size
    size_mb = size_bytes / (1024 * 1024)

    if size_mb > max_size_mb:
        return {
            "passed": False,
            "message": f"File size {size_mb:.2f} MB exceeds recommended limit of {max_size_mb} MB",
            "details": {"size_mb": round(size_mb, 2), "max_size_mb": max_size_mb},
        }

    return {
        "passed": True,
        "message": f"File size {size_mb:.2f} MB is within limits (max {max_size_mb} MB)",
        "details": {"size_mb": round(size_mb, 2), "max_size_mb": max_size_mb},
    }


# 1.8 Column widths defined
@registry.register(
    check_id="1.8",
    name="Column Widths Defined",
    phase=1,
    description="Are column widths (start and end positions) known via configuration? (Fixed-Width)"
)
def validate_column_widths_defined(
    file_path: Union[str, Path], column_config: Optional[Dict] = None
) -> Dict[str, Any]:
    """Check if column widths are defined for fixed-width files."""
    file_path = Path(file_path)

    # Only applies to fixed-width files
    if file_path.suffix.lower() not in [".txt", ".fwf"]:
        return {
            "passed": True,
            "message": "Not a fixed-width file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    if not column_config:
        return {
            "passed": False,
            "message": "Column widths not defined in configuration",
            "details": {"column_config": None},
        }

    return {
        "passed": True,
        "message": "Column widths are defined",
        "details": {"column_count": len(column_config)},
    }


# 1.9 Repeating element determined
@registry.register(
    check_id="1.9",
    name="Repeating Element Determined",
    phase=1,
    description="Which element serves as 'row'? Is this element consistently present?"
)
def validate_repeating_element_determined(
    file_path: Union[str, Path], row_xpath: Optional[str] = None
) -> Dict[str, Any]:
    """Check if repeating element is determined for XML/YAML."""
    file_path = Path(file_path)
    ext = file_path.suffix.lower()

    # Only applies to XML, YAML
    if ext not in [".xml", ".yaml", ".yml"]:
        return {
            "passed": True,
            "message": "Not an XML/YAML file, check skipped",
            "details": {"file_type": ext},
        }

    if not row_xpath:
        return {
            "passed": False,
            "message": "Repeating element (XPath) not determined. Please specify the row element path.",
            "details": {"row_xpath": None},
        }

    return {
        "passed": True,
        "message": f"Repeating element determined: {row_xpath}",
        "details": {"row_xpath": row_xpath},
    }


# 1.10 Root type recognised
@registry.register(
    check_id="1.10",
    name="Root Type Recognised",
    phase=1,
    description="Is the root element an object {} or an array []?"
)
def validate_root_type_recognised(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Check if JSON root type is recognized (object or array)."""
    file_path = Path(file_path)

    # Only applies to JSON
    if file_path.suffix.lower() not in [".json", ".jsonl"]:
        return {
            "passed": True,
            "message": "Not a JSON file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            first_char = f.read(1).strip()

        if first_char == "{":
            root_type = "object"
            return {
                "passed": True,
                "message": "Root element is an object {}",
                "details": {"root_type": root_type},
            }
        elif first_char == "[":
            root_type = "array"
            return {
                "passed": True,
                "message": "Root element is an array []",
                "details": {"root_type": root_type},
            }
        else:
            return {
                "passed": False,
                "message": "JSON does not start with an object or array",
                "details": {"first_char": first_char},
            }

    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not determine JSON root type: {str(e)}",
            "details": {"error": str(e)},
        }
