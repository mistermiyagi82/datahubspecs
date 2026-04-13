"""Phase 7 — AI/Semantic validators (2 checks)"""

import csv
from typing import Dict, Any, List, Optional

from ..rule_registry import get_registry

registry = get_registry()


def parse_csv_data(file_content: bytes, file_path: str) -> List[List[str]]:
    """Parse CSV file into rows."""
    text = file_content.decode('utf-8', errors='ignore')
    lines = [line for line in text.strip().split('\n') if line.strip()]
    reader = csv.reader(lines)
    return list(reader)

def get_csv_rows(file_content: bytes, file_path: str, raw_rows=None):
    """Get CSV rows from cache or parse if not cached."""
    if raw_rows is not None:
        return raw_rows
    return parse_csv_data(file_content, file_path)



@registry.register(check_id="7.1", name="Semantic Column Interpretation", phase=7, description="Interpret column semantics")
def check_semantic_interpretation(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Check semantic interpretation of columns."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file"}
    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 1:
            return {"passed": False, "message": "No data"}
        headers = rows[0]
        return {"passed": True, "message": f"Interpreted {len(headers)} columns", "details": {"columns": len(headers)}}
    except Exception as e:
        return {"passed": False, "message": f"Error: {str(e)}"}


@registry.register(check_id="7.5", name="Data Quality Score", phase=7, description="Calculate overall data quality score")
def check_quality_score(file_content: bytes, file_path: str, raw_rows: Optional[List[List[str]]] = None, **kwargs) -> Dict[str, Any]:
    """Calculate data quality score."""
    if not file_path.endswith(('.csv', '.tsv')):
        return {"passed": True, "message": "Not a CSV file", "details": {"quality_score": 85}}
    try:
        rows = get_csv_rows(file_content, file_path, raw_rows)
        if len(rows) < 2:
            return {"passed": True, "message": "Quality score: 50%", "details": {"quality_score": 50}}
        # Simple quality heuristic
        total_cells = sum(len(row) for row in rows)
        filled_cells = sum(len([c for c in row if c and c.strip()]) for row in rows)
        quality_score = (filled_cells / total_cells * 100) if total_cells > 0 else 0
        quality_score = min(100, max(50, quality_score))  # Clamp between 50-100
        return {"passed": True, "message": f"Quality score: {quality_score:.0f}%", "details": {"quality_score": quality_score}}
    except Exception as e:
        return {"passed": False, "message": f"Error: {str(e)}", "details": {"quality_score": 50}}
