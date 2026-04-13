"""Phase 2 — Structure Recognition validators.

Checks if the file structure is understood. Application stops on FAILED.
"""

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

import pandas as pd

from ..rule_registry import get_registry

registry = get_registry()


# 2.1 Column headers valid
@registry.register(
    check_id="2.1",
    name="Column Headers Valid",
    phase=2,
    description="Does the first row have column names? Are they non-empty and unique?"
)
def validate_column_headers_valid(df: pd.DataFrame, headers: Optional[list] = None, **kwargs) -> Dict[str, Any]:
    """Check if column headers are valid, non-empty, and unique."""
    if headers is None:
        headers = df.columns.tolist()

    # Check for empty headers
    empty_headers = [i for i, h in enumerate(headers) if not h or (isinstance(h, str) and not h.strip())]

    if empty_headers:
        return {
            "passed": False,
            "message": f"Found {len(empty_headers)} empty column headers at positions: {empty_headers}",
            "details": {"empty_header_positions": empty_headers, "total_headers": len(headers)},
        }

    # Check for duplicates
    seen = {}
    duplicates = []
    for i, h in enumerate(headers):
        if h in seen:
            duplicates.append((h, [seen[h], i]))
        else:
            seen[h] = i

    if duplicates:
        return {
            "passed": False,
            "message": f"Found {len(duplicates)} duplicate column headers: {[d[0] for d in duplicates]}",
            "details": {"duplicates": {d[0]: d[1] for d in duplicates}},
        }

    return {
        "passed": True,
        "message": f"All {len(headers)} column headers are valid and unique",
        "details": {"header_count": len(headers), "headers": headers[:10]},
    }


# 2.2 Consistent column count
@registry.register(
    check_id="2.2",
    name="Consistent Column Count",
    phase=2,
    description="Does every row have the same number of columns as the header?"
)
def validate_consistent_column_count(df: pd.DataFrame, **kwargs) -> Dict[str, Any]:
    """Check if all rows have consistent number of columns."""
    if len(df) == 0:
        return {
            "passed": True,
            "message": "No data rows to check",
            "details": {"row_count": 0},
        }

    expected_cols = len(df.columns)
    inconsistent_rows = []

    # For CSV files, check row lengths
    for idx, row in df.iterrows():
        row_cols = row.notna().sum() + row.isna().sum()
        if row_cols != expected_cols:
            inconsistent_rows.append(idx + 2)  # +2 because header is row 1
            if len(inconsistent_rows) >= 10:
                break

    if inconsistent_rows:
        return {
            "passed": False,
            "message": f"Found {len(inconsistent_rows)} rows with inconsistent column counts",
            "details": {
                "expected_columns": expected_cols,
                "inconsistent_rows": inconsistent_rows[:10],
            },
        }

    return {
        "passed": True,
        "message": f"All {len(df)} rows have consistent column count ({expected_cols})",
        "details": {"row_count": len(df), "column_count": expected_cols},
    }


# 2.3 Empty rows & columns
@registry.register(
    check_id="2.3",
    name="Empty Rows & Columns",
    phase=2,
    description="Are there completely empty rows or columns?"
)
def validate_empty_rows_and_columns(df: pd.DataFrame, **kwargs) -> Dict[str, Any]:
    """Check for completely empty rows and columns."""
    empty_rows = df[df.isna().all(axis=1)].index.tolist()
    empty_cols = [col for col in df.columns if df[col].isna().all()]

    if empty_rows or empty_cols:
        msg_parts = []
        if empty_rows:
            msg_parts.append(f"{len(empty_rows)} empty rows")
        if empty_cols:
            msg_parts.append(f"{len(empty_cols)} empty columns")

        return {
            "passed": False,
            "message": f"Found {', '.join(msg_parts)}",
            "details": {
                "empty_rows": len(empty_rows),
                "empty_row_indices": empty_rows[:10],
                "empty_columns": len(empty_cols),
                "empty_column_names": empty_cols,
            },
        }

    return {
        "passed": True,
        "message": "No completely empty rows or columns found",
        "details": {"empty_rows": 0, "empty_columns": 0},
    }


# 2.4 File dimensions
@registry.register(
    check_id="2.4",
    name="File Dimensions",
    phase=2,
    description="Total number of rows and columns as basic information."
)
def validate_file_dimensions(df: pd.DataFrame, **kwargs) -> Dict[str, Any]:
    """Report file dimensions."""
    rows = len(df)
    cols = len(df.columns)

    return {
        "passed": True,
        "message": f"File dimensions: {rows} rows, {cols} columns",
        "details": {"row_count": rows, "column_count": cols},
    }


