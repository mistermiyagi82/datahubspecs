'use client';

import { motion } from 'framer-motion';
import type { CheckState, SectionStatus } from '@/lib/types';
import CrossValidationRuleCard from './CrossValidationRuleCard';

interface Sectie3Props {
  checks: CheckState[];
  sectionStatus: SectionStatus;
}

export default function Sectie3Kruiscontrole({
  checks,
  sectionStatus,
}: Sectie3Props) {
  if (sectionStatus === 'hidden') return null;

  const phase5Checks = checks.filter((c) => c.phase === 5);

  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="mt-10"
    >
      <div className="h-0.5 bg-gradient-to-r from-transparent via-outline-variant to-transparent mb-6" />

      <div className="flex items-center gap-3 mb-2">
        <h2 className="text-headline-lg">Kruiscontrole</h2>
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
        De kruiscontrole kijkt naar de samenhang tussen kolommen. Klopt het dat een begindatum
        altijd vóór een einddatum ligt? Zijn de bedragen en aantallen met elkaar in lijn? Dit zijn
        fouten die je per kolom niet ziet, maar die in combinatie wel opvallen.
      </p>

      <div className="space-y-3">
        {phase5Checks.map((check) => (
          <CrossValidationRuleCard key={check.check_id} check={check} />
        ))}
      </div>
    </motion.div>
  );
}
