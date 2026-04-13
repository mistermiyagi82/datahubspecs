import React from 'react'

// Phase title mapping for descriptive display
const PHASE_TITLES = {
  1: 'Bestandscontrole',
  2: 'Structuurherkenning',
  3: 'Beschrijvende statistieken',
  4: 'Inhoudsvalidatie',
  5: 'Consistentiecontroles',
  6: 'Data Quality',
  7: 'Metadata'
}

export default function PhaseCard({ phase, phaseNum, loading = false, isClickable = true, onSelect }) {
  // Helper functions for status display
  const getStatusIcon = (status) => {
    const s = status?.toLowerCase() || ''
    switch (s) {
      case 'pass':
      case 'passed':
      case 'valid':
        return '✓'
      case 'fail':
      case 'failed':
      case 'invalid':
      case 'error':
        return '✗'
      case 'warning':
      case 'warnings':
        return '⚠'
      default:
        return '○'
    }
  }

  // Loading state - show skeleton with same DOM structure as loaded state
  if (loading) {
    return (
      <div className="phase-card skeleton">
        <div className="phase-header">
          <span className="phase-number">{PHASE_TITLES[phaseNum]}</span>
          <span className="phase-check-count skeleton-text">0/0</span>
          <span className="phase-status skeleton-badge" />
        </div>

        <div className="findings-preview skeleton-list">
          {[0, 1, 2].map(i => (
            <div key={i} className="finding-item skeleton-item">
              <span className="finding-status skeleton-icon" />
              <span className="finding-text skeleton-text" />
            </div>
          ))}
          <p className="more-findings skeleton-text skeleton-text-short" />
        </div>
      </div>
    )
  }

  // Loaded state - show actual phase data
  if (!phase) {
    return null
  }

  const checks = phase.checks || []
  const failureCount = checks.filter(c => !c.passed).length || 0

  // Sort checks to prioritize failures/warnings (not passed) first, then passes
  const sortedChecks = [...checks].sort((a, b) => {
    if (a.passed === b.passed) return 0
    return a.passed ? 1 : -1  // Failed checks (passed=false) appear first
  })

  // Show only 2 most important items in preview (failures/warnings first)
  const PREVIEW_LIMIT = 2
  const previewChecks = sortedChecks.slice(0, PREVIEW_LIMIT)
  const moreCount = checks.length - PREVIEW_LIMIT

  return (
    <div
      className={`phase-card ${phase.status} ${isClickable ? 'clickable' : ''}`}
      onClick={() => isClickable && onSelect && onSelect(phase)}
      style={{ cursor: isClickable ? 'pointer' : 'default' }}
    >
      <div className="phase-header">
        <span className="phase-number">{PHASE_TITLES[phase.phase]}</span>
        <span className="phase-check-count">{checks.length - failureCount}/{checks.length}</span>
        <span className="phase-status">
          {getStatusIcon(phase.status)} {phase.status.toUpperCase()}
        </span>
      </div>

      {checks.length > 0 && (
        <div className="findings-preview">
          {previewChecks.map((check, idx) => (
            <div key={idx} className={`finding-item ${check.passed ? 'passed' : 'failed'}`}>
              <span className="finding-status">
                {getStatusIcon(check.passed ? 'pass' : 'warning')}
              </span>
              <span className="finding-text">
                <strong>{check.check_id}:</strong> {check.message}
              </span>
            </div>
          ))}
          {moreCount > 0 && (
            <p className="more-findings">
              +{moreCount} more {moreCount === 1 ? 'check' : 'checks'}
            </p>
          )}
        </div>
      )}
    </div>
  )
}
