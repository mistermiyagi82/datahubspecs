import React, { useRef, useState } from 'react'
import './UploadZone.css'

export default function UploadZone({ onFileSelected, isLoading = false }) {
  const [dragActive, setDragActive] = useState(false)
  const [selectedFile, setSelectedFile] = useState(null)
  const fileInputRef = useRef(null)

  const ALLOWED_TYPES = ['text/csv', 'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/json', 'application/xml', 'text/xml']
  const ALLOWED_EXTENSIONS = ['.csv', '.xlsx', '.xls', '.json', '.xml']

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const validateFile = (file) => {
    const ext = '.' + file.name.split('.').pop().toLowerCase()
    const isValidType = ALLOWED_TYPES.includes(file.type) || ALLOWED_EXTENSIONS.includes(ext)

    if (!isValidType) {
      alert(`Invalid file type: ${file.type || 'unknown'}. Allowed types: CSV, Excel, JSON, XML`)
      return false
    }

    const maxSize = 5 * 1024 * 1024 * 1024 // 5GB - supports enterprise-scale data files
    if (file.size > maxSize) {
      alert('File is too large (max 5GB). For larger files, consider splitting into multiple files.')
      return false
    }

    return true
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    const files = e.dataTransfer.files
    if (files && files[0]) {
      if (validateFile(files[0])) {
        setSelectedFile(files[0])
        onFileSelected(files[0])
      }
    }
  }

  const handleFileInputChange = (e) => {
    const files = e.target.files
    if (files && files[0]) {
      if (validateFile(files[0])) {
        setSelectedFile(files[0])
        onFileSelected(files[0])
      }
    }
  }

  const handleClick = () => {
    fileInputRef.current?.click()
  }

  return (
    <div
      className={`upload-zone ${dragActive ? 'active' : ''}`}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
      onClick={handleClick}
    >
      <input
        ref={fileInputRef}
        type="file"
        accept=".csv,.xlsx,.xls,.json,.xml"
        onChange={handleFileInputChange}
        disabled={isLoading}
        style={{ display: 'none' }}
      />

      <div className="upload-content">
        <div className="upload-icon">📁</div>
        <h2>Upload Data File</h2>
        <p>Drag and drop your file here, or click to select</p>
        <p className="file-types">Supported: CSV, Excel (.xlsx, .xls), JSON, XML</p>
        <p className="file-size">Maximum file size: 5GB</p>

        {selectedFile && (
          <div className="selected-file">
            <p>Selected: <strong>{selectedFile.name}</strong></p>
            <p>Size: {(selectedFile.size / 1024).toFixed(2)} KB</p>
          </div>
        )}

        {isLoading && (
          <div className="uploading">
            <p>Uploading and validating...</p>
            <div className="spinner"></div>
          </div>
        )}
      </div>
    </div>
  )
}
