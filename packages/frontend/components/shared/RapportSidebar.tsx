'use client';

import { useEffect, useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import type { PhaseResult, SectionInfo, ValidationReport, PhaseStatus } from '@/lib/types';

// ── Animated score counter (cubic ease-out) ──────────────────────────────────
function AnimatedScore({ target }: { target: number }) {
  const [current, setCurrent] = useState(0);

  useEffect(() => {
    if (target <= 0) return;
    let frame: number;
    const duration = 1500;
    const start = performance.now();

    function tick(now: number) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setCurrent(Math.round(eased * target));
      if (progress < 1) frame = requestAnimationFrame(tick);
    }

    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [target]);

  return <>{current}</>;
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function scoreColor(score: number) {
  if (score >= 80) return 'text-secondary';
  if (score >= 60) return 'text-tertiary';
  return 'text-error';
}

function scoreLabel(score: number) {
  if (score >= 80) return 'Goede datakwaliteit';
  if (score >= 60) return 'Matige datakwaliteit';
  return 'Lage datakwaliteit';
}

function sectionAccent(section: SectionInfo) {
  if (section.status === 'streaming') return 'border-l-primary';
  if (section.status === 'error') return 'border-l-error';
  if (section.status === 'complete') {
    if (section.phaseStatuses.some((s: PhaseStatus) => s === 'FAILED')) return 'border-l-error';
    if (section.phaseStatuses.some((s: PhaseStatus) => s === 'WARNINGS')) return 'border-l-tertiary-container';
    return 'border-l-secondary-container';
  }
  return 'border-l-surface-container-high';
}

function StatusPill({ section }: { section: SectionInfo }) {
  if (section.status === 'streaming') {
    return (
      <span className="px-1.5 py-0.5 rounded-full text-xs font-medium bg-primary/10 text-primary animate-pulse">
        LOOPT
      </span>
    );
  }
  if (section.status === 'error' || section.phaseStatuses.some((s) => s === 'FAILED')) {
    return (
      <span className="px-1.5 py-0.5 rounded-full text-xs font-medium bg-error-container text-on-error-container">
        FOUT
      </span>
    );
  }
  if (section.status === 'complete') {
    if (section.phaseStatuses.some((s) => s === 'WARNINGS')) {
      return (
        <span className="px-1.5 py-0.5 rounded-full text-xs font-medium bg-tertiary-fixed/50 text-tertiary-container">
          LET OP
        </span>
      );
    }
    return (
      <span className="px-1.5 py-0.5 rounded-full text-xs font-medium bg-secondary-container/30 text-secondary">
        OK
      </span>
    );
  }
  return null;
}

function Skeleton({ w = 'w-16' }: { w?: string }) {
  return <span className={`${w} h-3.5 bg-surface-container-high rounded animate-pulse inline-block`} />;
}

function countFindings(phases: Map<number, PhaseResult>, phaseNums: number[]) {
  let errors = 0, warnings = 0;
  for (const n of phaseNums) {
    const findings = phases.get(n)?.findings ?? [];
    for (const f of findings) {
      if (f.severity === 'ERROR') errors++;
      else if (f.severity === 'WARNING') warnings++;
    }
  }
  return { errors, warnings };
}

// ── Section card content ──────────────────────────────────────────────────────
function SectionCardContent({
  section,
  phases,
  report,
}: {
  section: SectionInfo;
  phases: Map<number, PhaseResult>;
  report: ValidationReport | null;
}) {
  const streaming = section.status === 'streaming';

  if (section.number === 1) {
    const p1 = phases.get(1)?.statistics ?? {};
    const p2 = phases.get(2)?.statistics ?? {};
    const { errors, warnings } = countFindings(phases, [1, 2]);
    return (
      <div className="space-y-2 text-xs">
        <div className="flex justify-between">
          <span className="text-on-surface-variant">Encoding</span>
          {p1.encoding ? <span className="font-medium text-on-surface">{p1.encoding as string}</span> : <Skeleton />}
        </div>
        <div className="flex justify-between">
          <span className="text-on-surface-variant">Scheidingsteken</span>
          {p1.delimiter ? <span className="font-medium text-on-surface">{p1.delimiter as string}</span> : <Skeleton />}
        </div>
        <div className="flex justify-between">
          <span className="text-on-surface-variant">Rijen</span>
          {p2.row_count ? (
            <span className="font-medium text-on-surface">{Number(p2.row_count).toLocaleString('nl-NL')}</span>
          ) : <Skeleton />}
        </div>
        <div className="flex justify-between">
          <span className="text-on-surface-variant">Kolommen</span>
          {p2.column_count ? <span className="font-medium text-on-surface">{String(p2.column_count)}</span> : <Skeleton />}
        </div>
        {section.status === 'complete' && (errors > 0 || warnings > 0) && (
          <div className="pt-1 flex gap-2">
            {errors > 0 && <span className="text-error">{errors} fout{errors !== 1 ? 'en' : ''}</span>}
            {warnings > 0 && <span className="text-tertiary">{warnings} waarschuwing{warnings !== 1 ? 'en' : ''}</span>}
          </div>
        )}
      </div>
    );
  }

  if (section.number === 2) {
    const p2 = phases.get(2)?.statistics ?? {};
    const { errors, warnings } = countFindings(phases, [3, 4]);
    const columnCount = p2.column_count ? Number(p2.column_count) : null;
    return (
      <div className="space-y-2 text-xs">
        <div className="flex justify-between">
          <span className="text-on-surface-variant">Kolommen</span>
          {columnCount !== null ? <span className="font-medium text-on-surface">{columnCount}</span> : <Skeleton />}
        </div>
        {section.status === 'complete' ? (
          <div className="flex justify-between">
            <span className="text-on-surface-variant">Bevindingen</span>
            <span className={errors > 0 ? 'font-medium text-error' : warnings > 0 ? 'font-medium text-tertiary' : 'font-medium text-secondary'}>
              {errors > 0 ? `${errors} fout${errors !== 1 ? 'en' : ''}` : warnings > 0 ? `${warnings} waarschuwing${warnings !== 1 ? 'en' : ''}` : 'Geen'}
            </span>
          </div>
        ) : streaming ? (
          <div className="flex justify-between">
            <span className="text-on-surface-variant">Bevindingen</span>
            <Skeleton />
          </div>
        ) : null}
      </div>
    );
  }

  if (section.number === 3) {
    const { errors, warnings } = countFindings(phases, [5]);
    const phase5 = phases.get(5);
    const checked = phase5 ? (phase5.findings.length > 0 || phase5.status !== 'SKIPPED' ? '2 regels' : null) : null;
    return (
      <div className="space-y-2 text-xs">
        {section.status === 'complete' ? (
          <>
            <div className="flex justify-between">
              <span className="text-on-surface-variant">Fouten</span>
              <span className={`font-medium ${errors > 0 ? 'text-error' : 'text-on-surface'}`}>{errors}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-on-surface-variant">Waarschuwingen</span>
              <span className={`font-medium ${warnings > 0 ? 'text-tertiary' : 'text-on-surface'}`}>{warnings}</span>
            </div>
          </>
        ) : streaming ? (
          <div className="flex justify-between">
            <span className="text-on-surface-variant">Regels</span>
            <Skeleton />
          </div>
        ) : null}
      </div>
    );
  }

  if (section.number === 4) {
    const semanticDone = section.status === 'complete';
    const systemFlagged = phases.get(7)?.statistics?.system_flagged_count as number | undefined;
    const aiAddressed = phases.get(7)?.statistics?.columns_addressed_count as number | undefined;

    if (semanticDone && systemFlagged !== undefined) {
      return (
        <div className="space-y-2 text-xs">
          <div className="flex justify-between">
            <span className="text-on-surface-variant">Gemarkeerd</span>
            <span className={`font-medium ${systemFlagged > 0 ? 'text-tertiary' : 'text-on-surface'}`}>
              {systemFlagged} kolom{systemFlagged !== 1 ? 'men' : ''}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-on-surface-variant">Door AI toegelicht</span>
            <span className={`font-medium ${
              aiAddressed === systemFlagged && systemFlagged > 0
                ? 'text-secondary'
                : (aiAddressed ?? 0) > 0
                ? 'text-tertiary'
                : 'text-on-surface-variant'
            }`}>
              {aiAddressed ?? 0} / {systemFlagged}
            </span>
          </div>
        </div>
      );
    }
    if (semanticDone) {
      // Phase 7 done but no phase-6 flags — just show AI completed
      return (
        <div className="text-xs text-secondary font-medium">AI-analyse voltooid</div>
      );
    }
    if (streaming) {
      return (
        <div className="flex items-center gap-2 text-xs text-on-surface-variant">
          <span className="material-symbols-outlined text-primary text-sm animate-spin">progress_activity</span>
          AI analyseert...
        </div>
      );
    }
    return null;
  }

  if (section.number === 5) {
    const qualityScore = (phases.get(7)?.statistics?.quality_score as number) ?? 0;
    if (qualityScore > 0) {
      return (
        <div className="space-y-3">
          <div className="text-center py-1">
            <p className={`text-4xl font-bold leading-none mb-1 ${scoreColor(qualityScore)}`}>
              <AnimatedScore target={qualityScore} />
            </p>
            <p className="text-xs text-on-surface-variant">{scoreLabel(qualityScore)}</p>
          </div>
          {report && (
            <div className="space-y-1.5 text-xs pt-1 border-t border-outline-variant/30">
              <div className="flex justify-between">
                <span className="text-on-surface-variant">Fouten</span>
                <span className={`font-semibold ${report.totals.errors > 0 ? 'text-error' : 'text-on-surface'}`}>
                  {report.totals.errors}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-on-surface-variant">Waarschuwingen</span>
                <span className={`font-semibold ${report.totals.warnings > 0 ? 'text-tertiary' : 'text-on-surface'}`}>
                  {report.totals.warnings}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-on-surface-variant">Info</span>
                <span className="font-semibold text-on-surface">{report.totals.info}</span>
              </div>
            </div>
          )}
        </div>
      );
    }
    if (streaming && !report) {
      return (
        <div className="flex items-center gap-2 text-xs text-on-surface-variant">
          <span className="material-symbols-outlined text-primary text-sm animate-spin">progress_activity</span>
          Rapport wordt opgesteld...
        </div>
      );
    }
    if (report) {
      return (
        <div className="space-y-2 text-xs">
          <div className="flex justify-between">
            <span className="text-on-surface-variant">Fouten</span>
            <span className={`font-semibold ${report.totals.errors > 0 ? 'text-error' : 'text-on-surface'}`}>
              {report.totals.errors}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-on-surface-variant">Waarschuwingen</span>
            <span className={`font-semibold ${report.totals.warnings > 0 ? 'text-tertiary' : 'text-on-surface'}`}>
              {report.totals.warnings}
            </span>
          </div>
          <div className="flex justify-between">
            <span className="text-on-surface-variant">Info</span>
            <span className="font-semibold text-on-surface">{report.totals.info}</span>
          </div>
        </div>
      );
    }
    return null;
  }

  return null;
}

// ── Props ─────────────────────────────────────────────────────────────────────
interface RapportSidebarProps {
  phases: Map<number, PhaseResult>;
  sections: SectionInfo[];
  report: ValidationReport | null;
  activeSectionNumber?: number;
}

// ── Main component ────────────────────────────────────────────────────────────
export function RapportSidebar({ phases, sections, report, activeSectionNumber }: RapportSidebarProps) {
  const scrollTo = useCallback((sectionNumber: number) => {
    document.getElementById(`section-${sectionNumber}`)
      ?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, []);

  const visibleSections = sections.filter((s) => s.status !== 'hidden');

  return (
    <div className="flex flex-col gap-3">
      <AnimatePresence>
        {visibleSections.map((section, i) => {
          const isActive = section.number === activeSectionNumber;
          const isRapport = section.number === 5;

          return (
            <motion.button
              key={section.number}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: i * 0.05 }}
              onClick={() => scrollTo(section.number)}
              className={`w-full text-left rounded-2xl border-l-4 transition-all duration-200 ${
                isRapport ? 'p-5' : 'p-4'
              } ${
                isActive
                  ? `bg-surface-container ${sectionAccent(section)} shadow-sm`
                  : `bg-surface-container-low ${sectionAccent(section)} hover:bg-surface-container`
              }`}
            >
              {/* Header row */}
              <div className="flex items-center justify-between mb-2">
                <span className={`font-semibold ${isRapport ? 'text-sm' : 'text-xs'} text-on-surface`}>
                  {section.label}
                </span>
                <StatusPill section={section} />
              </div>

              {/* Rapport card: show verdict prominently */}
              {isRapport && report && (
                <div className="mb-3">
                  <span className={`text-xs font-medium ${
                    report.status === 'REJECTED'
                      ? 'text-error'
                      : report.status === 'APPROVED_WITH_WARNINGS'
                      ? 'text-tertiary'
                      : 'text-secondary'
                  }`}>
                    {report.status === 'APPROVED' && 'Goedgekeurd'}
                    {report.status === 'APPROVED_WITH_WARNINGS' && 'Goedgekeurd met waarschuwingen'}
                    {report.status === 'REJECTED' && 'Afgekeurd'}
                  </span>
                </div>
              )}

              {/* Section-specific content */}
              <SectionCardContent section={section} phases={phases} report={report} />
            </motion.button>
          );
        })}
      </AnimatePresence>
    </div>
  );
}
