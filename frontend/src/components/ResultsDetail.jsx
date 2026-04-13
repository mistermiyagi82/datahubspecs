import React, { useState } from 'react'
import { downloadReport } from '../api'
import './ResultsDetail.css'

export default function ResultsDetail({ phase, onClose }) {
  const [expandedFinding, setExpandedFinding] = useState(null)

  if (!phase) return null

  const { phase: phaseNum, status, checks = [] } = phase

  const getStatusColor = (status) => {
    const s = status?.toUpperCase() || ''
    switch (s) {
      case 'PASS':
      case 'PASSED':
        return '#2e7d32'
      case 'FAIL':
      case 'FAILED':
        return '#c62828'
      case 'WARNING':
      case 'WARNINGS':
        return '#e65100'
      case 'INFO':
        return '#1565c0'
      default:
        return '#666'
    }
  }

  const getStatusIcon = (status) => {
    const s = status?.toUpperCase() || ''
    switch (s) {
      case 'PASS':
      case 'PASSED':
        return '✓'
      case 'FAIL':
      case 'FAILED':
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

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Phase {phaseNum} Details</h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <div className="modal-body">
          <div className="phase-status-bar">
            <span
              className="status-icon"
              style={{ color: getStatusColor(status) }}
            >
              {getStatusIcon(status)}
            </span>
            <span className="status-text" style={{ color: getStatusColor(status) }}>
              {status}
            </span>
            <span className="finding-count">
              {checks.length} finding{checks.length !== 1 ? 's' : ''}
            </span>
          </div>

          {checks.length === 0 ? (
            <div className="no-findings">
              <p>No findings for this phase.</p>
            </div>
          ) : (
            <div className="findings-list">
              {checks.map((finding, idx) => (
                <div
                  key={idx}
                  className="finding-detail"
                  onClick={() =>
                    setExpandedFinding(
                      expandedFinding === idx ? null : idx
                    )
                  }
                >
                  <div className="finding-title">
                    <span
                      className="finding-status"
                      style={{
                        color: getStatusColor(finding.passed ? 'pass' : 'warning'),
                      }}
                    >
                      {getStatusIcon(finding.passed ? 'pass' : 'warning')}
                    </span>
                    <span className="check-id">{finding.check_id}</span>
                    <span className="check-message">{finding.message}</span>
                    <span className="expand-icon">
                      {expandedFinding === idx ? '▼' : '▶'}
                    </span>
                  </div>

                  {expandedFinding === idx && (
                    <div className="finding-details">
                      {finding.rows_affected && finding.rows_affected.length > 0 && (
                        <div className="detail-section">
                          <h4>Affected Rows</h4>
                          <div className="rows-list">
                            {finding.rows_affected.slice(0, 10).map((row, ridx) => (
                              <span key={ridx} className="row-tag">
                                Row {row}
                              </span>
                            ))}
                            {finding.rows_affected.length > 10 && (
                              <span className="row-tag more">
                                +{finding.rows_affected.length - 10} more
                              </span>
                            )}
                          </div>
                        </div>
                      )}

                      {finding.details && Object.keys(finding.details).length > 0 && (
                        <div className="detail-section">
                          <h4>Details</h4>
                          <p className="detail-text">
                            {typeof finding.details === 'object'
                              ? JSON.stringify(finding.details, null, 2)
                              : finding.details}
                          </p>
                        </div>
                      )}

                      {finding.examples && finding.examples.length > 0 && (
                        <div className="detail-section">
                          <h4>Examples</h4>
                          <div className="examples-list">
                            {finding.examples.slice(0, 5).map((example, eidx) => (
                              <div key={eidx} className="example">
                                {typeof example === 'string' ? (
                                  <code>{example}</code>
                                ) : (
                                  <code>{JSON.stringify(example)}</code>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {finding.value !== undefined && finding.value !== null && (
                        <div className="detail-section">
                          <h4>Value</h4>
                          <code className="value-display">
                            {typeof finding.value === 'string'
                              ? finding.value
                              : JSON.stringify(finding.value, null, 2)}
                          </code>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="modal-footer">
          <button onClick={onClose} className="btn-close">
            Close
          </button>
          <button
            onClick={() => downloadReport(phase, `phase-${phaseNum}-details.json`)}
            className="btn-download"
          >
            Download Phase Report
          </button>
        </div>
      </div>
    </div>
  )
}
