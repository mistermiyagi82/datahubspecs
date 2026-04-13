import React from 'react'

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

  // Loading state - show skeleton
  if (loading) {
    return (
      <div className="phase-card skeleton">
        <div className="skeleton-header">
          <div className="skeleton-phase-num">Phase {phaseNum}</div>
          <div className="skeleton-badge" />
        </div>

        <div className="skeleton-summary">
          <div className="skeleton-line short" />
        </div>

        <div className="skeleton-findings">
          <div className="skeleton-line" />
          <div className="skeleton-line medium" />
          <div className="skeleton-line" />
          <div className="skeleton-line short" />
          <div className="skeleton-line medium" />
          <div className="skeleton-line" />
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
  const previewChecks = checks.slice(0, 3)
  const moreCount = checks.length - 3

  return (
    <div
      className={`phase-card ${phase.status} ${isClickable ? 'clickable' : ''}`}
      onClick={() => isClickable && onSelect && onSelect(phase)}
      style={{ cursor: isClickable ? 'pointer' : 'default' }}
    >
      <div className="phase-header">
        <span className="phase-number">Phase {phase.phase}</span>
        <span className="phase-status">
          {getStatusIcon(phase.status)} {phase.status.toUpperCase()}
        </span>
      </div>

      <p className="phase-summary">
        {checks.length} check{checks.length !== 1 ? 's' : ''}
        {failureCount > 0 && ` • ${failureCount} issue${failureCount !== 1 ? 's' : ''}`}
      </p>

      {checks.length > 0 && (
        <div className="findings-preview">
          {previewChecks.map((check, idx) => (
            <div key={idx} className="finding-item">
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
