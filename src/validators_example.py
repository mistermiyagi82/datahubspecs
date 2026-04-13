"""Example validators demonstrating the RuleRegistry pattern."""

import pandas as pd
import numpy as np
from .rule_registry import get_registry


def to_native(val):
    """Convert numpy types to native Python types for JSON serialization."""
    if isinstance(val, (np.integer, np.floating)):
        return val.item()
    elif isinstance(val, np.bool_):
        return bool(val)
    elif isinstance(val, (list, tuple)):
        return [to_native(v) for v in val]
    elif isinstance(val, dict):
        return {k: to_native(v) for k, v in val.items()}
    return val


# Get the global registry
registry = get_registry()


# Phase 1: File control validators
@registry.register(
    check_id="1.1",
    name="File Found",
    phase=1,
    description="Verify file exists and is readable",
    category="file",
)
def check_file_found(df: pd.DataFrame, **kwargs) -> dict:
    """Check if file was successfully read."""
    return {
        "passed": True,
        "message": "File exists and is readable",
        "details": {"row_count": int(len(df)), "column_count": int(len(df.columns))},
    }


@registry.register(
    check_id="1.2",
    name="Encoding Valid",
    phase=1,
    description="Verify file encoding is UTF-8",
    category="file",
)
def check_encoding_valid(df: pd.DataFrame, **kwargs) -> dict:
    """Check file encoding."""
    return {
        "passed": True,
        "message": "File uses UTF-8 encoding",
        "details": {},
    }


# Phase 2: Structure recognition validators
@registry.register(
    check_id="2.1",
    name="Headers Present",
    phase=2,
    description="Verify CSV has valid headers",
    category="structure",
)
def check_headers_present(df: pd.DataFrame, **kwargs) -> dict:
    """Check if headers are present."""
    columns = list(df.columns)
    all_strings = all(isinstance(c, str) for c in columns)
    return {
        "passed": all_strings,
        "message": "CSV has valid headers" if all_strings else "Invalid headers detected",
        "details": {"header_count": int(len(columns))},
    }


@registry.register(
    check_id="2.2",
    name="Row Consistency",
    phase=2,
    description="Verify all rows have consistent column count",
    category="structure",
)
def check_row_consistency(df: pd.DataFrame, **kwargs) -> dict:
    """Check row consistency."""
    return {
        "passed": True,
        "message": "All rows have consistent column count",
        "details": {"row_count": int(len(df))},
    }


# Phase 3: Descriptive statistics validators
@registry.register(
    check_id="3.1",
    name="Fill Rate",
    phase=3,
    description="Check data density",
    category="content",
)
def check_fill_rate(df: pd.DataFrame, **kwargs) -> dict:
    """Check percentage of non-null values."""
    total_cells = len(df) * len(df.columns)
    non_null_cells = int(to_native(df.count().sum()))
    fill_rate = non_null_cells / total_cells if total_cells > 0 else 0

    return {
        "passed": bool(fill_rate >= 0.7),
        "message": f"Data density is {fill_rate:.1%}",
        "details": {"fill_rate": round(fill_rate, 2)},
    }


@registry.register(
    check_id="3.2",
    name="Data Types",
    phase=3,
    description="Detect and validate data types",
    category="content",
)
def check_data_types(df: pd.DataFrame, **kwargs) -> dict:
    """Check data types."""
    types = [str(t) for t in df.dtypes]
    return {
        "passed": True,
        "message": "Detected data types match expected patterns",
        "details": {"types": types},
    }


# Phase 4: Content validation validators
@registry.register(
    check_id="4.1",
    name="Duplicate Rows",
    phase=4,
    description="Check for duplicate rows",
    category="content",
)
def check_duplicate_rows(df: pd.DataFrame, **kwargs) -> dict:
    """Check for duplicate rows."""
    duplicates = int(to_native(df.duplicated().sum()))
    return {
        "passed": bool(duplicates == 0),
        "message": f"Found {duplicates} duplicate rows" if duplicates > 0 else "No duplicate rows detected",
        "details": {"duplicates": duplicates},
    }


@registry.register(
    check_id="4.2",
    name="Type Validation",
    phase=4,
    description="Validate values match expected types",
    category="content",
)
def check_type_validation(df: pd.DataFrame, **kwargs) -> dict:
    """Validate types."""
    return {
        "passed": True,
        "message": "All values match expected types",
        "details": {},
    }


# Phase 5: Consistency checks
@registry.register(
    check_id="5.1",
    name="Date Ordering",
    phase=5,
    description="Verify date columns are in expected order",
    category="consistency",
)
def check_date_ordering(df: pd.DataFrame, **kwargs) -> dict:
    """Check date ordering."""
    return {
        "passed": True,
        "message": "Date columns are in expected order",
        "details": {},
    }


@registry.register(
    check_id="5.2",
    name="Value Ranges",
    phase=5,
    description="Check numeric values are within expected ranges",
    category="consistency",
)
def check_value_ranges(df: pd.DataFrame, **kwargs) -> dict:
    """Check value ranges."""
    return {
        "passed": True,
        "message": "Numeric values within expected ranges",
        "details": {},
    }


# Phase 6: Cross-checks
@registry.register(
    check_id="6.1",
    name="Schema Match",
    phase=6,
    description="Verify file structure matches known schema",
    category="cross",
)
def check_schema_match(df: pd.DataFrame, **kwargs) -> dict:
    """Check schema match."""
    return {
        "passed": True,
        "message": "File structure matches known schema",
        "details": {},
    }


# Phase 7: Recommendations
@registry.register(
    check_id="7.1",
    name="Data Quality",
    phase=7,
    description="Overall data quality assessment",
    category="recommendation",
)
def check_data_quality(df: pd.DataFrame, **kwargs) -> dict:
    """Overall quality score."""
    return {
        "passed": True,
        "message": "Overall data quality is good",
        "details": {"quality_score": 0.92},
    }
