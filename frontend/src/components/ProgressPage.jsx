import React, { useEffect, useState } from 'react'
import './ProgressPage.css'
import SkeletonPhaseCard from './SkeletonPhaseCard'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function ProgressPage({ file, fileName, onValidationComplete, onError }) {
  const [stepCount, setStepCount] = useState(0)
  const [totalSteps, setTotalSteps] = useState(45)
  const [completedPhases, setCompletedPhases] = useState({})
  const [error, setError] = useState(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [isUploading, setIsUploading] = useState(true)
  const [isComplete, setIsComplete] = useState(false)
  const [report, setReport] = useState(null)

  useEffect(() => {
    // Create a marker to track if we're still mounted
    let isMounted = true

    // Upload file and stream validation progress
    const uploadAndStream = async () => {
      try {
        // Create FormData with the file
        const formData = new FormData()
        formData.append('file', file)

        // POST file to /validate/stream and handle response as text stream
        const response = await fetch(`${API_BASE_URL}/validate/stream`, {
          method: 'POST',
          body: formData,
        })

        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`)
        }

        // Read the response as a text stream and parse SSE events
        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let buffer = ''

        // Process the stream line by line
        while (true) {
          const { done, value } = await reader.read()
          if (done) break

          buffer += decoder.decode(value, { stream: true })
          const lines = buffer.split('\n')

          // Keep the last incomplete line in the buffer
          buffer = lines[lines.length - 1]

          // Process complete lines
          for (let i = 0; i < lines.length - 1; i++) {
            const line = lines[i].trim()
            if (!line) continue

            if (!isMounted) return

            // Parse SSE events
            if (line.startsWith('event:')) {
              const eventType = line.replace('event:', '').trim()
              if (eventType === 'complete') {
                // Next line should have the data
                if (i + 1 < lines.length - 1) {
                  const dataLine = lines[i + 1]
                  if (dataLine.startsWith('data:')) {
                    try {
                      const jsonStr = dataLine.replace('data:', '').trim()
                      const validationReport = JSON.parse(jsonStr)
                      setReport(validationReport)
                      setIsComplete(true)
                      onValidationComplete(validationReport)
                      return
                    } catch (e) {
                      console.error('Error parsing completion event:', e)
                      setError('Error parsing validation results')
                      onError('Error parsing validation results')
                      return
                    }
                  }
                }
              } else if (eventType === 'error') {
                // Next line should have the error data
                if (i + 1 < lines.length - 1) {
                  const dataLine = lines[i + 1]
                  if (dataLine.startsWith('data:')) {
                    try {
                      const jsonStr = dataLine.replace('data:', '').trim()
                      const errorData = JSON.parse(jsonStr)
                      setError(errorData.error)
                      onError(errorData.error)
                      return
                    } catch (e) {
                      setError('Error parsing error event')
                      onError('Error parsing error event')
                      return
                    }
                  }
                }
              }
            } else if (line.startsWith('data:')) {
              try {
                const jsonStr = line.replace('data:', '').trim()
                const data = JSON.parse(jsonStr)

                setStepCount(data.step)
                setTotalSteps(data.total)
                setIsUploading(false)

                // Update completed phases with actual data
                if (data.phase_result) {
                  setCompletedPhases(prev => ({
                    ...prev,
                    [data.phase]: data.phase_result
                  }))
                }
              } catch (e) {
                console.error('Error parsing progress data:', e)
              }
            }
          }
        }
      } catch (e) {
        if (isMounted) {
          setError(e.message)
          onError(e.message)
        }
      }
    }

    if (file) {
      uploadAndStream()
    }

    return () => {
      isMounted = false
    }
  }, [file, onValidationComplete, onError])

  // Show error state
  if (error) {
    return (
      <div className="progress-page error">
        <div className="progress-container">
          <h2>Validation Error</h2>
          <p className="error-message">{error}</p>
          <button className="btn-retry" onClick={() => window.location.reload()}>
            Upload Another File
          </button>
        </div>
      </div>
    )
  }

  // Helper function to get status color and icon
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

  const getStatusLabel = (status) => {
    const s = status?.toLowerCase() || ''
    if (s === 'pass') return 'PASSED'
    if (s === 'fail') return 'FAILED'
    if (s === 'warning' || s === 'warnings') return 'WARNINGS'
    return (s || 'unknown').toUpperCase()
  }

  // Prepare phase data for display
  const phasesArray = report?.phases ?
    (Array.isArray(report.phases)
      ? report.phases
      : Object.keys(report.phases).map(key => report.phases[key]).sort((a, b) => a.phase - b.phase))
    : []

  const hardGates = phasesArray.filter(p => p.phase <= 2)
  const findings = phasesArray.filter(p => p.phase >= 3)

  const overallStatus = report?.status || 'unknown'
  const isPassed = overallStatus === 'valid' || overallStatus === 'warnings'

  return (
    <div className={`progress-page ${isComplete ? 'complete' : 'validating'}`}>
      <div className="progress-container">
        {/* Progress section - fades out when complete */}
        <div className={`progress-section ${isComplete ? 'fade-out' : ''}`}>
          <h2>Validating File</h2>
          <p className="file-name">{fileName}</p>

          <div className="step-counter">
            <span className="step">Step {stepCount} of {totalSteps}</span>
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${(stepCount / totalSteps) * 100}%` }}
              />
            </div>
          </div>
        </div>

        {/* Results header - fades in when complete */}
        {isComplete && report && (
          <div className={`results-header ${isComplete ? 'fade-in' : ''}`}>
            <h2>Validation Complete</h2>
            <p className={`status-badge ${overallStatus.toLowerCase()}`}>
              {getStatusIcon(overallStatus)} {getStatusLabel(overallStatus)}
            </p>
          </div>
        )}

        {/* Hard Gates Section - always visible, structure stays fixed */}
        <div className="results-section-group">
          <h3>Hard Gates (Phases 1-2)</h3>
          <p className="section-description">
            Required checks. Validation stops if any fail.
          </p>
          <div className="phases-grid">
            {isComplete ? (
              // Show real phase cards when complete
              hardGates.length > 0 ? (
                hardGates.map(phase => {
                  const failureCount = phase.checks?.filter(c => !c.passed).length || 0
                  return (
                    <div key={phase.phase} className={`phase-card ${phase.status}`}>
                      <div className="phase-header">
                        <span className="phase-number">Phase {phase.phase}</span>
                        <span className="phase-status">
                          {getStatusIcon(phase.status)} {phase.status.toUpperCase()}
                        </span>
                      </div>
                      <p className="phase-summary">
                        {phase.checks?.length || 0} check{(phase.checks?.length || 0) !== 1 ? 's' : ''}
                        {failureCount > 0 && ` • ${failureCount} failure${failureCount !== 1 ? 's' : ''}`}
                      </p>
                    </div>
                  )
                })
              ) : (
                <p className="no-data">No phase data available</p>
              )
            ) : (
              // Show skeleton cards during validation
              [1, 2].map(phaseNum => (
                completedPhases[phaseNum] ? (
                  <div key={phaseNum} className={`phase-card ${completedPhases[phaseNum].status}`}>
                    <div className="phase-header">
                      <span className="phase-number">Phase {phaseNum}</span>
                      <span className="phase-status">
                        {getStatusIcon(completedPhases[phaseNum].status)} {completedPhases[phaseNum].status.toUpperCase()}
                      </span>
                    </div>
                    <p className="phase-summary">
                      {completedPhases[phaseNum].checks?.length || 0} check{(completedPhases[phaseNum].checks?.length || 0) !== 1 ? 's' : ''}
                    </p>
                  </div>
                ) : (
                  <SkeletonPhaseCard key={phaseNum} phaseNum={phaseNum} />
                )
              ))
            )}
          </div>

          {isComplete && !isPassed && (
            <div className="error-banner">
              <p>Fix the issues above and upload again.</p>
            </div>
          )}
        </div>

        {/* Findings Section - always visible if passed */}
        {(isComplete ? isPassed : true) && (
          <div className="results-section-group">
            <h3>Findings (Phases 3-7)</h3>
            <p className="section-description">
              Informational and warning findings. Do not block validation.
            </p>
            <div className="phases-grid">
              {isComplete ? (
                // Show real phase cards when complete
                findings.map(phase => {
                  const failureCount = phase.checks?.filter(c => !c.passed).length || 0
                  return (
                    <div key={phase.phase} className={`phase-card ${phase.status}`}>
                      <div className="phase-header">
                        <span className="phase-number">Phase {phase.phase}</span>
                        <span className="phase-status">
                          {getStatusIcon(phase.status)} {phase.status.toUpperCase()}
                        </span>
                      </div>
                      <p className="phase-summary">
                        {phase.checks?.length || 0} item{(phase.checks?.length || 0) !== 1 ? 's' : ''}
                        {failureCount > 0 && ` • ${failureCount} warning${failureCount !== 1 ? 's' : ''}`}
                      </p>
                    </div>
                  )
                })
              ) : (
                // Show skeleton cards during validation
                [3, 4, 5, 6, 7].map(phaseNum => (
                  completedPhases[phaseNum] ? (
                    <div key={phaseNum} className={`phase-card ${completedPhases[phaseNum].status}`}>
                      <div className="phase-header">
                        <span className="phase-number">Phase {phaseNum}</span>
                        <span className="phase-status">
                          {getStatusIcon(completedPhases[phaseNum].status)} {completedPhases[phaseNum].status.toUpperCase()}
                        </span>
                      </div>
                      <p className="phase-summary">
                        {completedPhases[phaseNum].checks?.length || 0} item{(completedPhases[phaseNum].checks?.length || 0) !== 1 ? 's' : ''}
                      </p>
                    </div>
                  ) : (
                    <SkeletonPhaseCard key={phaseNum} phaseNum={phaseNum} />
                  )
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
