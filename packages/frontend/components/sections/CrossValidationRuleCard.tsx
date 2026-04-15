'use client';

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import type { CheckState } from '@/lib/types';

interface CrossValidationRuleCardProps {
  check: CheckState;
}

export default function CrossValidationRuleCard({
  check,
}: CrossValidationRuleCardProps) {
  const [expanded, setExpanded] = useState(false);

  const affectedRows = check.findings.reduce(
    (sum, f) => sum + f.rows.length,
    0
  );
  const totalAffected =
    (check.findings[0]?.details?.affected_count as number) ?? affectedRows;

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`bg-surface-container-lowest rounded-2xl p-4 border-l-4 ${
        check.status === 'passed'
          ? 'border-l-secondary-container'
          : check.status === 'failed'
          ? 'border-l-error'
          : check.status === 'warning'
          ? 'border-l-tertiary-fixed'
          : 'border-l-surface-container-high'
      }`}
    >
      <div
        className="flex items-center justify-between cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-center gap-3">
          {check.status === 'running' && (
            <span className="material-symbols-outlined text-primary text-sm animate-spin">
              progress_activity
            </span>
          )}
          {check.status === 'passed' && (
            <span className="material-symbols-outlined text-secondary text-sm">
              check_circle
            </span>
          )}
          {check.status === 'failed' && (
            <span className="material-symbols-outlined text-error text-sm">
              error
            </span>
          )}
          {check.status === 'warning' && (
            <span className="material-symbols-outlined text-tertiary text-sm">
              warning
            </span>
          )}
          <div>
            <p className="text-sm font-semibold text-on-surface">
              {check.name}
            </p>
            {check.findings.length > 0 && (
              <p className="text-xs text-on-surface-variant">
                {check.findings[0].description}
              </p>
            )}
          </div>
        </div>
        <div className="flex items-center gap-3">
          {check.status === 'passed' && (
            <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-secondary-fixed text-on-secondary-fixed">
              OK
            </span>
          )}
          {check.status === 'failed' && (
            <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-error-container text-on-error-container">
              {totalAffected} rijen
            </span>
          )}
          {check.status === 'warning' && (
            <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-tertiary-fixed text-tertiary-container">
              {totalAffected} rijen
            </span>
          )}
          {check.findings.length > 0 && (
            <span className="material-symbols-outlined text-on-surface-variant text-sm">
              {expanded ? 'expand_less' : 'expand_more'}
            </span>
          )}
        </div>
      </div>

      <AnimatePresence>
        {expanded && check.findings.length > 0 && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mt-3 space-y-2 overflow-hidden"
          >
            {check.findings.map((f, i) => (
              <div
                key={i}
                className={`text-xs rounded-lg px-3 py-2 ${
                  f.severity === 'ERROR'
                    ? 'bg-error-container/20 text-on-error-container'
                    : f.severity === 'WARNING'
                    ? 'bg-tertiary-fixed/20 text-tertiary'
                    : 'bg-primary-fixed-dim/20 text-primary'
                }`}
              >
                <p>{f.description}</p>
                {f.rows.length > 0 && (
                  <p className="mt-1 opacity-70">
                    Rijen: {f.rows.slice(0, 5).join(', ')}
                    {f.rows.length > 5 ? ` (+${f.rows.length - 5} meer)` : ''}
                  </p>
                )}
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
