'use client';

import { motion } from 'framer-motion';
import type { ColumnCard } from '@/lib/types';
import { getCheckInfo } from '@/lib/check-info';

interface ColumnValidationCardProps {
  card: ColumnCard;
  onClick: () => void;
}

function accentColor(status: ColumnCard['status']): string {
  switch (status) {
    case 'OK':
      return 'border-l-secondary-container';
    case 'WARNING':
      return 'border-l-tertiary-fixed';
    case 'ERROR':
      return 'border-l-error';
  }
}

function TypeBadge({ type }: { type: string }) {
  return (
    <span className="px-2 py-0.5 bg-surface-container-high rounded-full text-xs font-medium text-on-surface-variant">
      {type}
    </span>
  );
}

function StatusBadge({ status }: { status: ColumnCard['status'] }) {
  switch (status) {
    case 'OK':
      return (
        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-secondary-fixed text-on-secondary-fixed">
          OK
        </span>
      );
    case 'WARNING':
      return (
        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-tertiary-fixed text-tertiary-container">
          Waarschuwing
        </span>
      );
    case 'ERROR':
      return (
        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-error-container text-on-error-container">
          Fout
        </span>
      );
  }
}

export default function ColumnValidationCard({
  card,
  onClick,
}: ColumnValidationCardProps) {
  const errorCount = card.findings.filter((f) => f.severity === 'ERROR').length;
  const warningCount = card.findings.filter((f) => f.severity === 'WARNING').length;

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`bg-surface-container-lowest rounded-2xl p-4 cursor-pointer transition-colors hover:bg-surface-container-low/50 border-l-4 ${accentColor(
        card.status
      )}`}
      onClick={onClick}
    >
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="font-semibold text-sm text-on-surface">
            {card.name}
          </span>
          <TypeBadge type={card.detected_type} />
          {card.is_required && (
            <span className="text-xs text-on-surface-variant">verplicht</span>
          )}
        </div>
        <StatusBadge status={card.status} />
      </div>

      {/* Fill rate bar */}
      <div className="mb-3">
        <div className="flex justify-between text-xs text-on-surface-variant mb-1">
          <span>Vulgraad</span>
          <span>{(card.fill_rate * 100).toFixed(0)}%</span>
        </div>
        <div className="h-1.5 bg-surface-container-high rounded-full overflow-hidden">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${card.fill_rate * 100}%` }}
            transition={{ duration: 0.5 }}
            className={`h-full rounded-full ${
              card.fill_rate >= 0.95
                ? 'bg-secondary-container'
                : card.fill_rate >= 0.8
                ? 'bg-tertiary-fixed'
                : 'bg-error'
            }`}
          />
        </div>
      </div>

      {/* Finding details */}
      {card.findings.filter((f) => f.severity === 'ERROR').map((f, i) => {
        const info = getCheckInfo(f.check_id);
        return (
          <div key={`e-${i}`} className="mt-2 bg-error-container/15 rounded-lg px-3 py-2">
            <p className="text-xs text-on-error-container">{f.description}</p>
            {info?.advice && (
              <p className="text-xs text-on-error-container/70 mt-0.5">{info.advice}</p>
            )}
          </div>
        );
      })}
      {card.findings.filter((f) => f.severity === 'WARNING').map((f, i) => {
        const info = getCheckInfo(f.check_id);
        return (
          <div key={`w-${i}`} className="mt-2 bg-tertiary-fixed/15 rounded-lg px-3 py-2">
            <p className="text-xs text-tertiary">{f.description}</p>
            {info?.advice && (
              <p className="text-xs text-tertiary/70 mt-0.5">{info.advice}</p>
            )}
          </div>
        );
      })}
    </motion.div>
  );
}
