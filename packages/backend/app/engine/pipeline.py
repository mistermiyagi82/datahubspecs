import asyncio
from collections.abc import AsyncGenerator
from datetime import datetime, timezone

from app.engine.registry import PHASE_NAMES, CheckRegistry
from app.models.check_config import CheckConfig
from app.models.enums import PhaseStatus, ReportStatus, Severity
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.report import PhaseResult, Totals, ValidationReport

BLOCKING_PHASES = {1, 2}


def _check_status_label(findings: list[Finding]) -> str:
    """Return 'passed', 'failed', or 'warning' for SSE check_complete events."""
    severities = {f.severity for f in findings}
    if Severity.ERROR in severities:
        return "failed"
    if Severity.WARNING in severities:
        return "warning"
    return "passed"


def _phase_status(phase: int, findings: list[Finding]) -> PhaseStatus:
    severities = {f.severity for f in findings}
    if Severity.ERROR in severities:
        if phase in BLOCKING_PHASES:
            return PhaseStatus.FAILED
        return PhaseStatus.WARNINGS
    if Severity.WARNING in severities:
        return PhaseStatus.WARNINGS
    return PhaseStatus.PASSED


def _report_status(phase_results: list[PhaseResult]) -> ReportStatus:
    statuses = {pr.status for pr in phase_results}
    if PhaseStatus.FAILED in statuses:
        return ReportStatus.REJECTED
    if PhaseStatus.WARNINGS in statuses:
        return ReportStatus.APPROVED_WITH_WARNINGS
    return ReportStatus.APPROVED


def _compute_totals(phase_results: list[PhaseResult]) -> Totals:
    errors = sum(
        1 for pr in phase_results for f in pr.findings if f.severity == Severity.ERROR
    )
    warnings = sum(
        1
        for pr in phase_results
        for f in pr.findings
        if f.severity == Severity.WARNING
    )
    info = sum(
        1 for pr in phase_results for f in pr.findings if f.severity == Severity.INFO
    )
    return Totals(errors=errors, warnings=warnings, info=info)


def _phase_summary(phase: int, status: PhaseStatus) -> str:
    phase_names = {
        1: "Bestandscontrole",
        2: "Structuurherkenning",
        3: "Statistieken",
        4: "Inhoudscontrole",
        5: "Consistentiecontrole",
        6: "Statistische analyse",
        7: "AI-audit",
    }
    name = phase_names.get(phase, f"Fase {phase}")
    if status == PhaseStatus.PASSED:
        return f"{name} voltooid zonder fouten."
    if status == PhaseStatus.WARNINGS:
        return f"{name} voltooid met waarschuwingen."
    if status == PhaseStatus.FAILED:
        return f"{name} gefaald — kritieke fouten gevonden."
    return f"{name} overgeslagen."


def _build_summary(status: ReportStatus) -> str:
    if status == ReportStatus.APPROVED:
        return "Alle controles doorstaan."
    if status == ReportStatus.APPROVED_WITH_WARNINGS:
        return "Goedgekeurd met waarschuwingen."
    return "Bestand afgekeurd vanwege kritieke fouten."


