'use client';

import { useCallback, useState } from 'react';
import { motion } from 'framer-motion';
import type { ValidationReport, SectionStatus, Finding } from '@/lib/types';
import { getCheckInfo } from '@/lib/check-info';

interface Sectie5Props {
  report: ValidationReport | null;
  sectionStatus: SectionStatus;
}

function statusLabel(status: string): string {
  switch (status) {
    case 'APPROVED':
      return 'GOEDGEKEURD';
    case 'APPROVED_WITH_WARNINGS':
      return 'GOEDGEKEURD MET WAARSCHUWINGEN';
    case 'REJECTED':
      return 'AFGEKEURD';
    default:
      return status;
  }
}

function statusStyle(status: string): string {
  switch (status) {
    case 'APPROVED':
      return 'bg-secondary-fixed text-on-secondary-fixed';
    case 'APPROVED_WITH_WARNINGS':
      return 'bg-secondary-fixed text-on-secondary-fixed';
    case 'REJECTED':
      return 'bg-error-container text-on-error-container';
    default:
      return 'bg-surface-container-high text-on-surface-variant';
  }
}

const PHASE_LABELS: Record<number, string> = {
  1: 'Bestandscontrole',
  2: 'Structuurherkenning',
  3: 'Statistieken',
  4: 'Inhoudscontrole',
  5: 'Consistentiecontrole',
  6: 'Statistische analyse',
  7: 'AI-audit',
};

interface FindingRowProps {
  finding: Finding;
  phase: number;
}

