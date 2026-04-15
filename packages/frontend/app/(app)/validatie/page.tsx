'use client'

import { useState, useEffect, useRef, useReducer } from 'react'
import { useRouter } from 'next/navigation'
import { useDashboard } from '@/lib/useDashboard'
import { generateMockEvents } from '@/lib/mock-data'
import { dashboardReducer, initialDashboardState } from '@/lib/reducer'
import { buildColumnCards } from '@/lib/column-cards'
import { GlassHeader } from '@/components/shared/GlassHeader'
import { RapportSidebar } from '@/components/shared/RapportSidebar'
import UploadZone from '@/components/sections/UploadZone'
import Sectie1Bestandscontrole from '@/components/sections/Sectie1Bestandscontrole'
import Sectie2Veldcontrole from '@/components/sections/Sectie2Veldcontrole'
import Sectie3Kruiscontrole from '@/components/sections/Sectie3Kruiscontrole'
import Sectie4AIAudit from '@/components/sections/Sectie4AIAudit'
import Sectie5Rapport from '@/components/sections/Sectie5Rapport'
import FoutdetailsPanel from '@/components/sections/FoutdetailsPanel'
import type { ColumnCard, CheckConfig, DashboardState } from '@/lib/types'

const MOCK_MODE = process.env.NEXT_PUBLIC_MOCK_SSE === 'true'

// Empty config — no required columns configured by default
const DEFAULT_CONFIG: CheckConfig = {}

// ── Mock hook: drives state from generateMockEvents() ───────────────────────
function useMockDashboard() {
  const [state, dispatch] = useReducer(dashboardReducer, initialDashboardState())

  const handleUpload = async (file: File) => {
    const mockId = `mock-${Date.now()}`
    dispatch({ type: 'UPLOAD_START', file, reportId: mockId })

    for await (const event of generateMockEvents()) {
      dispatch(event)
    }
  }

  return { state, dispatch, handleUpload }
}

// ── Real hook wrapper ────────────────────────────────────────────────────────
function useActiveDashboard() {
  if (MOCK_MODE) {
    // eslint-disable-next-line react-hooks/rules-of-hooks
    return useMockDashboard()
  }
  // eslint-disable-next-line react-hooks/rules-of-hooks
  return useDashboard()
}

export default function ValidatiePage() {
  const router = useRouter()
  const { state, handleUpload } = useActiveDashboard()
  const [selectedColumn, setSelectedColumn] = useState<ColumnCard | null>(null)
  const [activeSectionNumber, setActiveSectionNumber] = useState<number | undefined>(undefined)
  const routedRef = useRef(false)

  // Update URL when validation completes
  useEffect(() => {
    if (
      state.connectionStatus === 'complete' &&
      state.reportId &&
      !routedRef.current
    ) {
      routedRef.current = true
      router.replace(`/validatie/${state.reportId}`)
    }
  }, [state.connectionStatus, state.reportId, router])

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
  const breadcrumb = state.file?.name ?? 'Bestand uploaden'

  // Build column cards for FoutdetailsPanel lookup
  const columnCards = buildColumnCards(state.phases, DEFAULT_CONFIG)
  const columnCardMap = new Map(columnCards.map((c) => [c.name, c]))

  const handleColumnClick = (columnName: string) => {
    const card = columnCardMap.get(columnName)
    setSelectedColumn(card ?? null)
  }

  return (
    <div className="min-h-screen bg-surface flex flex-col">
      <GlassHeader breadcrumb={breadcrumb} />

      <div className="flex flex-1">
        <main className="flex-1 px-6 py-6 max-w-5xl mx-auto w-full">
          {/* Upload zone — always visible until streaming starts */}
          <UploadZone
            onUpload={handleUpload}
            connectionStatus={state.connectionStatus}
            file={state.file}
            uploadProgress={state.uploadProgress}
            completedChecks={state.completedChecks}
            totalChecks={state.totalChecks}
          />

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

      {/* Foutdetails slide-over panel */}
      <FoutdetailsPanel
        column={selectedColumn}
        onClose={() => setSelectedColumn(null)}
      />
    </div>
  )
}