class PipelineRunner:
    def __init__(self, registry: CheckRegistry) -> None:
        self._registry = registry

    async def run_stream(
        self, ctx: FileContext, config: CheckConfig
    ) -> AsyncGenerator[dict, None]:
        pipeline_stopped = False
        phase_results: list[PhaseResult] = []

        # Count how many checks will actually run (enabled + format-applicable)
        total_checks = sum(
            1
            for phase in range(1, 8)
            for check in self._registry.get_checks_for_phase(phase)
            if self._registry.is_enabled(check, config.disabled_checks)
        )
        yield {"type": "pipeline_start", "total_checks": total_checks}

        for phase in range(1, 8):
            checks = self._registry.get_checks_for_phase(phase)
            phase_findings: list[Finding] = []

            if pipeline_stopped:
                # Yield skip events for every check in this phase
                for check in checks:
                    yield {
                        "type": "check_skipped",
                        "check_id": check.check_id,
                        "phase": phase,
                        "reason": "Vorige blokkerende fase gefaald",
                    }
                phase_results.append(
                    PhaseResult(
                        phase=phase,
                        name=PHASE_NAMES.get(phase, f"Phase {phase}"),
                        status=PhaseStatus.SKIPPED,
                        summary=_phase_summary(phase, PhaseStatus.SKIPPED),
                        findings=[],
                    )
                )
                yield {
                    "type": "phase_complete",
                    "phase": phase,
                    "name": PHASE_NAMES.get(phase, f"Phase {phase}"),
                    "status": PhaseStatus.SKIPPED.value,
                    "summary": _phase_summary(phase, PhaseStatus.SKIPPED),
                    "statistics": {},
                }
                continue

            for check in checks:
                if not self._registry.is_enabled(check, config.disabled_checks):
                    yield {
                        "type": "check_skipped",
                        "check_id": check.check_id,
                        "phase": phase,
                        "name": check.name,
                        "reason": "Uitgeschakeld via configuratie",
                    }
                    continue

                if not check.applies_to(ctx):
                    yield {
                        "type": "check_skipped",
                        "check_id": check.check_id,
                        "phase": phase,
                        "name": check.name,
                        "reason": "Niet van toepassing op dit bestandsformaat",
                    }
                    continue

                yield {
                    "type": "check_start",
                    "check_id": check.check_id,
                    "phase": phase,
                    "name": check.name,
                }

                loop = asyncio.get_event_loop()
                findings = await loop.run_in_executor(None, check.execute, ctx, config)
                phase_findings.extend(findings)

                yield {
                    "type": "check_complete",
                    "check_id": check.check_id,
                    "phase": phase,
                    "status": _check_status_label(findings),
                    "findings": [f.model_dump() for f in findings],
                }

            status = _phase_status(phase, phase_findings)
            summary = _phase_summary(phase, status)

            # Collect per-phase statistics from FileContext
            statistics: dict = {}
            if phase == 1:
                if ctx.encoding:
                    statistics["encoding"] = ctx.encoding
                if ctx.delimiter:
                    statistics["delimiter"] = ctx.delimiter
            elif phase == 2:
                if ctx.row_count:
                    statistics["row_count"] = ctx.row_count
                if ctx.column_count:
                    statistics["column_count"] = ctx.column_count
                if ctx.column_names:
                    statistics["column_names"] = ctx.column_names
            elif phase == 7:
                if "quality_score" in ctx.metadata:
                    statistics["quality_score"] = ctx.metadata["quality_score"]
                if "system_flagged_count" in ctx.metadata:
                    statistics["system_flagged_count"] = ctx.metadata["system_flagged_count"]
                if "columns_addressed_count" in ctx.metadata:
                    statistics["columns_addressed_count"] = ctx.metadata["columns_addressed_count"]

            phase_results.append(
                PhaseResult(
                    phase=phase,
                    name=PHASE_NAMES.get(phase, f"Phase {phase}"),
                    status=status,
                    summary=summary,
                    statistics=statistics,
                    findings=phase_findings,
                )
            )

            # Accumulate findings so phase 7 quality_score check can read them
            ctx.metadata.setdefault("all_findings", []).extend(
                [f.model_dump() for f in phase_findings]
            )

            yield {
                "type": "phase_complete",
                "phase": phase,
                "name": PHASE_NAMES.get(phase, f"Phase {phase}"),
                "status": status.value,
                "summary": summary,
                "statistics": statistics,
            }

            if status == PhaseStatus.FAILED and phase in BLOCKING_PHASES:
                pipeline_stopped = True
                yield {
                    "type": "pipeline_error",
                    "phase": phase,
                    "message": f"Blokkerende fase {phase} gefaald — pipeline gestopt",
                }

        report_status = _report_status(phase_results)
        totals = _compute_totals(phase_results)
        report = ValidationReport(
            file=ctx.original_filename,
            generated_at=datetime.now(timezone.utc),
            status=report_status,
            summary=_build_summary(report_status),
            totals=totals,
            phases=phase_results,
        )

        yield {
            "type": "validation_complete",
            "report": report.model_dump(mode="json"),
        }

    def run(self, ctx: FileContext, config: CheckConfig) -> ValidationReport:
        """Synchronous wrapper — collects all events and returns the final report."""
        import asyncio

        async def _collect() -> ValidationReport:
            report = None
            async for event in self.run_stream(ctx, config):
                if event["type"] == "validation_complete":
                    report = ValidationReport(**event["report"])
            assert report is not None
            return report

        return asyncio.run(_collect())
