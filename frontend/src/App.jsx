import React, { useState } from 'react'
import UploadZone from './components/UploadZone'
import ValidationResults from './components/ValidationResults'
import SchemaTagging from './components/SchemaTagging'
import { validateFile, downloadReport } from './api'
import './App.css'

export default function App() {
  const [step, setStep] = useState('upload') // 'upload', 'results', 'tagging', 'success'
  const [validationReport, setValidationReport] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [taggedSchema, setTaggedSchema] = useState(null)

  const handleFileSelected = async (file) => {
    setIsLoading(true)
    setError(null)

    try {
      const report = await validateFile(file, (progress) => {
        // Progress can be used to update UI if needed
        console.log(`Upload progress: ${progress}%`)
      })

      setValidationReport(report)
      setStep('results')
    } catch (err) {
      setError(err.message || 'Failed to validate file. Please try again.')
      setIsLoading(false)
    }
  }

  const handleRetry = () => {
    setValidationReport(null)
    setStep('upload')
    setError(null)
    setTaggedSchema(null)
  }

  const handleTagSchema = (report) => {
    setStep('tagging')
  }

  const handleTaggingSuccess = (result) => {
    setTaggedSchema(result)
    setStep('success')

    // Auto-reset after 3 seconds
    setTimeout(() => {
      handleRetry()
    }, 3000)
  }

  const handleTaggingCancel = () => {
    setStep('results')
  }

  const handleDownloadReport = () => {
    if (validationReport) {
      downloadReport(validationReport, 'validation-report.json')
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <h1>DataHubSpecs Validation Tool</h1>
          <p>Upload your data file for comprehensive validation</p>
        </div>
      </header>

      <main className="app-main">
        {error && <div className="global-error">{error}</div>}

        {step === 'upload' && (
          <div className="step-container">
            <UploadZone
              onFileSelected={handleFileSelected}
              isLoading={isLoading}
            />
            {isLoading && (
              <div className="loading-message">
                <div className="spinner"></div>
                <p>Uploading and validating your file...</p>
              </div>
            )}
          </div>
        )}

        {step === 'results' && validationReport && (
          <div className="step-container">
            <ValidationResults
              report={validationReport}
              onRetry={handleRetry}
              onTagSchema={handleTagSchema}
            />
            <div className="download-section">
              <button onClick={handleDownloadReport} className="btn-download">
                Download Full Report
              </button>
            </div>
          </div>
        )}

        {step === 'tagging' && validationReport && (
          <div className="step-container">
            <SchemaTagging
              report={validationReport}
              onSuccess={handleTaggingSuccess}
              onCancel={handleTaggingCancel}
            />
          </div>
        )}

        {step === 'success' && taggedSchema && (
          <div className="step-container">
            <div className="success-container">
              <div className="success-card">
                <div className="success-icon">✓</div>
                <h2>Validation Complete!</h2>
                <p>
                  Your file has been successfully validated and tagged with schema:
                </p>
                <div className="schema-badge">
                  {taggedSchema.schemaName}
                </div>
                <p className="success-message">
                  The file and validation results have been saved for future reference.
                </p>
                <button onClick={handleRetry} className="btn-new-upload">
                  Upload Another File
                </button>
              </div>
            </div>
          </div>
        )}
      </main>

      <footer className="app-footer">
        <p>DataHubSpecs - Data Validation Framework</p>
        <p className="footer-version">v0.0.1</p>
      </footer>
    </div>
  )
}
