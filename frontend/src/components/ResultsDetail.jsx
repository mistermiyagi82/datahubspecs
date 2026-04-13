import React, { useState } from 'react'
import { downloadReport } from '../api'
import './ResultsDetail.css'

export default function ResultsDetail({ phase, onClose }) {
  const [expandedFinding, setExpandedFinding] = useState(null)

  if (!phase) return null

  const { phase: phaseNum, status, findings = [] } = phase

  const getStatusColor = (status) => {
    switch (status) {
      case 'PASSED':
        return '#4caf50'
      case 'FAILED':
        return '#f44336'
      case 'WARNING':
        return '#ff9800'
      case 'INFO':
        return '#2196f3'
      default:
        return '#999'
    }
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'PASSED':
        return '✓'
      case 'FAILED':
        return '✗'
      case 'WARNING':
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
              {findings.length} finding{findings.length !== 1 ? 's' : ''}
            </span>
          </div>

          {findings.length === 0 ? (
            <div className="no-findings">
              <p>No findings for this phase.</p>
            </div>
          ) : (
            <div className="findings-list">
              {findings.map((finding, idx) => (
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
                        color: getStatusColor(finding.status),
                      }}
                    >
                      {getStatusIcon(finding.status)}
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

                      {finding.details && (
                        <div className="detail-section">
                          <h4>Details</h4>
                          <p className="detail-text">{finding.details}</p>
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
