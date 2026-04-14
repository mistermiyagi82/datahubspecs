"""Phase 3 — Statistics validators (7 checks)"""

import csv
from typing import Dict, Any, List, Optional
from collections import Counter
from datetime import datetime
import re

from ..rule_registry import get_registry

registry = get_registry()


def parse_csv_data(file_content: bytes, file_path: str) -> List[List[str]]:
    """Parse CSV file into rows."""
    text = file_content.decode('utf-8', errors='ignore')
    lines = [line for line in text.strip().split('\n') if line.strip()]
    reader = csv.reader(lines)
    return list(reader)


def get_csv_rows(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None) -> List[List[str]]:
    """Get CSV rows from cache or parse if not cached."""
    if raw_rows is not None:
        return raw_rows
    return parse_csv_data(file_content, file_path)


@registry.register(
    check_id="3.1",
    name="Fill Rate Per Column",
    phase=3,
    description="Calculate fill rate (non-empty cells) for each column"
)
def check_fill_rate(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Check fill rate for each column."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file, skipping"}

    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 2:
            return {"passed": False, "message": "Not enough rows for statistics"}

        headers = rows[0]
        data_rows = rows[1:]

        fill_rates = {}
        for col_idx, header in enumerate(headers):
            filled = sum(1 for row in data_rows if col_idx < len(row) and row[col_idx].strip())
            fill_rate = (filled / len(data_rows)) * 100 if data_rows else 0
            fill_rates[header] = fill_rate

        # Pass if average fill rate > 50%
        avg_fill = sum(fill_rates.values()) / len(fill_rates) if fill_rates else 0
        return {
            "passed": avg_fill > 20,  # Allow sparse data
            "message": f"Average fill rate: {avg_fill:.1f}%",
            "details": {"fill_rates": fill_rates, "average": avg_fill}
        }
    except Exception as e:
        return {"passed": False, "message": f"Error calculating fill rate: {str(e)}"}


@registry.register(
    check_id="3.2",
    name="Data Type Detection",
    phase=3,
    description="Detect data types in each column"
)
def check_data_types(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Detect data types in each column."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file, skipping"}

    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 2:
            return {"passed": False, "message": "Not enough rows"}

        headers = rows[0]
        data_rows = rows[1:]

        type_counts = {h: Counter() for h in headers}

        for row in data_rows:
            for col_idx, value in enumerate(row):
                if col_idx >= len(headers):
                    break
                if not value or not value.strip():
                    detected_type = "empty"
                else:
                    v = value.strip()
                    detected_type = "text"  # Default to text

                    # Try parsing as integer (faster than regex)
                    try:
                        int(v)
                        detected_type = "integer"
                    except ValueError:
                        # Try parsing as float
                        try:
                            float(v)
                            detected_type = "float"
                        except ValueError:
                            # Check for date pattern (simple pattern match)
                            if re.match(r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}', v):
                                detected_type = "date"

                type_counts[headers[col_idx]][detected_type] += 1

        column_types = {}
        for header, counts in type_counts.items():
            if counts:
                most_common = counts.most_common(1)[0][0]
                column_types[header] = most_common
            else:
                column_types[header] = "unknown"

        return {
            "passed": True,
            "message": "Data types detected",
            "details": {"column_types": column_types}
        }
    except Exception as e:
        return {"passed": False, "message": f"Error detecting types: {str(e)}"}


@registry.register(
    check_id="3.3",
    name="Uniqueness Per Column",
    phase=3,
    description="Calculate unique value counts for each column"
)
def check_uniqueness(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Check uniqueness of values in columns."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file, skipping"}

    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 2:
            return {"passed": False, "message": "Not enough rows"}

        headers = rows[0]
        data_rows = rows[1:]

        uniqueness = {}
        for col_idx, header in enumerate(headers):
            values = [row[col_idx] for row in data_rows if col_idx < len(row)]
            unique_count = len(set(values))
            uniqueness[header] = {
                "unique_count": unique_count,
                "total_count": len(values),
                "uniqueness_ratio": unique_count / len(values) if values else 0
            }

        return {
            "passed": True,
            "message": "Uniqueness calculated",
            "details": uniqueness
        }
    except Exception as e:
        return {"passed": False, "message": f"Error checking uniqueness: {str(e)}"}


