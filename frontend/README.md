# DataHubSpecs Frontend

A React-based validation frontend for the DataHubSpecs data validation framework. Provides a user-friendly interface for uploading files, viewing validation results, and tagging schemas.

## Features

- **File Upload**: Drag-and-drop or click-to-upload interface supporting CSV, Excel, JSON, and XML files
- **Validation Results**: Clear display of validation phases with hard gates (phases 1-2) and findings (phases 3-7)
- **Results Detail Modal**: Expandable details for each finding including affected rows, examples, and explanations
- **Schema Tagging**: Tag validated files with existing or new schemas for future reference
- **Report Download**: Export full validation reports as JSON
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Progress Tracking**: Visual feedback during file upload and validation

## Project Structure

```
frontend/
├── src/
│   ├── App.jsx              # Main application component & orchestration
│   ├── App.css              # Main styles
│   ├── api.js               # API integration (validateFile, tagSchema, etc.)
│   ├── index.css            # Global styles
│   ├── main.jsx             # React entry point
│   └── components/
│       ├── UploadZone.jsx       # File upload component
│       ├── UploadZone.css
│       ├── ValidationResults.jsx # Results display component
│       ├── ValidationResults.css
│       ├── ResultsDetail.jsx     # Modal for detailed findings
│       ├── ResultsDetail.css
│       ├── SchemaTagging.jsx     # Schema tagging form
│       └── SchemaTagging.css
├── index.html               # HTML entry point
├── vite.config.js           # Vite configuration with API proxy
├── package.json             # Dependencies & scripts
└── README.md                # This file
```

## Getting Started

### Prerequisites

- Node.js 16+ and npm/pnpm
- Backend server running on `http://localhost:5000` (configurable via environment)

### Installation

```bash
cd frontend
npm install
```

### Development

Start the development server:

```bash
npm run dev
```

The app will be available at `http://localhost:3000` and will proxy API requests to `http://localhost:5000`.

### Production Build

```bash
npm run build
npm run preview
```

## Usage

### Upload a File

1. Drag a file onto the upload zone or click to select
2. Supported formats: CSV, Excel (.xlsx, .xls), JSON, XML
3. Maximum file size: 50MB

### View Validation Results

After upload, results are displayed in two sections:

- **Hard Gates (Phases 1-2)**: Required checks that must pass
  - If any FAILED, validation stops
  - Shows summary of failures for each phase

- **Findings (Phases 3-7)**: Informational and warning findings
  - Only displayed if hard gates passed
  - Shows count of warnings and info items per phase

Click on any phase card to view detailed findings.

### Explore Findings Details

In the detail modal:

- **Affected Rows**: Lists which rows have issues
- **Details**: Human-readable explanation
- **Examples**: Sample values showing the issue
- **Value**: The raw data value

### Tag a Schema

After validation passes:

1. Click "Next: Tag Schema"
2. Select existing schema or create new one
3. Optionally add a description
4. Click "Tag Schema"

The file and validation results are now associated with the schema.

## API Integration

The frontend connects to these backend endpoints:

```javascript
POST /validate
  Request: multipart/form-data with file
  Response: { report: {...}, file_hash: "..." }

POST /schema/tag
  Request: { file_hash, schema_name, description }
  Response: { success: true, message: "..." }

GET /schemas
  Response: ["schema1", "schema2", ...]

GET /schema/<name>
  Response: { name, description, columns_json, ... }
```

### Environment Configuration

Control the API base URL via environment variable:

```bash
# In .env.local
REACT_APP_API_URL=http://localhost:5000
```

Or modify `src/api.js` line 1 to change the default.

## Component API

### App

Main orchestration component managing the workflow flow.

### UploadZone

Drag-and-drop file upload with validation.

```jsx
<UploadZone 
  onFileSelected={(file) => {}} 
  isLoading={false} 
/>
```

### ValidationResults

Display validation phases and findings.

```jsx
<ValidationResults
  report={report}
  onRetry={() => {}}
  onTagSchema={(report) => {}}
/>
```

### ResultsDetail

Modal for viewing detailed findings.

```jsx
<ResultsDetail
  phase={phase}
  onClose={() => {}}
/>
```

### SchemaTagging

Form for associating file with schema.

```jsx
<SchemaTagging
  report={report}
  onSuccess={(result) => {}}
  onCancel={() => {}}
/>
```

## Styling

All styles are scoped to components using CSS modules or BEM-style naming. Global styles in `src/index.css`.

### Color Scheme

- Success (PASSED): #4caf50 (green)
- Failed (FAILED): #f44336 (red)
- Warning: #ff9800 (orange)
- Info: #2196f3 (blue)
- Primary: #0066cc (blue)

### Responsive

Mobile-first design with breakpoints:
- Desktop: 1200px max width
- Tablet: 768px
- Mobile: 480px

## Error Handling

- **Network Errors**: Displayed globally at top of page
- **File Validation**: Inline feedback (type, size)
- **API Errors**: Caught and displayed in appropriate component
- **Graceful Degradation**: Continues even if schema list fails to load

## Testing

### Manual Testing Checklist

- [ ] Upload valid CSV → See mock results
- [ ] Upload invalid file type → See error
- [ ] Upload oversized file (>50MB) → See error
- [ ] Click phase card → See details modal
- [ ] Download report → JSON file created
- [ ] Create new schema → Success message
- [ ] Select existing schema → Success message
- [ ] Upload another file → Reset to upload screen

### Mock Data

When backend is unavailable, the app uses fallback mock data. Update mock data in development by modifying the API response in `src/api.js`.

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Android)

## Performance

- Vite for fast development and optimized builds
- Code splitting by component
- CSS optimized for production
- Lazy loading of modals

## Troubleshooting

### App won't connect to backend

Check that:
1. Backend is running on `http://localhost:5000`
2. Backend responds to `GET /` (health check)
3. Browser console shows actual error message
4. Check Vite proxy config in `vite.config.js`

### Styles not loading

- Clear browser cache (Cmd+Shift+R on Mac)
- Restart dev server (`npm run dev`)
- Check CSS file paths in components

### File upload fails

- Confirm file format is supported (CSV, Excel, JSON, XML)
- Check file size is under 50MB
- Verify backend `/validate` endpoint accepts multipart/form-data

## Future Enhancements

- [ ] Real-time progress indicator
- [ ] File preview before upload
- [ ] Batch upload support
- [ ] Advanced filtering/sorting of results
- [ ] Schema version history
- [ ] Custom validation rules UI
- [ ] Comparison view for multiple uploads
- [ ] Data quality score visualization

## License

DataHubSpecs (TBD)

## Contact

For issues, questions, or contributions, contact the DataHubSpecs team.
