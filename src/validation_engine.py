"""Validation Engine - orchestrates all phases of validation."""

import hashlib
import json
from typing import Dict, Any, List, Tuple
from pathlib import Path
import tempfile

from src.rule_registry import get_registry


class ValidationEngine:
    """Main validation orchestrator."""

    def __init__(self, db=None):
        """Initialize engine with registry and optional database session."""
        self.registry = get_registry()
        self.results = None
        self.db = db

    def compute_file_hash(self, file_content: bytes) -> str:
        """Compute SHA256 hash of file."""
        return hashlib.sha256(file_content).hexdigest()

    def get_result(self, file_hash: str) -> Dict[str, Any]:
        """Retrieve a previous validation result."""
        if not self.db:
            return None
        from src.database import ValidationResult
        result = self.db.query(ValidationResult).filter(
            ValidationResult.file_hash == file_hash
        ).first()
        if result:
            return json.loads(result.report_json)
        return None

    def validate_file(self, file_content: bytes, file_name: str, schema_name: str = None) -> Dict[str, Any]:
        """
        Validate a file through all phases.

        Returns:
            {
                "file_hash": str,
                "file_name": str,
                "status": "valid" | "invalid" | "warnings",
                "phases": {
                    "1": {"status": "PASSED" | "FAILED", "checks": [...]},
                    ...
                },
                "summary": {...}
            }
        """
        # Save file to temp location for validators
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file_name).suffix) as tmp:
            tmp.write(file_content)
            tmp_path = tmp.name

        try:
            file_hash = self.compute_file_hash(file_content)
            
            phases_results = {}
            overall_status = "valid"
            check_count = 0
            failed_count = 0

            # Phases 1-2: Hard-gate (stop on FAILED)
            for phase in [1, 2]:
                phase_rules = self.registry.get_rules_by_phase(phase)
                phase_results = {
                    "name": self._get_phase_name(phase),
                    "status": "PASSED",
                    "checks": []
                }

                for rule in phase_rules:
                    check_result = self._execute_check(rule, file_content, tmp_path)
                    phase_results["checks"].append(check_result)
                    check_count += 1

                    if not check_result["passed"]:
                        failed_count += 1
                        phase_results["status"] = "FAILED"
                        overall_status = "invalid"

                phases_results[str(phase)] = phase_results

                # Hard gate: stop on phase 1-2 failure
                if phase_results["status"] == "FAILED":
                    return self._format_report(
                        file_hash, file_name, overall_status, phases_results, check_count, failed_count
                    )

            # Phases 3-7: Continue on errors (produce findings)
            for phase in [3, 4, 5, 6, 7]:
                phase_rules = self.registry.get_rules_by_phase(phase)
                phase_results = {
                    "name": self._get_phase_name(phase),
                    "status": "PASSED",
                    "checks": []
                }

                for rule in phase_rules:
                    check_result = self._execute_check(rule, file_content, tmp_path)
                    phase_results["checks"].append(check_result)
                    check_count += 1

                    if not check_result["passed"]:
                        failed_count += 1
                        if phase_results["status"] != "FAILED":
                            phase_results["status"] = "WARNINGS"
                        if overall_status == "valid":
                            overall_status = "warnings"

                phases_results[str(phase)] = phase_results

            report = self._format_report(
                file_hash, file_name, overall_status, phases_results, check_count, failed_count
            )

            # Store in database if db session is available
            if self.db:
                try:
                    from src.database import ValidationResult
                    # Check if already exists
                    existing = self.db.query(ValidationResult).filter(
                        ValidationResult.file_hash == file_hash
                    ).first()
                    if not existing:
                        val_result = ValidationResult(
                            file_hash=file_hash,
                            file_name=file_name,
                            status=overall_status,
                            report_json=json.dumps(report),
                        )
                        self.db.add(val_result)
                        self.db.commit()
                except Exception as e:
                    # Log but don't fail validation if DB write fails
                    print(f"Warning: Could not store validation result: {e}")
                    pass

            return report

        finally:
            # Cleanup
            import os
            try:
                os.unlink(tmp_path)
            except:
                pass

    def _execute_check(self, rule, file_content: bytes, file_path: str) -> Dict[str, Any]:
        """Execute a single validation check."""
        try:
            result = rule.validator_func(
                file_content=file_content,
                file_path=file_path,
            )
            return {
                "check_id": rule.check_id,
                "name": rule.name,
                "passed": result.get("passed", False),
                "message": result.get("message", ""),
                "details": result.get("details", {}),
                "quality_status": "OK" if result.get("passed") else "WARNING"
            }
        except TypeError:
            # Try with just file_path for phase 1 checks
            try:
                result = rule.validator_func(file_path=file_path)
                return {
                    "check_id": rule.check_id,
                    "name": rule.name,
                    "passed": result.get("passed", False),
                    "message": result.get("message", ""),
                    "details": result.get("details", {}),
                    "quality_status": "OK" if result.get("passed") else "WARNING"
                }
            except Exception as e:
                return {
                    "check_id": rule.check_id,
                    "name": rule.name,
                    "passed": False,
                    "message": f"Error executing check: {str(e)}",
                    "details": {"error": str(e)},
                    "quality_status": "ERROR"
                }

    def _get_phase_name(self, phase: int) -> str:
        """Get human-readable phase name."""
        names = {
            1: "Bestandscontrole (File Check)",
            2: "Structuurherkenning (Structure Recognition)",
            3: "Beschrijvende statistieken (Descriptive Statistics)",
            4: "Inhoudsvalidatie (Content Validation)",
            5: "Consistentiecontroles (Consistency Checks)",
            6: "Kruiscontrole (Cross-checks/Statistical)",
            7: "Aanbevelingen (Recommendations/AI)",
        }
        return names.get(phase, f"Phase {phase}")

    def _format_report(
        self,
        file_hash: str,
        file_name: str,
        status: str,
        phases_results: Dict[str, Any],
        check_count: int,
        failed_count: int
    ) -> Dict[str, Any]:
        """Format the validation report."""
        return {
            "file_hash": file_hash,
            "file_name": file_name,
            "status": status,
            "phases": phases_results,
            "summary": {
                "total_checks": check_count,
                "passed_checks": check_count - failed_count,
                "failed_checks": failed_count,
                "pass_rate": ((check_count - failed_count) / check_count * 100) if check_count > 0 else 0
            }
        }


# Global engine instance
_engine = None


def get_engine() -> ValidationEngine:
    """Get the global validation engine."""
    global _engine
    if _engine is None:
        _engine = ValidationEngine()
    return _engine