function FindingRow({ finding, phase }: FindingRowProps) {
  const info = getCheckInfo(finding.check_id);
  const isError = finding.severity === 'ERROR';
  const isWarning = finding.severity === 'WARNING';

  return (
    <div className={`rounded-xl px-4 py-3 ${
      isError
        ? 'bg-error-container/15'
        : isWarning
        ? 'bg-tertiary-fixed/15'
        : 'bg-surface-container-low'
    }`}>
      <div className="flex items-start gap-2">
        <span className={`material-symbols-outlined text-sm mt-0.5 flex-shrink-0 ${
          isError ? 'text-error' : isWarning ? 'text-tertiary' : 'text-on-surface-variant'
        }`}>
          {isError ? 'error' : isWarning ? 'warning' : 'info'}
        </span>
        <div className="flex-1 min-w-0">
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <span className="text-xs font-medium text-on-surface-variant uppercase tracking-widest">
              {PHASE_LABELS[phase] ?? `Fase ${phase}`}
            </span>
            {finding.column && (
              <span className="px-1.5 py-0.5 bg-surface-container-high rounded text-xs font-medium text-on-surface-variant">
                {finding.column}
              </span>
            )}
          </div>
          <p className={`text-sm ${isError ? 'text-on-error-container' : isWarning ? 'text-tertiary' : 'text-on-surface-variant'}`}>
            {finding.description}
          </p>
          {info?.advice && (isError || isWarning) && (
            <p className="text-xs text-on-surface-variant/70 mt-1 leading-relaxed">
              {info.advice}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

export default function Sectie5Rapport({
  report,
  sectionStatus,
}: Sectie5Props) {
  if (sectionStatus === 'hidden' || !report) return null;

  const [showInfo, setShowInfo] = useState(false);

  const allFindings = report.phases.flatMap((phase) =>
    phase.findings.map((f) => ({ finding: f, phase: phase.phase }))
  );

  const errorFindings = allFindings.filter((f) => f.finding.severity === 'ERROR');
  const warningFindings = allFindings.filter((f) => f.finding.severity === 'WARNING');
  const infoFindings = allFindings.filter((f) => f.finding.severity === 'INFO');

  const handleDownload = useCallback(() => {
    const blob = new Blob([JSON.stringify(report, null, 2)], {
      type: 'application/json',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `rapport-${report.file.replace(/\.[^.]+$/, '')}-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }, [report]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="mt-10"
    >
      <div className="h-0.5 bg-gradient-to-r from-transparent via-outline-variant to-transparent mb-6" />

      <div className="flex items-center gap-3 mb-3">
        <h2 className="text-headline-lg">Rapport</h2>
      </div>
      <p className="text-sm text-on-surface-variant mb-6 max-w-2xl">
        Hier vind je een volledig overzicht van alle bevindingen. Fouten blokkeren verdere
        verwerking; waarschuwingen zijn aandachtspunten die besproken moeten worden. Download
        het rapport als bewijs of als gespreksonderwerp.
      </p>

      <div className="bg-surface-container-lowest rounded-2xl p-8 text-center shadow-ambient mb-6">
        <motion.div
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ duration: 0.5, type: 'spring' }}
          className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-full font-semibold text-sm mb-4 ${statusStyle(
            report.status
          )}`}
        >
          <span className="material-symbols-outlined text-lg">
            {report.status === 'REJECTED' ? 'cancel' : 'check_circle'}
          </span>
          {statusLabel(report.status)}
        </motion.div>

        <p className="text-on-surface-variant text-sm max-w-md mx-auto">
          {report.summary}
        </p>

        <div className="flex justify-center gap-8 mt-6">
          <div className="text-center">
            <p className="text-2xl font-bold text-error">
              {report.totals.errors}
            </p>
            <p className="text-xs text-on-surface-variant uppercase tracking-widest">
              Fouten
            </p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-tertiary">
              {report.totals.warnings}
            </p>
            <p className="text-xs text-on-surface-variant uppercase tracking-widest">
              Waarschuwingen
            </p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-primary">
              {report.totals.info}
            </p>
            <p className="text-xs text-on-surface-variant uppercase tracking-widest">
              Info
            </p>
          </div>
        </div>
      </div>

      {/* Full findings list */}
      {allFindings.length > 0 && (
        <div className="mb-6 space-y-6">
          {errorFindings.length > 0 && (
            <div>
              <p className="text-xs font-medium text-error uppercase tracking-widest mb-3 flex items-center gap-2">
                <span className="material-symbols-outlined text-sm">error</span>
                Fouten ({errorFindings.length})
              </p>
              <div className="space-y-2">
                {errorFindings.map((item, i) => (
                  <FindingRow key={i} finding={item.finding} phase={item.phase} />
                ))}
              </div>
            </div>
          )}

          {warningFindings.length > 0 && (
            <div>
              <p className="text-xs font-medium text-tertiary uppercase tracking-widest mb-3 flex items-center gap-2">
                <span className="material-symbols-outlined text-sm">warning</span>
                Waarschuwingen ({warningFindings.length})
              </p>
              <div className="space-y-2">
                {warningFindings.map((item, i) => (
                  <FindingRow key={i} finding={item.finding} phase={item.phase} />
                ))}
              </div>
            </div>
          )}

          {infoFindings.length > 0 && (
            <div>
              <button
                onClick={() => setShowInfo((v) => !v)}
                className="text-xs font-medium text-on-surface-variant uppercase tracking-widest mb-3 flex items-center gap-2 hover:text-primary transition-colors"
              >
                <span className="material-symbols-outlined text-sm">info</span>
                Informatief ({infoFindings.length})
                <span className="material-symbols-outlined text-sm">
                  {showInfo ? 'expand_less' : 'expand_more'}
                </span>
              </button>
              {showInfo && (
                <div className="space-y-2">
                  {infoFindings.map((item, i) => (
                    <FindingRow key={i} finding={item.finding} phase={item.phase} />
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Export bar */}
      <div className="flex flex-wrap gap-3 justify-center">
        <button
          onClick={handleDownload}
          className="bg-gradient-to-br from-primary to-primary-container text-on-primary text-sm font-medium px-5 py-2.5 rounded-full flex items-center gap-2"
        >
          <span className="material-symbols-outlined text-lg">download</span>
          Download rapport (JSON)
        </button>
        <button className="bg-surface-container-low text-on-surface-variant text-sm font-medium px-5 py-2.5 rounded-full flex items-center gap-2 hover:bg-surface-container-high transition-colors">
          <span className="material-symbols-outlined text-lg">refresh</span>
          Nieuw bestand valideren
        </button>
      </div>
    </motion.div>
  );
}
