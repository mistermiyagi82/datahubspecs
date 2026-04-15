'use client';

import { motion, AnimatePresence } from 'framer-motion';
import type { CheckState, PhaseResult, SectionStatus } from '@/lib/types';
import { getCheckInfo } from '@/lib/check-info';

interface Sectie1Props {
  checks: CheckState[];
  phases: Map<number, PhaseResult>;
  sectionStatus: SectionStatus;
}

function StatusIcon({ status }: { status: CheckState['status'] }) {
  switch (status) {
    case 'running':
      return (
        <span className="w-6 h-6 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
          <span className="material-symbols-outlined text-sm text-primary animate-spin">
            progress_activity
          </span>
        </span>
      );
    case 'passed':
      return (
        <span className="w-6 h-6 rounded-full bg-secondary-container/40 flex items-center justify-center flex-shrink-0">
          <span className="material-symbols-outlined text-sm text-secondary">
            check
          </span>
        </span>
      );
    case 'failed':
      return (
        <span className="w-6 h-6 rounded-full bg-error-container flex items-center justify-center flex-shrink-0">
          <span className="material-symbols-outlined text-sm text-error">
            close
          </span>
        </span>
      );
    case 'warning':
      return (
        <span className="w-6 h-6 rounded-full bg-tertiary-fixed/40 flex items-center justify-center flex-shrink-0">
          <span className="material-symbols-outlined text-sm text-tertiary">
            warning
          </span>
        </span>
      );
    case 'skipped':
      return (
        <span className="w-6 h-6 rounded-full bg-surface-container-high flex items-center justify-center flex-shrink-0">
          <span className="material-symbols-outlined text-sm text-outline">
            remove
          </span>
        </span>
      );
    default:
      return (
        <span className="w-6 h-6 rounded-full bg-surface-container-high flex items-center justify-center flex-shrink-0">
          <span className="material-symbols-outlined text-sm text-outline">
            schedule
          </span>
        </span>
      );
  }
}

function StatusBadge({ status }: { status: CheckState['status'] }) {
  switch (status) {
    case 'running':
      return (
        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-primary/10 text-primary">
          Analyseren...
        </span>
      );
    case 'passed':
      return (
        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-secondary-container/30 text-secondary">
          Geslaagd
        </span>
      );
    case 'failed':
      return (
        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-error-container text-on-error-container">
          Fout
        </span>
      );
    case 'warning':
      return (
        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-tertiary-fixed/50 text-tertiary-container">
          Waarschuwing
        </span>
      );
    case 'skipped':
      return (
        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-surface-container-high text-on-surface-variant">
          Overgeslagen
        </span>
      );
    default:
      return null;
  }
}

function SectionBadge({ status }: { status: SectionStatus }) {
  if (status === 'streaming') {
    return (
      <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary/10 text-primary animate-pulse">
        STREAMING
      </span>
    );
  }
  if (status === 'complete') {
    return (
      <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-secondary-container/30 text-secondary">
        GESLAAGD
      </span>
    );
  }
  if (status === 'error') {
    return (
      <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-error-container text-on-error-container">
        GEFAALD
      </span>
    );
  }
  return null;
}

function CheckRow({ check }: { check: CheckState }) {
  const info = getCheckInfo(check.check_id);
  const errorFindings = check.findings.filter((f) => f.severity === 'ERROR');
  const warningFindings = check.findings.filter((f) => f.severity === 'WARNING');

  return (
    <motion.div
      key={check.check_id}
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.2 }}
      className="flex flex-col"
    >
      <div className="flex items-start gap-3 py-2 px-3 rounded-xl transition-all duration-300">
        <div className="mt-0.5 flex-shrink-0">
          <StatusIcon status={check.status} />
        </div>
        <div className="flex-1 min-w-0">
          <span className="text-sm text-on-surface-variant">{check.name}</span>
          {info && (
            <p className="text-xs text-on-surface-variant/60 mt-0.5 leading-snug">
              {info.explanation}
            </p>
          )}
        </div>
        <StatusBadge status={check.status} />
      </div>
      {check.status === 'failed' &&
        errorFindings.map((f, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="ml-9 rounded-lg px-3 py-2 mt-1 bg-error-container/20"
          >
            <p className="text-xs text-on-error-container">{f.description}</p>
            {info?.advice && (
              <p className="text-xs text-on-error-container/70 mt-1">{info.advice}</p>
            )}
          </motion.div>
        ))}
      {check.status === 'warning' &&
        warningFindings.map((f, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="ml-9 rounded-lg px-3 py-2 mt-1 bg-tertiary-fixed/20"
          >
            <p className="text-xs text-tertiary">{f.description}</p>
            {info?.advice && (
              <p className="text-xs text-tertiary/70 mt-1">{info.advice}</p>
            )}
          </motion.div>
        ))}
    </motion.div>
  );
}

export default function Sectie1Bestandscontrole({
  checks,
  phases,
  sectionStatus,
}: Sectie1Props) {
  if (sectionStatus === 'hidden') return null;

  const phase1Checks = checks.filter((c) => c.phase === 1 && c.status !== 'skipped');
  const phase2Checks = checks.filter((c) => c.phase === 2 && c.status !== 'skipped');


  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
    >
      <div className="h-0.5 bg-gradient-to-r from-transparent via-outline-variant to-transparent mb-6" />

      <div className="flex items-center gap-3 mb-3">
        <h2 className="text-headline-lg">Bestandscontrole</h2>
        <SectionBadge status={sectionStatus} />
      </div>
      <p className="text-sm text-on-surface-variant mb-6 max-w-2xl">
        We controleren eerst of het bestand technisch in orde is. Denk aan de bestandsindeling,
        de tekencoding, het scheidingsteken en de structuur van de data. Dit zijn de basisvereisten
        — zonder dit kunnen we de inhoud niet analyseren.
      </p>

      <div className="space-y-2">
        {phase1Checks.length > 0 && (
          <p className="text-xs font-medium text-on-surface-variant uppercase tracking-widest mb-3">
            Fase 1 — Bestandscontrole
          </p>
        )}
        <AnimatePresence>
          {phase1Checks.map((check) => (
            <CheckRow key={check.check_id} check={check} />
          ))}
        </AnimatePresence>

        {phase2Checks.length > 0 && (
          <>
            <p className="text-xs font-medium text-on-surface-variant uppercase tracking-widest mb-3 mt-4">
              Fase 2 — Structuurherkenning
            </p>
            <AnimatePresence>
              {phase2Checks.map((check) => (
                <CheckRow key={check.check_id} check={check} />
              ))}
            </AnimatePresence>
          </>
        )}
      </div>

      {/* Summary banner */}
      {sectionStatus === 'complete' && (
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-6 bg-secondary-container/20 rounded-2xl p-4 flex items-center gap-3"
        >
          <span className="material-symbols-outlined text-secondary">
            check_circle
          </span>
          <p className="text-sm text-on-surface">
            Bestandscontrole voltooid.{' '}
            {phases.get(1)?.summary} {phases.get(2)?.summary}
          </p>
        </motion.div>
      )}

      {sectionStatus === 'error' && (
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-6 bg-error-container/20 rounded-2xl p-4 flex items-center gap-3"
        >
          <span className="material-symbols-outlined text-error">error</span>
          <p className="text-sm text-on-error-container">
            Bestandscontrole gefaald. Corrigeer het bestand en upload opnieuw.
          </p>
        </motion.div>
      )}
    </motion.div>
  );
}
