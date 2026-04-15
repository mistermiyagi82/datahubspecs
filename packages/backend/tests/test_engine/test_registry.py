from app.checks.base import BaseCheck
from app.engine.registry import CheckRegistry
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity
from app.models.file_context import FileContext
from app.models.finding import Finding


class DummyCheck(BaseCheck):
    check_id = "DUMMY_001"
    name = "Dummy Check"
    phase = 1
    description = "A test check"
    formats = [FileFormat.CSV]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        return []


class TestCheckRegistry:
    def test_issubclass_logic(self):
        """DummyCheck is recognized as a BaseCheck subclass with check_id."""
        assert issubclass(DummyCheck, BaseCheck)
        assert DummyCheck is not BaseCheck
        assert hasattr(DummyCheck, "check_id")

    def test_discover_finds_checks(self):
        """discover() finds checks in the phase folders."""
        registry = CheckRegistry()
        registry.discover()
        # Phase 1: 10 checks, Phase 2: 13 checks, Phase 3: 7 checks, Phase 4: 12 checks = 42 total
        assert len(registry.all_checks()) >= 42

    def test_is_enabled_returns_false_when_disabled(self):
        """is_enabled returns False when check_id is in disabled list."""
        registry = CheckRegistry()
        check = DummyCheck()
        assert registry.is_enabled(check, []) is True
        assert registry.is_enabled(check, ["DUMMY_001"]) is False
        assert registry.is_enabled(check, ["OTHER_001"]) is True

    def test_get_checks_for_phase_empty(self):
        """get_checks_for_phase returns empty list for phase with no checks."""
        registry = CheckRegistry()
        assert registry.get_checks_for_phase(1) == []
        assert registry.get_checks_for_phase(7) == []

    def test_manual_registration_and_sorting(self):
        """Manually added checks are returned by all_checks and phase queries."""
        registry = CheckRegistry()

        class CheckA(BaseCheck):
            check_id = "P2_001"
            name = "Check A"
            phase = 2
            description = "Phase 2 check"

            def execute(self, ctx, config):
                return []

        class CheckB(BaseCheck):
            check_id = "P1_001"
            name = "Check B"
            phase = 1
            description = "Phase 1 check"

            def execute(self, ctx, config):
                return []

        registry._checks.append(CheckA())
        registry._checks.append(CheckB())
        # Sort as discover would
        registry._checks.sort(key=lambda c: (c.phase, c.check_id))

        all_checks = registry.all_checks()
        assert len(all_checks) == 2
        assert all_checks[0].check_id == "P1_001"
        assert all_checks[1].check_id == "P2_001"

        assert len(registry.get_checks_for_phase(1)) == 1
        assert len(registry.get_checks_for_phase(2)) == 1
        assert len(registry.get_checks_for_phase(3)) == 0