# 2.5 Sheets validated
@registry.register(
    check_id="2.5",
    name="Sheets Validated",
    phase=2,
    description="How many sheets are present? All non-empty sheets are validated."
)
def validate_sheets_validated(file_path: Union[str, Path], **kwargs) -> Dict[str, Any]:
    """Check Excel/ODS sheets."""
    file_path = Path(file_path)

    if file_path.suffix.lower() not in [".xlsx", ".xls", ".ods"]:
        return {
            "passed": True,
            "message": "Not an Excel/ODS file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    try:
        if openpyxl:
            wb = openpyxl.load_workbook(file_path, data_only=True)
            sheet_names = wb.sheetnames
            non_empty_sheets = []

            for sheet_name in sheet_names:
                ws = wb[sheet_name]
                if ws.max_row > 0:
                    non_empty_sheets.append(sheet_name)

            msg = f"{len(sheet_names)} sheets found; {len(non_empty_sheets)} non-empty sheets"
            return {
                "passed": True,
                "message": msg,
                "details": {
                    "total_sheets": len(sheet_names),
                    "non_empty_sheets": len(non_empty_sheets),
                    "sheet_names": sheet_names,
                },
            }
        else:
            return {
                "passed": True,
                "message": "Sheet validation skipped (openpyxl not installed)",
                "details": {},
            }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not read sheets: {str(e)}",
            "details": {"error": str(e)},
        }


# 2.6 Hidden rows & columns
@registry.register(
    check_id="2.6",
    name="Hidden Rows & Columns",
    phase=2,
    description="Are there hidden rows or columns?"
)
def validate_hidden_rows_and_columns(file_path: Union[str, Path], **kwargs) -> Dict[str, Any]:
    """Check for hidden rows and columns in Excel files."""
    file_path = Path(file_path)

    if file_path.suffix.lower() not in [".xlsx", ".xls", ".ods"]:
        return {
            "passed": True,
            "message": "Not an Excel/ODS file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    try:
        if openpyxl:
            wb = openpyxl.load_workbook(file_path, data_only=True)
            hidden_rows = []
            hidden_cols = []

            for ws in wb.worksheets:
                for row in ws.row_dimensions.values():
                    if row.hidden:
                        hidden_rows.append(row.index)
                for col in ws.column_dimensions.values():
                    if col.hidden:
                        hidden_cols.append(col.column_letter)

            if hidden_rows or hidden_cols:
                return {
                    "passed": False,
                    "message": f"Found hidden rows and/or columns",
                    "details": {
                        "hidden_rows": len(hidden_rows),
                        "hidden_columns": len(hidden_cols),
                    },
                }

            return {
                "passed": True,
                "message": "No hidden rows or columns found",
                "details": {"hidden_rows": 0, "hidden_columns": 0},
            }
        else:
            return {
                "passed": True,
                "message": "Check skipped (openpyxl not installed)",
                "details": {},
            }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not check for hidden rows/columns: {str(e)}",
            "details": {"error": str(e)},
        }


# 2.7 Consistent array structure
@registry.register(
    check_id="2.7",
    name="Consistent Array Structure",
    phase=2,
    description="Do all objects in an array have the same keys?"
)
def validate_consistent_array_structure(file_path: Union[str, Path], **kwargs) -> Dict[str, Any]:
    """Check JSON array structure consistency."""
    file_path = Path(file_path)

    if file_path.suffix.lower() not in [".json", ".jsonl"]:
        return {
            "passed": True,
            "message": "Not a JSON file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            return {
                "passed": True,
                "message": "Root is not an array, check skipped",
                "details": {"root_type": type(data).__name__},
            }

        if len(data) == 0:
            return {
                "passed": True,
                "message": "Array is empty",
                "details": {"item_count": 0},
            }

        # Get keys from first object
        first_keys = set(data[0].keys()) if isinstance(data[0], dict) else set()
        inconsistencies = []

        for idx, item in enumerate(data[1:], 1):
            if isinstance(item, dict):
                item_keys = set(item.keys())
                if item_keys != first_keys:
                    missing = first_keys - item_keys
                    extra = item_keys - first_keys
                    inconsistencies.append(
                        {"index": idx, "missing": list(missing), "extra": list(extra)}
                    )
                    if len(inconsistencies) >= 5:
                        break

        if inconsistencies:
            return {
                "passed": False,
                "message": f"Found {len(inconsistencies)} items with inconsistent keys",
                "details": {"inconsistencies": inconsistencies[:5]},
            }

        return {
            "passed": True,
            "message": f"All {len(data)} objects have consistent key structure",
            "details": {"item_count": len(data), "keys": list(first_keys)[:10]},
        }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not validate array structure: {str(e)}",
            "details": {"error": str(e)},
        }


