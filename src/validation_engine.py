"""Validation Engine that orchestrates all phases."""

import json
import hashlib
import tempfile
import os
import threading
from datetime import datetime
from typing import Dict, Any, List, Optional
import io

import pandas as pd
from sqlalchemy.orm import Session

from .config import PHASES
from .database import ValidationResult
from .rule_registry import get_registry


class ValidationEngine:
    """
    Orchestrates the 7-phase validation process.
    
    Currently returns mock results. Agent 2 will fill in real validators.
    """

    def __init__(self, db: Session = None):
        """
        Initialize engine with database session.

        Args:
            db: SQLAlchemy session
        """
        self.db = db
        self.registry = get_registry()

    def validate_file(
        self,
        file_content: bytes,
        file_name: str,
        schema_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Validate a CSV file through all 7 phases.

        Args:
            file_content: Raw file bytes
            file_name: Name of the file
            schema_name: Optional schema to validate against

        Returns:
            Comprehensive validation report
        """
        # Compute file hash
        file_hash = hashlib.sha256(file_content).hexdigest()

        # Parse CSV with auto-detected delimiter
        try:
            df = self._parse_csv_with_delimiter_detection(file_content)
        except Exception as e:
            # Return early if we can't parse
            return self._create_report(
                file_hash=file_hash,
                file_name=file_name,
                status="invalid",
                error=f"Failed to parse CSV: {str(e)}",
                phases={},
            )

        # Save file to temporary location for validators that need file_path
        temp_file = None
        file_path = None
        try:
            # Create temporary file with original filename extension
            _, ext = os.path.splitext(file_name)
            temp_file = tempfile.NamedTemporaryFile(suffix=ext, delete=False)
            temp_file.write(file_content)
            temp_file.close()
            file_path = temp_file.name
        except Exception as e:
            print(f"Warning: Could not create temp file: {e}")

        # Run through phases
        phases_report = {}
        overall_status = "valid"

        # Pre-compute cached data to avoid redundant parsing
        cached_data = self._prepare_cached_data(df, file_content, file_name, file_path)

        try:
            for phase_num in range(1, 8):
                phase_result = self._run_phase(phase_num, df, file_hash, file_name, file_content, file_path, cached_data)
                phases_report[phase_num] = phase_result

                # Check for failures
                has_failure = any(
                    not check.get("passed", True)
                    for check in phase_result.get("checks", [])
                )

                # Hard gates: Phases 1-2 failures cause immediate invalid status and STOP
                if phase_num <= 2:
                    if has_failure:
                        overall_status = "invalid"
                        break  # STOP validation immediately on hard gate failure
                # Soft gates: Phases 3-7 failures only cause warnings
                else:
                    if has_failure and overall_status != "invalid":
                        overall_status = "warnings"

            # Create final report
            report = self._create_report(
                file_hash=file_hash,
                file_name=file_name,
                status=overall_status,
                phases=phases_report,
                row_count=len(df),
                column_count=len(df.columns),
                columns=list(df.columns),
            )

            # Store in database asynchronously (non-blocking)
            if self.db:
                # Run database write in background thread so it doesn't block validation response
                threading.Thread(
                    target=self._store_result,
                    args=(file_hash, file_name, overall_status, report),
                    daemon=True
                ).start()

            return report
        finally:
            # Clean up temporary file
            if file_path and os.path.exists(file_path):
                try:
                    os.unlink(file_path)
                except Exception as e:
                    print(f"Warning: Could not delete temp file {file_path}: {e}")

    def validate_file_streaming(
        self,
        file_content: bytes,
        file_name: str,
        schema_name: Optional[str] = None,
    ):
        """
        Validate a file and yield progress for each phase.

        This is designed for SSE streaming endpoints that need to yield
        progress events as each phase completes.

        Yields:
            Tuples of (phase_num, phase_result) as each phase completes
        """
        # Compute file hash
        file_hash = hashlib.sha256(file_content).hexdigest()

        # Save file to temporary location for validators that need file_path
        temp_file = None
        file_path = None
        try:
            # Create temporary file with original filename extension
            _, ext = os.path.splitext(file_name)
            temp_file = tempfile.NamedTemporaryFile(suffix=ext, delete=False)
            temp_file.write(file_content)
            temp_file.close()
            file_path = temp_file.name
        except Exception as e:
            print(f"Warning: Could not create temp file: {e}")

        # Parse CSV with auto-detected delimiter
        try:
            df = self._parse_csv_with_delimiter_detection(file_content)
        except Exception as e:
            # Clean up temp file on error
            if file_path and os.path.exists(file_path):
                try:
                    os.unlink(file_path)
                except:
                    pass
            # Yield error for first phase
            yield (1, {
                "phase": 1,
                "name": "Bestandscontrole",
                "status": "error",
                "checks": [],
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
            })
            return

        # Run through phases and yield each result
        phases_report = {}
        overall_status = "valid"

        # Pre-compute cached data to avoid redundant parsing
        cached_data = self._prepare_cached_data(df, file_content, file_name, file_path)

        try:
            for phase_num in range(1, 8):
                phase_result = self._run_phase(phase_num, df, file_hash, file_name, file_content, file_path, cached_data)
                phases_report[phase_num] = phase_result

                # Check for failures
                has_failure = any(
                    not check.get("passed", True)
                    for check in phase_result.get("checks", [])
                )

                # Hard gates: Phases 1-2 failures cause immediate invalid status and STOP
                if phase_num <= 2:
                    if has_failure:
                        overall_status = "invalid"
                        # Yield this phase's result before stopping
                        yield (phase_num, phase_result)
                        break  # STOP validation immediately on hard gate failure
                # Soft gates: Phases 3-7 failures only cause warnings
                else:
                    if has_failure and overall_status != "invalid":
                        overall_status = "warnings"

                # Yield this phase's result
                yield (phase_num, phase_result)

            # Store in database asynchronously after all phases complete (non-blocking)
            if self.db:
                report = self._create_report(
                    file_hash=file_hash,
                    file_name=file_name,
                    status=overall_status,
                    phases=phases_report,
                    row_count=len(df),
                    column_count=len(df.columns),
                    columns=list(df.columns),
                )
                # Run database write in background thread so it doesn't block streaming
                threading.Thread(
                    target=self._store_result,
                    args=(file_hash, file_name, overall_status, report),
                    daemon=True
                ).start()
        finally:
            # Clean up temporary file
            if file_path and os.path.exists(file_path):
                try:
                    os.unlink(file_path)
                except Exception as e:
                    print(f"Warning: Could not delete temp file {file_path}: {e}")

    def _run_phase(
        self,
        phase_num: int,
        df: pd.DataFrame,
        file_hash: str,
        file_name: str,
        file_content: bytes,
        file_path: Optional[str] = None,
        cached_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Run a single phase with mock results."""
        phase_name = PHASES.get(phase_num, {}).get("name", f"Phase {phase_num}")

        # Get registered rules for this phase
        rules = self.registry.get_rules_by_phase(phase_num)

        # If no rules registered, return mock results
        if not rules:
            return self._generate_mock_phase(phase_num, phase_name)

        # Default to empty cached data if not provided
        if cached_data is None:
            cached_data = {}

        # Execute registered rules
        checks = []
        phase_status = "pass"

        for rule in rules:
            try:
                result = rule.validator_func(
                    df=df,
                    file_content=file_content,
                    file_name=file_name,
                    file_hash=file_hash,
                    file_path=file_path,
                    **cached_data,  # Pass cached data (raw_rows, workbook, etc.)
                )
                checks.append({
                    "check_id": rule.check_id,
                    "name": rule.name,
                    "passed": result.get("passed", False),
                    "message": result.get("message", ""),
                    "details": result.get("details", {}),
                })
                if not result.get("passed"):
                    phase_status = "fail"
            except Exception as e:
                checks.append({
                    "check_id": rule.check_id,
                    "name": rule.name,
                    "passed": False,
                    "message": f"Error: {str(e)}",
                    "details": {"error": str(e)},
                })
                phase_status = "fail"

        # Determine phase status based on hard/soft gates
        if phase_status == "pass":
            final_status = "pass"
        elif phase_num <= 2:
            # Hard gates: Phase 1-2 failures are "fail" (hard failure)
            final_status = "fail"
        else:
            # Soft gates: Phase 3-7 failures are "warning" (continue validation)
            final_status = "warning"

        return {
            "phase": phase_num,
            "name": phase_name,
            "status": final_status,
            "checks": checks,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def _parse_csv_with_delimiter_detection(self, file_content: bytes) -> pd.DataFrame:
        """
        Parse CSV with automatic delimiter detection.
        Tries common delimiters: comma, semicolon, pipe, tab.
        """
        delimiters = [',', ';', '|', '\t']

        # Try each delimiter and pick the one that produces the most columns
        best_df = None
        best_columns = 0
        best_delimiter = ','

        for delimiter in delimiters:
            try:
                df_test = pd.read_csv(io.BytesIO(file_content), delimiter=delimiter)
                if len(df_test.columns) > best_columns:
                    best_columns = len(df_test.columns)
                    best_df = df_test
                    best_delimiter = delimiter
            except Exception:
                continue

        if best_df is not None:
            return best_df
        else:
            # Fallback to default comma
            return pd.read_csv(io.BytesIO(file_content))

    def _prepare_cached_data(
        self,
        df: pd.DataFrame,
        file_content: bytes,
        file_name: str,
        file_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Pre-compute cached data to avoid redundant parsing in validators.

        This method is called once per validation run and caches:
        - raw_rows: Parsed CSV rows (for validators that need direct row access)

        This dramatically improves performance by avoiding:
        - Multiple CSV parsing operations (7 in phase 3 alone)
        """
        cached_data = {}

        # Cache raw CSV rows for phase 3-7 validators (P0 optimization)
        try:
            text = file_content.decode('utf-8', errors='ignore')
            lines = [line for line in text.strip().split('\n') if line.strip()]

            # Parse CSV rows
            import csv
            reader = csv.reader(lines)
            raw_rows = list(reader)

            cached_data['raw_rows'] = raw_rows
        except Exception as e:
            # If parsing fails, validators will handle their own parsing
            print(f"Warning: Could not pre-parse CSV rows: {e}")

        return cached_data

    def _generate_mock_phase(self, phase_num: int, phase_name: str) -> Dict[str, Any]:
        """Generate mock results for a phase (used when no rules registered)."""
        mock_checks = {
            1: [
                {
                    "check_id": "1.1",
                    "name": "File Found",
                    "passed": True,
                    "message": "File exists and is readable",
                    "details": {},
                },
                {
                    "check_id": "1.2",
                    "name": "Encoding Valid",
                    "passed": True,
                    "message": "File uses UTF-8 encoding",
                    "details": {},
                },
            ],
            2: [
                {
                    "check_id": "2.1",
                    "name": "Headers Present",
                    "passed": True,
                    "message": "CSV has valid headers",
                    "details": {"header_count": 5},
                },
                {
                    "check_id": "2.2",
                    "name": "Row Consistency",
                    "passed": True,
                    "message": "All rows have consistent column count",
                    "details": {"row_count": 100},
                },
            ],
            3: [
                {
                    "check_id": "3.1",
                    "name": "Fill Rate",
                    "passed": True,
                    "message": "Data density is acceptable",
                    "details": {"fill_rate": 0.95},
                },
                {
                    "check_id": "3.2",
                    "name": "Data Types",
                    "passed": True,
                    "message": "Detected data types match expected patterns",
                    "details": {"types": ["integer", "text", "decimal", "date"]},
                },
            ],
            4: [
                {
                    "check_id": "4.1",
                    "name": "Duplicate Rows",
                    "passed": True,
                    "message": "No duplicate rows detected",
                    "details": {"duplicates": 0},
                },
                {
                    "check_id": "4.2",
                    "name": "Type Validation",
                    "passed": True,
                    "message": "All values match expected types",
                    "details": {},
                },
            ],
            5: [
                {
                    "check_id": "5.1",
                    "name": "Date Ordering",
                    "passed": True,
                    "message": "Date columns are in expected order",
                    "details": {},
                },
                {
                    "check_id": "5.2",
                    "name": "Value Ranges",
                    "passed": True,
                    "message": "Numeric values within expected ranges",
                    "details": {},
                },
            ],
            6: [
                {
                    "check_id": "6.1",
                    "name": "Schema Match",
                    "passed": True,
                    "message": "File structure matches known schema",
                    "details": {},
                },
            ],
            7: [
                {
                    "check_id": "7.1",
                    "name": "Data Quality",
                    "passed": True,
                    "message": "Overall data quality is good",
                    "details": {"quality_score": 0.92},
                },
            ],
        }

        checks = mock_checks.get(phase_num, [])
        status = "pass" if all(c.get("passed") for c in checks) else "warning"

        return {
            "phase": phase_num,
            "name": phase_name,
            "status": status,
            "checks": checks,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def _create_report(
        self,
        file_hash: str,
        file_name: str,
        status: str,
        phases: Dict[int, Dict],
        error: Optional[str] = None,
        row_count: Optional[int] = None,
        column_count: Optional[int] = None,
        columns: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Create the final validation report."""
        return {
            "metadata": {
                "file_hash": file_hash,
                "file_name": file_name,
                "timestamp": datetime.utcnow().isoformat(),
                "row_count": row_count,
                "column_count": column_count,
                "columns": columns,
            },
            "status": status,
            "error": error,
            "phases": phases,
            "summary": {
                "total_phases": 7,
                "passed_phases": sum(
                    1 for p in phases.values() if p.get("status") == "pass"
                ),
                "warning_phases": sum(
                    1 for p in phases.values() if p.get("status") == "warning"
                ),
                "error_phases": sum(
                    1 for p in phases.values() if p.get("status") == "error"
                ),
            },
        }

    def _store_result(
        self,
        file_hash: str,
        file_name: str,
        status: str,
        report: Dict[str, Any],
    ) -> Optional[ValidationResult]:
        """
        Store validation result in database. Updates if already exists.

        Optional and non-blocking - gracefully handles None db and errors.
        """
        # Database is optional - return early if not available
        if not self.db:
            return None

        try:
            # Check if result already exists
            existing = self.db.query(ValidationResult).filter(
                ValidationResult.file_hash == file_hash
            ).first()

            if existing:
                # Update existing result
                existing.file_name = file_name
                existing.status = status
                existing.report_json = json.dumps(report)
                self.db.commit()
                self.db.refresh(existing)
                return existing
            else:
                # Create new result
                result = ValidationResult(
                    file_hash=file_hash,
                    file_name=file_name,
                    status=status,
                    report_json=json.dumps(report),
                )
                self.db.add(result)
                self.db.commit()
                self.db.refresh(result)
                return result
        except Exception as e:
            # Database write failed, but validation is already complete
            # Log error but don't block or raise - database is optional
            print(f"Warning: Failed to store validation result in database: {e}")
            return None

    def get_result(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a stored validation result.

        Returns None if database is unavailable or result not found.
        """
        if not self.db:
            return None

        try:
            result = self.db.query(ValidationResult).filter(
                ValidationResult.file_hash == file_hash
            ).first()

            if not result:
                return None

            return {
                "id": result.id,
                "file_hash": result.file_hash,
                "file_name": result.file_name,
                "status": result.status,
                "report": json.loads(result.report_json),
                "created_at": result.created_at.isoformat(),
            }
        except Exception as e:
            # Database read failed - return None gracefully
            print(f"Warning: Failed to retrieve validation result from database: {e}")
            return None


def get_engine(db=None):
    """Get a ValidationEngine instance."""
    return ValidationEngine(db)
