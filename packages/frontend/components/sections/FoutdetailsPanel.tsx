'use client';

import { motion, AnimatePresence } from 'framer-motion';
import type { ColumnCard, Finding } from '@/lib/types';

interface FoutdetailsPanelProps {
  column: ColumnCard | null;
  onClose: () => void;
}

function SeverityIcon({ severity }: { severity: Finding['severity'] }) {
  switch (severity) {
    case 'ERROR':
      return (
        <span className="material-symbols-outlined text-error text-sm">
          error
        </span>
      );
    case 'WARNING':
      return (
        <span className="material-symbols-outlined text-tertiary text-sm">
          warning
        </span>
      );
    case 'INFO':
      return (
        <span className="material-symbols-outlined text-primary text-sm">
          info
        </span>
      );
  }
}

function severityBg(severity: Finding['severity']): string {
  switch (severity) {
    case 'ERROR':
      return 'bg-error-container/20';
    case 'WARNING':
      return 'bg-tertiary-fixed/20';
    case 'INFO':
      return 'bg-primary-fixed-dim/10';
  }
}

export default function FoutdetailsPanel({
  column,
  onClose,
}: FoutdetailsPanelProps) {
  const isOpen = column !== null;

  const grouped: Record<string, Finding[]> = {};
  if (column) {
    for (const f of column.findings) {
      const key = f.severity;
      if (!grouped[key]) grouped[key] = [];
      grouped[key].push(f);
    }
  }

  const severityOrder: Finding['severity'][] = ['ERROR', 'WARNING', 'INFO'];

  return (
    <AnimatePresence>
      {isOpen && column && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-on-surface/20 z-40"
            onClick={onClose}
          />

          {/* Panel */}
          <motion.div
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', damping: 30, stiffness: 300 }}
            className="fixed right-0 top-0 h-full w-[480px] max-w-full bg-surface z-50 overflow-y-auto"
          >
            <div className="p-6">
              {/* Header */}
              <div className="flex items-center justify-between mb-6">
                <div>
                  <h2 className="text-headline-lg text-on-surface">
                    Foutdetails
                  </h2>
                  <p className="text-sm text-on-surface-variant">
                    {column.name}
                  </p>
                </div>
                <button
                  onClick={onClose}
                  className="p-2 hover:bg-surface-container-low rounded-full transition-colors"
                >
                  <span className="material-symbols-outlined text-on-surface-variant">
                    close
                  </span>
                </button>
              </div>

              {/* Column info */}
              <div className="bg-surface-container-low rounded-2xl p-4 mb-6">
                <div className="grid grid-cols-2 gap-3 text-sm">
                  <div>
                    <span className="text-on-surface-variant">Type</span>
                    <p className="font-medium text-on-surface">
                      {column.detected_type}
                    </p>
                  </div>
                  <div>
                    <span className="text-on-surface-variant">Vulgraad</span>
                    <p className="font-medium text-on-surface">
                      {(column.fill_rate * 100).toFixed(0)}%
                    </p>
                  </div>
                  <div>
                    <span className="text-on-surface-variant">Uniciteit</span>
                    <p className="font-medium text-on-surface">
                      {(column.uniqueness * 100).toFixed(0)}%
                    </p>
                  </div>
                  <div>
                    <span className="text-on-surface-variant">Status</span>
                    <p className="font-medium text-on-surface">
                      {column.status}
                    </p>
                  </div>
                </div>
              </div>

              {/* Findings grouped by severity */}
              {column.findings.length === 0 ? (
                <div className="text-center py-8">
                  <span className="material-symbols-outlined text-4xl text-secondary-container mb-2">
                    check_circle
                  </span>
                  <p className="text-sm text-on-surface-variant">
                    Geen bevindingen voor deze kolom
                  </p>
                </div>
              ) : (
                <div className="space-y-6">
                  {severityOrder.map((severity) => {
                    const findings = grouped[severity];
                    if (!findings || findings.length === 0) return null;

                    return (
                      <div key={severity}>
                        <h3 className="text-xs font-medium text-on-surface-variant uppercase tracking-widest mb-3">
                          {severity === 'ERROR'
                            ? 'Fouten'
                            : severity === 'WARNING'
                            ? 'Waarschuwingen'
                            : 'Informatie'}
                          {' '}
                          ({findings.length})
                        </h3>
                        <div className="space-y-3">
                          {findings.map((f, i) => (
                            <div
                              key={i}
                              className={`rounded-2xl p-4 ${severityBg(
                                f.severity
                              )}`}
                            >
                              <div className="flex items-start gap-2 mb-2">
                                <SeverityIcon severity={f.severity} />
                                <p className="text-sm font-medium text-on-surface">
                                  {f.description}
                                </p>
                              </div>

                              {f.rows.length > 0 && (
                                <div className="ml-6">
                                  <p className="text-xs text-on-surface-variant mb-1">
                                    Betrokken rijen ({f.rows.length}):
                                  </p>
                                  <p className="text-xs font-mono text-on-surface-variant">
                                    {f.rows.slice(0, 10).join(', ')}
                                    {f.rows.length > 10
                                      ? ` ... (+${f.rows.length - 10} meer)`
                                      : ''}
                                  </p>
                                </div>
                              )}

                              {Object.keys(f.details).length > 0 && (
                                <div className="ml-6 mt-2">
                                  {Object.entries(f.details).map(
                                    ([key, value]) => (
                                      <p
                                        key={key}
                                        className="text-xs text-on-surface-variant"
                                      >
                                        <span className="font-medium">
                                          {key}:
                                        </span>{' '}
                                        {typeof value === 'object'
                                          ? JSON.stringify(value)
                                          : String(value)}
                                      </p>
                                    )
                                  )}
                                </div>
                              )}
                            </div>
                          ))}
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Action bar */}
              <div className="mt-8 flex gap-3">
                <button
                  onClick={onClose}
                  className="flex-1 bg-surface-container-low text-on-surface-variant text-sm font-medium px-4 py-2.5 rounded-full hover:bg-surface-container-high transition-colors"
                >
                  Terug naar overzicht
                </button>
              </div>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