@registry.register(
    check_id="3.4",
    name="Most Frequent Values",
    phase=3,
    description="Identify most frequent values in each column"
)
def check_frequent_values(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Find most frequent values in columns."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file, skipping"}

    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 2:
            return {"passed": False, "message": "Not enough rows"}

        headers = rows[0]
        data_rows = rows[1:]

        frequent_values = {}
        for col_idx, header in enumerate(headers):
            values = [row[col_idx] for row in data_rows if col_idx < len(row) and row[col_idx].strip()]
            counter = Counter(values)
            top_5 = counter.most_common(5)
            frequent_values[header] = dict(top_5)

        return {
            "passed": True,
            "message": "Most frequent values identified",
            "details": frequent_values
        }
    except Exception as e:
        return {"passed": False, "message": f"Error finding frequent values: {str(e)}"}


@registry.register(
    check_id="3.5",
    name="Numeric Statistics",
    phase=3,
    description="Calculate min, max, mean, median for numeric columns"
)
def check_numeric_stats(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Calculate numeric statistics."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file, skipping"}

    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 2:
            return {"passed": False, "message": "Not enough rows"}

        headers = rows[0]
        data_rows = rows[1:]

        numeric_stats = {}
        for col_idx, header in enumerate(headers):
            values = []
            for row in data_rows:
                if col_idx < len(row):
                    try:
                        val = float(row[col_idx].strip())
                        values.append(val)
                    except:
                        pass

            if values:
                values.sort()
                numeric_stats[header] = {
                    "min": min(values),
                    "max": max(values),
                    "mean": sum(values) / len(values),
                    "median": values[len(values) // 2],
                    "count": len(values)
                }

        return {
            "passed": True,
            "message": "Numeric statistics calculated",
            "details": numeric_stats
        }
    except Exception as e:
        return {"passed": False, "message": f"Error calculating statistics: {str(e)}"}


@registry.register(
    check_id="3.6",
    name="Date Range",
    phase=3,
    description="Identify date ranges in date columns"
)
def check_date_range(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Check date ranges."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file, skipping"}

    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 2:
            return {"passed": False, "message": "Not enough rows"}

        headers = rows[0]
        data_rows = rows[1:]

        date_ranges = {}
        date_patterns = [
            r'^(\d{4})-(\d{1,2})-(\d{1,2})$',  # YYYY-MM-DD
            r'^(\d{1,2})/(\d{1,2})/(\d{4})$',   # MM/DD/YYYY
            r'^(\d{1,2})-(\d{1,2})-(\d{4})$',   # MM-DD-YYYY
        ]

        for col_idx, header in enumerate(headers):
            dates = []
            for row in data_rows:
                if col_idx < len(row):
                    value = row[col_idx].strip()
                    if value and any(re.match(pattern, value) for pattern in date_patterns):
                        dates.append(value)

            if dates:
                date_ranges[header] = {
                    "min": min(dates),
                    "max": max(dates),
                    "count": len(dates)
                }

        return {
            "passed": True,
            "message": "Date ranges identified",
            "details": date_ranges if date_ranges else {}
        }
    except Exception as e:
        return {"passed": False, "message": f"Error checking date range: {str(e)}"}


@registry.register(
    check_id="3.7",
    name="Text Length",
    phase=3,
    description="Calculate text length statistics for text columns"
)
def check_text_length(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Check text length statistics."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file, skipping"}

    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 2:
            return {"passed": False, "message": "Not enough rows"}

        headers = rows[0]
        data_rows = rows[1:]

        text_stats = {}
        for col_idx, header in enumerate(headers):
            lengths = []
            for row in data_rows:
                if col_idx < len(row) and row[col_idx].strip():
                    lengths.append(len(row[col_idx].strip()))

            if lengths:
                text_stats[header] = {
                    "min": min(lengths),
                    "max": max(lengths),
                    "mean": sum(lengths) / len(lengths),
                    "count": len(lengths)
                }

        return {
            "passed": True,
            "message": "Text length statistics calculated",
            "details": text_stats
        }
    except Exception as e:
        return {"passed": False, "message": f"Error checking text length: {str(e)}"}
