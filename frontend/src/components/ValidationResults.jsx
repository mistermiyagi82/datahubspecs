import React, { useState } from 'react'
import ResultsDetail from './ResultsDetail'
import './ValidationResults.css'

export default function ValidationResults({ report, onRetry, onTagSchema }) {
  const [selectedPhase, setSelectedPhase] = useState(null)

  if (!report) {
    return null
  }

  const { phases = {}, status, file } = report

  // Convert phases object to array if it's an object
  const phasesArray = Array.isArray(phases)
    ? phases
    : Object.keys(phases).map(key => phases[key]).sort((a, b) => a.phase - b.phase)

  // Separate hard gates (phases 1-2) from findings (phases 3-7)
  const hardGates = phasesArray.filter(p => p.phase <= 2)
  const findings = phasesArray.filter(p => p.phase >= 3)

  const getStatusColor = (status) => {
    const s = status?.toUpperCase() || ''
    switch (s) {
      case 'PASS':
      case 'PASSED':
        return '#2e7d32' // Rich green
      case 'FAIL':
      case 'FAILED':
        return '#c62828' // Rich red
      case 'WARNING':
      case 'WARNINGS':
        return '#e65100' // Rich orange
      case 'INFO':
        return '#1565c0' // Rich blue
      default:
        return '#666'
    }
  }

  const getStatusIcon = (status) => {
    const s = status?.toUpperCase() || ''
    switch (s) {
      case 'PASS':
      case 'PASSED':
      case 'VALID':
        return '✓'
      case 'FAIL':
      case 'FAILED':
      case 'INVALID':
      case 'ERROR':
        return '✗'
      case 'WARNING':
      case 'WARNINGS':
        return '⚠'
      case 'INFO':
        return 'ℹ'
      default:
        return '○'
    }
  }

  const overallStatus = status || 'UNKNOWN'
  const isPassed = overallStatus === 'valid' || overallStatus === 'warnings'

  return (
    <div className="validation-results">
      <div className="results-header">
        <div className="file-info">
          <h2>Validation Report: {file}</h2>
          <p className={`status-badge ${overallStatus.toLowerCase()}`}>
            {getStatusIcon(overallStatus)} {overallStatus}
          </p>
        </div>
      </div>

      {/* Hard Gates (Phases 1-2) */}
      <div className="section">
        <h3>Hard Gates (Phases 1-2)</h3>
        <p className="section-description">
          These checks are required to pass. If any fail, validation stops.
        </p>

        <div className="phases-grid">
          {hardGates.length > 0 ? (
            hardGates.map((phase) => {
              const { phase: phaseNum, status: phaseStatus, checks } = phase
              // Map "fail" to "failed" for CSS class name
              const cssStatus = phaseStatus === 'fail' ? 'failed' : phaseStatus.toLowerCase()
              const displayStatus = phaseStatus === 'fail' ? 'FAILED' : phaseStatus.toUpperCase()
              const failureCount = checks?.filter(c => !c.passed).length || 0

              return (
                <div
                  key={phaseNum}
                  className={`phase-card ${cssStatus}`}
                  onClick={() => setSelectedPhase(phase)}
                  style={{ cursor: 'pointer' }}
                >
                  <div className="phase-header">
                    <span className="phase-number">Phase {phaseNum}</span>
                    <span className="phase-status" style={{ color: getStatusColor(phaseStatus) }}>
                      {getStatusIcon(phaseStatus)} {phaseStatus}
                    </span>
                  </div>

                  {failureCount > 0 && (
                    <div className="phase-summary">
                      <p>{failureCount} failure{failureCount !== 1 ? 's' : ''}</p>
                    </div>
                  )}

                  {checks && checks.length > 0 && (
                    <div className="findings-preview">
                      {checks.slice(0, 3).map((check, idx) => (
                        <div key={idx} className="finding-item">
                          <span className="finding-status">
                            {getStatusIcon(check.passed ? 'pass' : 'fail')}
                          </span>
                          <span className="finding-text">
                            {check.check_id}: {check.message}
                          </span>
                        </div>
                      ))}
                      {checks.length > 3 && (
                        <p className="more-findings">
                          +{checks.length - 3} more
                        </p>
                      )}
                    </div>
                  )}
                </div>
              )
            })
          ) : (
            <p className="no-data">No phase 1-2 data available</p>
          )}
        </div>
      </div>

      {/* If hard gates failed, show stop message */}
      {!isPassed && (
        <div className="error-banner">
          <h3>Validation Failed</h3>
          <p>
            The file did not pass the required checks (Phases 1-2). Please fix the issues
            above and try again.
          </p>
          <button onClick={onRetry} className="btn-retry">
            Upload New File
          </button>
        </div>
      )}

      {/* Findings (Phases 3-7) - only show if hard gates passed */}
      {isPassed && findings.length > 0 && (
        <div className="section">
          <h3>Findings (Phases 3-7)</h3>
          <p className="section-description">
            These are informational and warning findings. They do not block validation.
          </p>

          <div className="phases-grid">
            {findings.map((phase) => {
              const { phase: phaseNum, status: phaseStatus, checks: phaseChecks } = phase
              const warningCount = phaseChecks?.filter(c => !c.passed).length || 0
              const infoCount = phaseChecks?.filter(c => c.passed).length || 0

              return (
                <div
                  key={phaseNum}
                  className={`phase-card ${phaseStatus.toLowerCase()}`}
                  onClick={() => setSelectedPhase(phase)}
                  style={{ cursor: 'pointer' }}
                >
                  <div className="phase-header">
                    <span className="phase-number">Phase {phaseNum}</span>
                    <span className="phase-status" style={{ color: getStatusColor(phaseStatus) }}>
                      {getStatusIcon(phaseStatus)} {phaseStatus}
                    </span>
                  </div>

                  <div className="phase-summary">
                    {warningCount > 0 && <p>⚠ {warningCount} warning{warningCount !== 1 ? 's' : ''}</p>}
                    {infoCount > 0 && <p>ℹ {infoCount} info item{infoCount !== 1 ? 's' : ''}</p>}
                    {warningCount === 0 && infoCount === 0 && <p>No findings</p>}
                  </div>

                  {phaseChecks && phaseChecks.length > 0 && (
                    <div className="findings-preview">
                      {phaseChecks.slice(0, 3).map((check, idx) => (
                        <div key={idx} className="finding-item">
                          <span className="finding-status">
                            {getStatusIcon(check.passed ? 'pass' : 'warning')}
                          </span>
                          <span className="finding-text">
                            {check.check_id}: {check.message}
                          </span>
                        </div>
                      ))}
                      {phaseChecks.length > 3 && (
                        <p className="more-findings">
                          +{phaseChecks.length - 3} more
                        </p>
                      )}
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Success message and next steps */}
      {isPassed && (
        <div className="success-banner">
          <h3>Validation Passed ✓</h3>
          <p>Your file passed all required checks. You can now tag it with a schema.</p>
        </div>
      )}

      {/* Detail modal */}
      {selectedPhase && (
        <ResultsDetail
          phase={selectedPhase}
          onClose={() => setSelectedPhase(null)}
        />
      )}

      {/* Action buttons */}
      {isPassed && (
        <div className="action-buttons">
          <button onClick={() => onTagSchema(report)} className="btn-primary">
            Next: Tag Schema
          </button>
          <button onClick={onRetry} className="btn-secondary">
            Upload Another File
          </button>
        </div>
      )}
    </div>
  )
}