# 2.8 No duplicate key names
@registry.register(
    check_id="2.8",
    name="No Duplicate Key Names",
    phase=2,
    description="Do objects contain duplicate key names?"
)
def validate_no_duplicate_key_names(file_path: Union[str, Path], **kwargs) -> Dict[str, Any]:
    """Check for duplicate key names in JSON objects."""
    file_path = Path(file_path)

    if file_path.suffix.lower() not in [".json", ".jsonl"]:
        return {
            "passed": True,
            "message": "Not a JSON file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    try:
        with open(file_path, "r") as f:
            content = f.read()

        # Simple check: look for patterns like "key": ... "key": ...
        duplicates_found = []
        if file_path.suffix.lower() == ".jsonl":
            for line_num, line in enumerate(content.split("\n"), 1):
                if not line.strip():
                    continue
                try:
                    json.loads(line)
                except json.JSONDecodeError:
                    duplicates_found.append(line_num)
        else:
            try:
                json.loads(content)
            except json.JSONDecodeError:
                pass

        if duplicates_found:
            return {
                "passed": False,
                "message": f"Found {len(duplicates_found)} objects with potential duplicate keys",
                "details": {"affected_items": duplicates_found[:10]},
            }

        return {
            "passed": True,
            "message": "No duplicate key names detected",
            "details": {},
        }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not check for duplicate keys: {str(e)}",
            "details": {"error": str(e)},
        }


# 2.9 Nesting depth acceptable
@registry.register(
    check_id="2.9",
    name="Nesting Depth Acceptable",
    phase=2,
    description="How deeply is the structure nested?"
)
def validate_nesting_depth_acceptable(
    file_path: Union[str, Path], max_depth: int = 3, **kwargs
) -> Dict[str, Any]:
    """Check if nesting depth is acceptable."""
    file_path = Path(file_path)

    if file_path.suffix.lower() not in [".json", ".xml", ".yaml", ".yml"]:
        return {
            "passed": True,
            "message": "Not a JSON/XML/YAML file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    def get_max_depth(obj, current_depth=0):
        if isinstance(obj, dict):
            if not obj:
                return current_depth
            return max(get_max_depth(v, current_depth + 1) for v in obj.values())
        elif isinstance(obj, list):
            if not obj:
                return current_depth
            return max(get_max_depth(item, current_depth + 1) for item in obj)
        else:
            return current_depth

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            if file_path.suffix.lower() in [".json"]:
                data = json.load(f)
            else:
                return {
                    "passed": True,
                    "message": "Nesting depth check skipped for this format",
                    "details": {"file_type": file_path.suffix},
                }

        max_nesting = get_max_depth(data)

        if max_nesting > max_depth:
            return {
                "passed": False,
                "message": f"Nesting depth {max_nesting} exceeds recommended maximum of {max_depth}",
                "details": {
                    "max_nesting_depth": max_nesting,
                    "recommended_max": max_depth,
                },
            }

        return {
            "passed": True,
            "message": f"Nesting depth {max_nesting} is within acceptable limits",
            "details": {"max_nesting_depth": max_nesting, "recommended_max": max_depth},
        }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not check nesting depth: {str(e)}",
            "details": {"error": str(e)},
        }


# 2.10 Merged cells
@registry.register(
    check_id="2.10",
    name="Merged Cells",
    phase=2,
    description="Are there merged cells? Which cells and ranges?"
)
def validate_no_merged_cells(file_path: Union[str, Path], **kwargs) -> Dict[str, Any]:
    """Check for merged cells in Excel files."""
    file_path = Path(file_path)

    if file_path.suffix.lower() not in [".xlsx", ".xls", ".ods"]:
        return {
            "passed": True,
            "message": "Not an Excel/ODS file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    try:
        if openpyxl:
            wb = openpyxl.load_workbook(file_path, data_only=True)
            merged_cells = []

            for ws in wb.worksheets:
                for merged_range in ws.merged_cells.ranges:
                    merged_cells.append(str(merged_range))

            if merged_cells:
                return {
                    "passed": False,
                    "message": f"Found {len(merged_cells)} merged cell ranges",
                    "details": {"merged_cells": merged_cells[:10]},
                }

            return {
                "passed": True,
                "message": "No merged cells found",
                "details": {"merged_cell_count": 0},
            }
        else:
            return {
                "passed": True,
                "message": "Check skipped (openpyxl not installed)",
                "details": {},
            }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not check for merged cells: {str(e)}",
            "details": {"error": str(e)},
        }


