import importlib
import inspect
import pkgutil

from app.checks.base import BaseCheck

PHASE_NAMES = {
    1: "Bestandscontrole",
    2: "Structuurherkenning",
    3: "Beschrijvende Statistiek",
    4: "Inhoudsvalidatie",
    5: "Consistentiecontroles",
    6: "Statistische Analyse",
    7: "Intelligente Analyse",
}


class CheckRegistry:
    def __init__(self) -> None:
        self._checks: list[BaseCheck] = []

    def discover(self) -> None:
        import app.checks as checks_pkg

        self._checks.clear()
        for importer, modname, ispkg in pkgutil.walk_packages(
            checks_pkg.__path__, prefix="app.checks."
        ):
            module = importlib.import_module(modname)
            for attr_name in dir(module):
                obj = getattr(module, attr_name)
                if (
                    inspect.isclass(obj)
                    and issubclass(obj, BaseCheck)
                    and obj is not BaseCheck
                    and hasattr(obj, "check_id")
                ):
                    # Only instantiate concrete classes (check_id set on the class)
                    try:
                        instance = obj()
                        self._checks.append(instance)
                    except TypeError:
                        # Abstract classes that slipped through
                        pass

        self._checks.sort(key=lambda c: (c.phase, c.check_id))

    def get_checks_for_phase(self, phase: int) -> list[BaseCheck]:
        return [c for c in self._checks if c.phase == phase]

    def is_enabled(self, check: BaseCheck, disabled: list[str]) -> bool:
        return check.check_id not in disabled

    def all_checks(self) -> list[BaseCheck]:
        return list(self._checks)
