'use client';

import { motion } from 'framer-motion';
import type { CheckState, SectionStatus, PhaseResult } from '@/lib/types';

interface Sectie4Props {
  checks: CheckState[];
  phases: Map<number, PhaseResult>;
  sectionStatus: SectionStatus;
}

export default function Sectie4AIAudit({
  checks,
  sectionStatus,
}: Sectie4Props) {
  if (sectionStatus === 'hidden') return null;

  // Extract AI narrative from the semantic columns check findings
  const semanticCheck = checks.find((c) => c.check_id === '7.1');
  const narrativeFinding = semanticCheck?.findings
    .find((f) => (f.details?.narrative as string | undefined))
    ?? semanticCheck?.findings[0];
  const aiNarrative = (narrativeFinding?.details?.narrative as string | undefined)
    ?? narrativeFinding?.description;

  // Statistical outlier findings from phase 6
  const outlierFindings = checks
    .filter((c) => c.phase === 6)
    .flatMap((c) => c.findings)
    .filter((f) => f.severity === 'WARNING' || f.severity === 'INFO');

  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="mt-10"
    >
      <div className="h-0.5 bg-gradient-to-r from-transparent via-outline-variant to-transparent mb-6" />

      <div className="flex items-center gap-3 mb-3">
        <h2 className="text-headline-lg">AI-Audit</h2>
        {sectionStatus === 'streaming' && (
          <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary/10 text-primary animate-pulse">
            STREAMING
          </span>
        )}
        {sectionStatus === 'complete' && (
          <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-secondary-container/30 text-secondary">
            VOLTOOID
          </span>
        )}
      </div>
      <p className="text-sm text-on-surface-variant mb-6 max-w-2xl">
        Onze AI bekijkt de kolomnamen en voorbeeldwaarden en stelt vragen die een accountant ook
        zou stellen. Geen technische controles, maar betekenisvolle observaties over de data —
        ideaal als startpunt voor een gesprek met de klant.
      </p>

      {/* AI narrative — full width */}
      {aiNarrative ? (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="bg-surface-container-lowest rounded-2xl p-6 shadow-ambient border-l-4 border-l-primary/30"
        >
          <div className="flex items-center gap-2 mb-4">
            <span className="material-symbols-outlined text-primary text-lg">
              auto_awesome
            </span>
            <span className="text-xs font-medium text-on-surface-variant uppercase tracking-widest">
              AI-observatie
            </span>
          </div>
          <p className="text-sm text-on-surface leading-relaxed whitespace-pre-line">
            {aiNarrative}
          </p>
        </motion.div>
      ) : semanticCheck?.status === 'running' ? (
        <div className="bg-surface-container-lowest rounded-2xl p-6 shadow-ambient border-l-4 border-l-primary/30">
          <div className="flex items-center gap-2 mb-4">
            <span className="material-symbols-outlined text-primary text-lg animate-spin">
              progress_activity
            </span>
            <span className="text-xs font-medium text-on-surface-variant uppercase tracking-widest">
              AI analyseert...
            </span>
          </div>
          <div className="space-y-2">
            <div className="h-4 bg-surface-container-high rounded animate-pulse w-full" />
            <div className="h-4 bg-surface-container-high rounded animate-pulse w-5/6" />
            <div className="h-4 bg-surface-container-high rounded animate-pulse w-4/6" />
          </div>
        </div>
      ) : (
        <div className="bg-surface-container-lowest rounded-2xl p-6 shadow-ambient border-l-4 border-l-surface-container-high">
          <p className="text-sm text-on-surface-variant">
            AI-analyse niet beschikbaar — controleer of ANTHROPIC_API_KEY is ingesteld.
          </p>
        </div>
      )}

      {/* Statistical outlier findings (supporting detail) */}
      {outlierFindings.length > 0 && (
        <div className="mt-4 space-y-2">
          <p className="text-xs font-medium text-on-surface-variant uppercase tracking-widest">
            Statistische bevindingen
          </p>
          {outlierFindings.map((f, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: -4 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
              className="flex items-start gap-2 bg-surface-container-low rounded-xl px-3 py-2"
            >
              <span className="material-symbols-outlined text-tertiary text-sm mt-0.5 flex-shrink-0">
                insights
              </span>
              <span className="text-xs text-on-surface-variant leading-relaxed">
                {f.description}
                {f.column && (
                  <span className="ml-1 px-1.5 py-0.5 bg-surface-container-high rounded text-xs font-medium">
                    {f.column}
                  </span>
                )}
              </span>
            </motion.div>
          ))}
        </div>
      )}
    </motion.div>
  );
}
