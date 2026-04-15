import asyncio
from pathlib import Path

import pytest

from app.checks.base import BaseCheck
from app.engine.pipeline import PipelineRunner
from app.engine.registry import CheckRegistry
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, ReportStatus, Severity
from app.models.file_context import FileContext
from app.models.finding import Finding


# ── Dummy checks ─────────────────────────────────────────────────────

class InfoCheck(BaseCheck):
    check_id = "INFO_001"
    name = "Info Check"
    phase = 1
    description = "Returns an INFO finding"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        return [Finding(severity=Severity.INFO, check_id=self.check_id, description="All good")]


class ErrorCheck(BaseCheck):
    check_id = "ERR_001"
    name = "Error Check"
    phase = 1
    description = "Returns an ERROR finding"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        return [Finding(severity=Severity.ERROR, check_id=self.check_id, description="Something wrong")]


class WarningCheck(BaseCheck):
    check_id = "WARN_001"
    name = "Warning Check"
    phase = 2
    description = "Returns a WARNING finding"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        return [Finding(severity=Severity.WARNING, check_id=self.check_id, description="Minor issue")]


class Phase3ErrorCheck(BaseCheck):
    check_id = "P3_ERR_001"
    name = "Phase 3 Error Check"
    phase = 3
    description = "Returns an ERROR in non-blocking phase 3"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        return [Finding(severity=Severity.ERROR, check_id=self.check_id, description="Phase 3 error")]


# ── Helpers ──────────────────────────────────────────────────────────

def _make_ctx() -> FileContext:
    return FileContext(
        file_path=Path("/tmp/test.csv"),
        original_filename="test.csv",
        file_size_bytes=100,
        format=FileFormat.CSV,
    )


def _make_registry(*checks: BaseCheck) -> CheckRegistry:
    registry = CheckRegistry()
    registry._checks = list(checks)
    registry._checks.sort(key=lambda c: (c.phase, c.check_id))
    return registry


async def _collect_events(runner: PipelineRunner, ctx: FileContext, config: CheckConfig):
    events = []
    async for event in runner.run_stream(ctx, config):
        events.append(event)
    return events


# ── Tests ────────────────────────────────────────────────────────────

class TestPipelineAllInfo:
    async def test_all_info_findings_approved(self):
        """All INFO findings across phases → APPROVED."""
        registry = _make_registry(InfoCheck())
        runner = PipelineRunner(registry)
        ctx = _make_ctx()
        config = CheckConfig()

        events = await _collect_events(runner, ctx, config)
        final = [e for e in events if e["type"] == "validation_complete"]
        assert len(final) == 1

        report = final[0]["report"]
        assert report["status"] == ReportStatus.APPROVED.value


class TestPipelineBlockingError:
    async def test_error_phase1_rejected_and_skipped(self):
        """ERROR in phase 1 (blocking) → REJECTED, phases 2-7 SKIPPED."""
        registry = _make_registry(ErrorCheck())
        runner = PipelineRunner(registry)
        ctx = _make_ctx()
        config = CheckConfig()

        events = await _collect_events(runner, ctx, config)

        # Should have a pipeline_error event
        pipeline_errors = [e for e in events if e["type"] == "pipeline_error"]
        assert len(pipeline_errors) == 1
        assert pipeline_errors[0]["phase"] == 1

        # Phases 2-7 should be SKIPPED
        phase_completes = [e for e in events if e["type"] == "phase_complete"]
        for pc in phase_completes:
            if pc["phase"] >= 2:
                assert pc["status"] == "SKIPPED"

        # Final report should be REJECTED
        final = [e for e in events if e["type"] == "validation_complete"][0]
        assert final["report"]["status"] == ReportStatus.REJECTED.value


class TestPipelineNonBlockingError:
    async def test_error_phase3_approved_with_warnings(self):
        """ERROR in phase 3 (non-blocking) → APPROVED_WITH_WARNINGS."""
        registry = _make_registry(Phase3ErrorCheck())
        runner = PipelineRunner(registry)
        ctx = _make_ctx()
        config = CheckConfig()

        events = await _collect_events(runner, ctx, config)

        # No pipeline_error because phase 3 is not blocking
        pipeline_errors = [e for e in events if e["type"] == "pipeline_error"]
        assert len(pipeline_errors) == 0

        # Phase 3 should be WARNINGS (not FAILED, because non-blocking)
        phase3 = [e for e in events if e["type"] == "phase_complete" and e["phase"] == 3]
        assert phase3[0]["status"] == "WARNINGS"

        # Final status
        final = [e for e in events if e["type"] == "validation_complete"][0]
        assert final["report"]["status"] == ReportStatus.APPROVED_WITH_WARNINGS.value


class TestPipelineWarningInBlockingPhase:
    async def test_warning_phase2_approved_with_warnings(self):
        """WARNING in phase 2 (blocking) → APPROVED_WITH_WARNINGS, not FAILED."""
        registry = _make_registry(WarningCheck())
        runner = PipelineRunner(registry)
        ctx = _make_ctx()
        config = CheckConfig()

        events = await _collect_events(runner, ctx, config)

        # Phase 2 should be WARNINGS not FAILED
        phase2 = [e for e in events if e["type"] == "phase_complete" and e["phase"] == 2]
        assert phase2[0]["status"] == "WARNINGS"

        # No pipeline_error
        pipeline_errors = [e for e in events if e["type"] == "pipeline_error"]
        assert len(pipeline_errors) == 0

        # Final status
        final = [e for e in events if e["type"] == "validation_complete"][0]
        assert final["report"]["status"] == ReportStatus.APPROVED_WITH_WARNINGS.value


class TestPipelineTotals:
    async def test_totals_correctly_computed(self):
        """Totals count errors, warnings, info across all phases."""
        info = InfoCheck()
        error = ErrorCheck()
        warn = WarningCheck()

        # Put info in phase 4 to avoid blocking from error in phase 1
        class Phase4Info(BaseCheck):
            check_id = "P4_INFO"
            name = "Phase 4 Info"
            phase = 4
            description = "Info in phase 4"

            def execute(self, ctx, config):
                return [Finding(severity=Severity.INFO, check_id=self.check_id, description="info")]

        # Error in phase 1 will block, so let's use non-blocking phases
        class Phase3Error(BaseCheck):
            check_id = "P3_ERR"
            name = "Phase 3 Error"
            phase = 3
            description = "Error in phase 3"

            def execute(self, ctx, config):
                return [Finding(severity=Severity.ERROR, check_id=self.check_id, description="err")]

        class Phase3Warn(BaseCheck):
            check_id = "P3_WARN"
            name = "Phase 3 Warning"
            phase = 3
            description = "Warning in phase 3"

            def execute(self, ctx, config):
                return [Finding(severity=Severity.WARNING, check_id=self.check_id, description="warn")]

        registry = _make_registry(Phase3Error(), Phase3Warn(), Phase4Info())
        runner = PipelineRunner(registry)
        ctx = _make_ctx()
        config = CheckConfig()

        events = await _collect_events(runner, ctx, config)
        final = [e for e in events if e["type"] == "validation_complete"][0]
        totals = final["report"]["totals"]
        assert totals["errors"] == 1
        assert totals["warnings"] == 1
        assert totals["info"] == 1
