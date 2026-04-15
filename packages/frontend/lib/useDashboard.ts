'use client'
import { useReducer, useEffect, useCallback, useRef } from 'react'
import { dashboardReducer, initialDashboardState } from './reducer'
import { connectSSE } from './sse-client'
import { uploadFile, fetchReport } from './api'

export function useDashboard(initialReportId?: string) {
  const [state, dispatch] = useReducer(dashboardReducer, initialDashboardState())
  // Track which reportId we've already opened an SSE stream for
  const connectedReportRef = useRef<string | null>(null)

  // If initialReportId provided, load the stored report
  useEffect(() => {
    if (!initialReportId) return
    dispatch({ type: 'CONNECTION_STATUS', status: 'connecting' })
    fetchReport(initialReportId)
      .then((report) => {
        dispatch({ type: 'LOAD_REPORT', report })
      })
      .catch(() => {
        dispatch({ type: 'CONNECTION_STATUS', status: 'error' })
      })
  }, [initialReportId])

  // SSE connection: connect once when reportId is first set (not on the stored-report path)
  useEffect(() => {
    if (!state.reportId || initialReportId) return
    // Only open a new stream if reportId actually changed
    if (connectedReportRef.current === state.reportId) return
    connectedReportRef.current = state.reportId
    const cleanup = connectSSE(state.reportId, dispatch)
    return cleanup
  }, [state.reportId, initialReportId])

  // Upload handler
  const handleUpload = useCallback(async (file: File) => {
    // Show compact view + upload progress bar immediately
    dispatch({ type: 'UPLOAD_FILE_SELECT', file })
    try {
      const { report_id } = await uploadFile(file, undefined, (pct) => {
        dispatch({ type: 'UPLOAD_PROGRESS', progress: pct })
      })
      dispatch({ type: 'UPLOAD_START', file, reportId: report_id })
    } catch {
      dispatch({ type: 'CONNECTION_STATUS', status: 'error' })
    }
  }, [])

  return { state, dispatch, handleUpload }
}
