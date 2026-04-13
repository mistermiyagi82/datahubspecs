"""Rule Registry for self-registering validators."""

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional
import inspect


@dataclass
class Rule:
    """Represents a validation rule."""
    check_id: str
    name: str
    description: Optional[str]
    phase: int
    category: Optional[str]
    validator_func: Callable


class RuleRegistry:
    """Central registry for validators. Validators self-register via decorator."""

    def __init__(self):
        self._rules: Dict[str, Rule] = {}
        self._phase_index: Dict[int, List[str]] = {}

    def register(
        self,
        check_id: str,
        name: str,
        phase: int,
        description: Optional[str] = None,
        category: Optional[str] = None,
    ):
        """
        Decorator to register a validator function.

        Args:
            check_id: Unique identifier like "1.1", "2.3", etc.
            name: Human-readable name
            phase: Phase number (1-7)
            description: Optional description
            category: Optional category (e.g., "file", "structure", "content")

        Example:
            @registry.register(check_id="1.1", name="File Exists", phase=1, category="file")
            def check_file_exists(df: pd.DataFrame) -> dict:
                return {"passed": True, "message": "File found"}
        """
        def decorator(func: Callable) -> Callable:
            rule = Rule(
                check_id=check_id,
                name=name,
                description=description,
                phase=phase,
                category=category,
                validator_func=func,
            )
            self._rules[check_id] = rule

            # Index by phase
            if phase not in self._phase_index:
                self._phase_index[phase] = []
            self._phase_index[phase].append(check_id)

            return func

        return decorator

    def get_rule(self, check_id: str) -> Optional[Rule]:
        """Get a rule by check_id."""
        return self._rules.get(check_id)

    def get_rules_by_phase(self, phase: int) -> List[Rule]:
        """Get all rules for a given phase."""
        check_ids = self._phase_index.get(phase, [])
        return [self._rules[cid] for cid in check_ids if cid in self._rules]

    def get_all_rules(self) -> List[Rule]:
        """Get all registered rules."""
        return list(self._rules.values())

    def execute_rule(self, check_id: str, **kwargs) -> dict:
        """
        Execute a single rule.

        Args:
            check_id: The rule to execute
            **kwargs: Arguments to pass to the validator function

        Returns:
            dict with keys: check_id, passed, message, details
        """
        rule = self.get_rule(check_id)
        if not rule:
            return {
                "check_id": check_id,
                "passed": False,
                "message": f"Rule {check_id} not found",
                "details": {},
            }

        try:
            result = rule.validator_func(**kwargs)
            return {
                "check_id": check_id,
                "name": rule.name,
                "phase": rule.phase,
                "passed": result.get("passed", False),
                "message": result.get("message", ""),
                "details": result.get("details", {}),
            }
        except Exception as e:
            return {
                "check_id": check_id,
                "name": rule.name,
                "phase": rule.phase,
                "passed": False,
                "message": f"Error executing rule: {str(e)}",
                "details": {"error": str(e)},
            }

    def execute_phase(self, phase: int, **kwargs) -> List[dict]:
        """
        Execute all rules in a phase.

        Args:
            phase: Phase number
            **kwargs: Arguments to pass to validator functions

        Returns:
            List of result dicts
        """
        rules = self.get_rules_by_phase(phase)
        results = []
        for rule in rules:
            try:
                result = rule.validator_func(**kwargs)
                results.append({
                    "check_id": rule.check_id,
                    "name": rule.name,
                    "passed": result.get("passed", False),
                    "message": result.get("message", ""),
                    "details": result.get("details", {}),
                })
            except Exception as e:
                results.append({
                    "check_id": rule.check_id,
                    "name": rule.name,
                    "passed": False,
                    "message": f"Error: {str(e)}",
                    "details": {"error": str(e)},
                })
        return results

    def list_rules(self, phase: Optional[int] = None) -> List[dict]:
        """
        List all rules, optionally filtered by phase.

        Returns:
            List of rule info dicts
        """
        rules = self.get_rules_by_phase(phase) if phase else self.get_all_rules()
        return [
            {
                "check_id": r.check_id,
                "name": r.name,
                "description": r.description,
                "phase": r.phase,
                "category": r.category,
            }
            for r in rules
        ]


# Global registry instance
_global_registry = RuleRegistry()


def get_registry() -> RuleRegistry:
    """Get the global rule registry."""
    return _global_registry
