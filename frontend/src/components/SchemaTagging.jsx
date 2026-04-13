import React, { useState, useEffect } from 'react'
import { tagSchema, listSchemas } from '../api'
import './SchemaTagging.css'

export default function SchemaTagging({ report, onSuccess, onCancel }) {
  const [schemaName, setSchemaName] = useState('')
  const [schemaDescription, setSchemaDescription] = useState('')
  const [availableSchemas, setAvailableSchemas] = useState([])
  const [isNewSchema, setIsNewSchema] = useState(true)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(false)

  useEffect(() => {
    loadSchemas()
  }, [])

  const loadSchemas = async () => {
    try {
      const schemas = await listSchemas()
      setAvailableSchemas(schemas || [])
    } catch (err) {
      console.error('Failed to load schemas:', err)
      // Non-critical error, continue anyway
    }
  }

  const handleSchemaSelect = (e) => {
    const value = e.target.value
    if (value === 'new') {
      setIsNewSchema(true)
      setSchemaName('')
    } else {
      setIsNewSchema(false)
      setSchemaName(value)
    }
    setError(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!schemaName.trim()) {
      setError('Please select or enter a schema name')
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const fileHash = report.file_hash || 'unknown'
      await tagSchema(fileHash, schemaName.trim(), schemaDescription.trim())
      setSuccess(true)

      // Show success for 2 seconds then callback
      setTimeout(() => {
        onSuccess?.({ schemaName: schemaName.trim() })
      }, 1500)
    } catch (err) {
      setError(err.message || 'Failed to tag schema. Please try again.')
      setIsLoading(false)
    }
  }

  if (success) {
    return (
      <div className="schema-tagging success-state">
        <div className="success-message">
          <div className="success-icon">✓</div>
          <h3>Schema Tagged Successfully</h3>
          <p>
            File has been tagged with schema: <strong>{schemaName}</strong>
          </p>
          <p className="success-detail">Redirecting...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="schema-tagging">
      <div className="tagging-header">
        <h2>Tag Schema</h2>
        <p>Associate this validated file with a data schema for future reference.</p>
      </div>

      <form onSubmit={handleSubmit} className="tagging-form">
        <div className="form-group">
          <label htmlFor="schema-select">Schema</label>
          <select
            id="schema-select"
            onChange={handleSchemaSelect}
            value={isNewSchema ? 'new' : schemaName}
            disabled={isLoading}
          >
            <option value="new">Create New Schema</option>
            {availableSchemas.map((schema) => (
              <option key={schema} value={schema}>
                {schema}
              </option>
            ))}
          </select>
          <p className="form-hint">
            {isNewSchema
              ? 'Enter a name for the new schema below'
              : 'Selected an existing schema'}
          </p>
        </div>

        {isNewSchema && (
          <div className="form-group">
            <label htmlFor="schema-name">Schema Name *</label>
            <input
              id="schema-name"
              type="text"
              placeholder="e.g., gemeentegrootschappen_q2_2026"
              value={schemaName}
              onChange={(e) => {
                setSchemaName(e.target.value)
                setError(null)
              }}
              disabled={isLoading}
              maxLength={255}
            />
            <p className="form-hint">
              Use lowercase letters, numbers, and underscores. No spaces.
            </p>
          </div>
        )}

        <div className="form-group">
          <label htmlFor="schema-description">Description (Optional)</label>
          <textarea
            id="schema-description"
            placeholder="e.g., Q2 2026 municipality data with spending breakdown"
            value={schemaDescription}
            onChange={(e) => setSchemaDescription(e.target.value)}
            disabled={isLoading}
            rows={4}
            maxLength={500}
          />
          <p className="form-hint">
            {schemaDescription.length}/500 characters
          </p>
        </div>

        {error && <div className="error-message">{error}</div>}

        <div className="file-info-box">
          <h4>File Information</h4>
          <p>
            <strong>File:</strong> {report.file}
          </p>
          <p>
            <strong>Status:</strong> {report.status}
          </p>
          <p className="info-hint">
            This file will be stored with the schema for future reference and comparison.
          </p>
        </div>

        <div className="form-actions">
          <button
            type="button"
            onClick={onCancel}
            disabled={isLoading}
            className="btn-cancel"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={isLoading}
            className="btn-submit"
          >
            {isLoading ? 'Tagging...' : 'Tag Schema'}
          </button>
        </div>
      </form>
    </div>
  )
}