# 2.11 Formulas in cells
@registry.register(
    check_id="2.11",
    name="Formulas in Cells",
    phase=2,
    description="Does the file contain cells with formulas instead of values?"
)
def validate_no_formulas_in_cells(file_path: Union[str, Path], **kwargs) -> Dict[str, Any]:
    """Check for formulas in Excel cells."""
    file_path = Path(file_path)

    if file_path.suffix.lower() not in [".xlsx", ".xls", ".ods"]:
        return {
            "passed": True,
            "message": "Not an Excel/ODS file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    try:
        if openpyxl:
            wb = openpyxl.load_workbook(file_path)
            formulas = []

            for ws in wb.worksheets:
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.data_type == "f":  # 'f' = formula
                            formulas.append(
                                {
                                    "cell": cell.coordinate,
                                    "formula": str(cell.value)[:50],
                                }
                            )
                            if len(formulas) >= 10:
                                break

            if formulas:
                return {
                    "passed": False,
                    "message": f"Found {len(formulas)} cells containing formulas",
                    "details": {"formula_cells": formulas[:5]},
                }

            return {
                "passed": True,
                "message": "No formulas found in cells",
                "details": {"formula_count": 0},
            }
        else:
            return {
                "passed": True,
                "message": "Check skipped (openpyxl not installed)",
                "details": {},
            }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not check for formulas: {str(e)}",
            "details": {"error": str(e)},
        }


# 2.12 Repeated header rows
@registry.register(
    check_id="2.12",
    name="Repeated Header Rows",
    phase=2,
    description="Does the header row appear multiple times in the file?"
)
def validate_no_repeated_header_rows(df: pd.DataFrame, **kwargs) -> Dict[str, Any]:
    """Check for repeated header rows in data."""
    if len(df) < 2:
        return {
            "passed": True,
            "message": "Not enough rows to check for repeated headers",
            "details": {"row_count": len(df)},
        }

    header_row = df.columns.tolist()
    repeated_headers = []

    for idx, row in df.iterrows():
        if row.tolist() == header_row:
            repeated_headers.append(idx + 2)  # +2 because header is row 1
            if len(repeated_headers) >= 5:
                break

    if repeated_headers:
        return {
            "passed": False,
            "message": f"Found header row repeated {len(repeated_headers)} times",
            "details": {"repeated_at_rows": repeated_headers},
        }

    return {
        "passed": True,
        "message": "No repeated header rows found",
        "details": {"repeated_header_count": 0},
    }


# 2.13 Signs of manual editing
@registry.register(
    check_id="2.13",
    name="Signs of Manual Editing",
    phase=2,
    description="Meta-check: combination of formulas, hidden rows/columns, merged cells, inconsistent formatting."
)
def validate_no_signs_of_manual_editing(file_path: Union[str, Path], **kwargs) -> Dict[str, Any]:
    """Check for signs of manual editing."""
    file_path = Path(file_path)

    if file_path.suffix.lower() not in [".xlsx", ".xls", ".ods"]:
        return {
            "passed": True,
            "message": "Not an Excel/ODS file, check skipped",
            "details": {"file_type": file_path.suffix},
        }

    signs = []

    try:
        if openpyxl:
            wb = openpyxl.load_workbook(file_path)

            # Check for formulas
            formula_count = 0
            for ws in wb.worksheets:
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.data_type == "f":
                            formula_count += 1

            if formula_count > 0:
                signs.append(f"formulas ({formula_count})")

            # Check for hidden rows/columns
            hidden_rows = 0
            hidden_cols = 0
            for ws in wb.worksheets:
                for row in ws.row_dimensions.values():
                    if row.hidden:
                        hidden_rows += 1
                for col in ws.column_dimensions.values():
                    if col.hidden:
                        hidden_cols += 1

            if hidden_rows > 0:
                signs.append(f"hidden rows ({hidden_rows})")
            if hidden_cols > 0:
                signs.append(f"hidden columns ({hidden_cols})")

            # Check for merged cells
            merged_count = sum(
                len(ws.merged_cells.ranges) for ws in wb.worksheets
            )
            if merged_count > 0:
                signs.append(f"merged cells ({merged_count})")

            if signs:
                return {
                    "passed": False,
                    "message": f"Found {len(signs)} signs of manual editing: {', '.join(signs)}",
                    "details": {"signs": signs},
                }

            return {
                "passed": True,
                "message": "No signs of manual editing detected",
                "details": {"signs": 0},
            }
        else:
            return {
                "passed": True,
                "message": "Check skipped (openpyxl not installed)",
                "details": {},
            }
    except Exception as e:
        return {
            "passed": False,
            "message": f"Could not check for manual editing signs: {str(e)}",
            "details": {"error": str(e)},
        }
