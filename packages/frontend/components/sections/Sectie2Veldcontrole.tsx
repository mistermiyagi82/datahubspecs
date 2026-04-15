'use client';

import { useState, useMemo } from 'react';
import { motion } from 'framer-motion';
import type { ColumnCard, SectionStatus, CheckState, PhaseResult, CheckConfig } from '@/lib/types';
import { buildColumnCards } from '@/lib/column-cards';
import ColumnValidationCard from './ColumnValidationCard';

interface Sectie2Props {
  checks: CheckState[];
  phases: Map<number, PhaseResult>;
  sectionStatus: SectionStatus;
  config: CheckConfig;
  onColumnClick: (columnName: string) => void;
}

export default function Sectie2Veldcontrole({
  checks,
  phases,
  sectionStatus,
  config,
  onColumnClick,
}: Sectie2Props) {
  if (sectionStatus === 'hidden') return null;

  const columnCards = useMemo(
    () => buildColumnCards(phases, config),
    [phases, config]
  );

  const okCount = columnCards.filter((c) => c.status === 'OK').length;
  const warnCount = columnCards.filter((c) => c.status === 'WARNING').length;
  const errCount = columnCards.filter((c) => c.status === 'ERROR').length;

  const phase2Stats = phases.get(2)?.statistics ?? {};

  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="mt-10"
    >
      <div className="h-0.5 bg-gradient-to-r from-transparent via-outline-variant to-transparent mb-6" />

      <div className="flex items-center gap-3 mb-2">
        <h2 className="text-headline-lg">Veldcontrole</h2>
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
        Hier kijken we naar elke kolom afzonderlijk. We meten hoe volledig de data is, welk
        datatype er in zit en of de waarden consistent zijn. Een kolom met 100% vulgraad maar
        inconsistente spelling telt ook als aandachtspunt.
      </p>

      {/* File info banner */}
      <div className="bg-surface-container-lowest rounded-2xl p-4 flex flex-wrap items-center gap-4 mb-6 shadow-ambient">
        <span className="material-symbols-outlined text-primary text-lg">
          table_chart
        </span>
        {phase2Stats.row_count != null && (
          <span className="text-xs text-on-surface-variant bg-surface-container-high px-2 py-0.5 rounded-full">
            {Number(phase2Stats.row_count).toLocaleString('nl-NL')} rijen
          </span>
        )}
        {phase2Stats.column_count != null && (
          <span className="text-xs text-on-surface-variant bg-surface-container-high px-2 py-0.5 rounded-full">
            {String(phase2Stats.column_count)} kolommen
          </span>
        )}
        <span className="text-xs font-medium text-secondary bg-secondary-container/30 px-2 py-0.5 rounded-full">
          Structurele check geslaagd
        </span>
      </div>

      {/* Column cards */}
      <div className="space-y-3">
        {columnCards.length > 0 ? (
          columnCards.map((card) => (
            <ColumnValidationCard
              key={card.name}
              card={card}
              onClick={() => onColumnClick(card.name)}
            />
          ))
        ) : (
          // Skeleton cards while waiting for phase 3 data
          Array.from({ length: 5 }).map((_, i) => (
            <div
              key={i}
              className="bg-surface-container-lowest rounded-2xl p-4 border-l-4 border-l-surface-container-high"
            >
              <div className="flex items-center gap-3 mb-3">
                <div className="h-4 w-24 bg-surface-container-high rounded animate-pulse" />
                <div className="h-4 w-12 bg-surface-container-high rounded animate-pulse" />
              </div>
              <div className="h-1.5 bg-surface-container-high rounded-full animate-pulse" />
            </div>
          ))
        )}
      </div>

      {/* Summary footer */}
      {columnCards.length > 0 && (
        <div className="sticky bottom-0 mt-6 bg-surface-container-lowest/95 backdrop-blur-sm rounded-2xl p-4 flex items-center justify-between shadow-ambient">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-secondary-container" />
              <span className="text-sm font-medium">{okCount}</span>
              <span className="text-xs text-on-surface-variant">OK</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-tertiary-fixed" />
              <span className="text-sm font-medium">{warnCount}</span>
              <span className="text-xs text-on-surface-variant">
                Waarschuwing
              </span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-3 rounded-full bg-error" />
              <span className="text-sm font-medium">{errCount}</span>
              <span className="text-xs text-on-surface-variant">Fout</span>
            </div>
          </div>
          <button className="text-xs text-on-surface-variant hover:text-primary transition-colors">
            Bestand corrigeren
          </button>
        </div>
      )}
    </motion.div>
  );
}
