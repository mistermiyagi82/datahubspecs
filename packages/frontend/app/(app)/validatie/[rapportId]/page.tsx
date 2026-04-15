'use client'

import { useState, useEffect } from 'react'
import { useDashboard } from '@/lib/useDashboard'
import { buildColumnCards } from '@/lib/column-cards'
import { GlassHeader } from '@/components/shared/GlassHeader'
import { RapportSidebar } from '@/components/shared/RapportSidebar'
import Sectie1Bestandscontrole from '@/components/sections/Sectie1Bestandscontrole'
import Sectie2Veldcontrole from '@/components/sections/Sectie2Veldcontrole'
import Sectie3Kruiscontrole from '@/components/sections/Sectie3Kruiscontrole'
import Sectie4AIAudit from '@/components/sections/Sectie4AIAudit'
import Sectie5Rapport from '@/components/sections/Sectie5Rapport'
import FoutdetailsPanel from '@/components/sections/FoutdetailsPanel'
import type { ColumnCard, CheckConfig } from '@/lib/types'

const DEFAULT_CONFIG: CheckConfig = {}

interface RapportPageProps {
  params: { rapportId: string }
}

export default function RapportPage({ params }: RapportPageProps) {
  const { state, handleUpload } = useDashboard(params.rapportId)
  const [selectedColumn, setSelectedColumn] = useState<ColumnCard | null>(null)
  const [activeSectionNumber, setActiveSectionNumber] = useState<number | undefined>(undefined)

  const isLoading = state.connectionStatus === 'connecting' && !state.report
  const isError = state.connectionStatus === 'error' && !state.report

  // Track active section via IntersectionObserver
  useEffect(() => {
    const observers: IntersectionObserver[] = []
    const visibleSections = state.sections.filter((s) => s.status !== 'hidden')

    for (const section of visibleSections) {
      const el = document.getElementById(`section-${section.number}`)
      if (!el) continue
      const obs = new IntersectionObserver(
        (entries) => {
          for (const entry of entries) {
            if (entry.isIntersecting) {
              setActiveSectionNumber(section.number)
            }
          }
        },
        { rootMargin: '-40% 0px -40% 0px' }
      )
      obs.observe(el)
      observers.push(obs)
    }
    return () => observers.forEach((o) => o.disconnect())
  }, [state.sections])

  const checks = Array.from(state.checks.values())
  const hasSections = state.sections.some((s) => s.status !== 'hidden')
  const breadcrumb = state.report?.file ?? params.rapportId

  const columnCards = buildColumnCards(state.phases, DEFAULT_CONFIG)
  const columnCardMap = new Map(columnCards.map((c) => [c.name, c]))

  const handleColumnClick = (columnName: string) => {
    const card = columnCardMap.get(columnName)
    setSelectedColumn(card ?? null)
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-surface flex flex-col">
        <GlassHeader breadcrumb={breadcrumb} />
        <div className="flex items-center justify-center py-20">
          <svg
            className="animate-spin h-8 w-8 text-primary"
            viewBox="0 0 24 24"
            fill="none"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
            />
          </svg>
        </div>
      </div>
    )
  }

  if (isError) {
    return (
      <div className="min-h-screen bg-surface flex flex-col">
        <GlassHeader breadcrumb="Fout" />
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <span className="material-symbols-outlined text-5xl text-error mb-4">
            error
          </span>
          <h2 className="text-headline-lg text-on-surface mb-2">
            Rapport niet gevonden
          </h2>
          <p className="text-body-lg text-on-surface-variant">
            Het rapport kon niet worden geladen.
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-surface flex flex-col">
      <GlassHeader breadcrumb={breadcrumb} />

      <div className="flex flex-1">
        <main className="flex-1 px-6 py-6 max-w-5xl mx-auto w-full">
          {/* Section 1: Bestandscontrole */}
          {state.sections[0].status !== 'hidden' && (
            <div id="section-1">
              <Sectie1Bestandscontrole
                checks={checks}
                phases={state.phases}
                sectionStatus={state.sections[0].status}
              />
            </div>
          )}

          {/* Section 2: Veldcontrole */}
          {state.sections[1].status !== 'hidden' && (
            <div id="section-2">
              <Sectie2Veldcontrole
                checks={checks}
                phases={state.phases}
                sectionStatus={state.sections[1].status}
                config={DEFAULT_CONFIG}
                onColumnClick={handleColumnClick}
              />
            </div>
          )}

          {/* Section 3: Kruiscontrole */}
          {state.sections[2].status !== 'hidden' && (
            <div id="section-3">
              <Sectie3Kruiscontrole
                checks={checks}
                sectionStatus={state.sections[2].status}
              />
            </div>
          )}

          {/* Section 4: AI-Audit */}
          {state.sections[3].status !== 'hidden' && (
            <div id="section-4">
              <Sectie4AIAudit
                checks={checks}
                phases={state.phases}
                sectionStatus={state.sections[3].status}
              />
            </div>
          )}

          {/* Section 5: Rapport */}
          {state.sections[4].status !== 'hidden' && (
            <div id="section-5">
              <Sectie5Rapport
                report={state.report}
                sectionStatus={state.sections[4].status}
              />
            </div>
          )}
        </main>

        {/* Right sidebar — persistent Rapport panel */}
        {hasSections && (
          <aside className="hidden xl:block w-72 shrink-0 sticky top-14 self-start pt-6 pr-4 overflow-y-auto max-h-[calc(100vh-3.5rem)]">
            <RapportSidebar
              phases={state.phases}
              sections={state.sections}
              report={state.report}
              activeSectionNumber={activeSectionNumber}
            />
          </aside>
        )}
      </div>

      <FoutdetailsPanel
        column={selectedColumn}
        onClose={() => setSelectedColumn(null)}
      />
    </div>
  )
}
