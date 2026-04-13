# Quick Start Guide

Get the DataHubSpecs frontend running in 2 minutes.

## Prerequisites

- Node.js 16+ installed
- Backend running on `http://localhost:5000` (optional for testing with mock data)

## Installation & Run

```bash
cd frontend
npm install
npm run dev
```

Open browser to `http://localhost:3000`

## What You Can Do

### Upload a File

1. Drag CSV/Excel/JSON/XML file onto the upload zone
2. Or click to select from disk
3. See validation results

### View Results

- **Green cards** = Passed checks
- **Red cards** = Failed checks (validation stops)
- **Orange/Blue cards** = Warnings/Info (only if gates passed)
- **Click card** = See detailed findings

### Tag Schema

After passing validation:
1. Click "Next: Tag Schema"
2. Choose existing schema or create new
3. Add optional description
4. Click "Tag Schema"
5. See success message

### Download Report

Click "Download Full Report" to get JSON file

## File Limits

- Types: CSV, Excel (.xlsx, .xls), JSON, XML
- Max size: 50MB

## Architecture

```
App (workflow state)
├── UploadZone (file input)
├── ValidationResults (phase display)
│   └── ResultsDetail (modal for details)
└── SchemaTagging (schema form)
```

## API Connection

Frontend connects to:
- `POST /validate` - Upload and validate file
- `POST /schema/tag` - Tag with schema
- `GET /schemas` - List schemas
- `GET /schema/<name>` - Get schema details

Change API URL: Edit line 1 in `src/api.js` or set `REACT_APP_API_URL` env var

## Development Commands

```bash
npm run dev       # Start dev server (hot reload)
npm run build     # Create production build
npm run preview   # Preview production build
npm run lint      # Run ESLint
```

## Styling

- Global styles: `src/index.css`
- App styles: `src/App.css`
- Component styles: `src/components/*.css`

All styles are standalone (no CSS modules), use BEM naming for components.

## Testing Without Backend

The app works with mock data. The `validateFile()` function in `src/api.js` returns sample results when the backend is unavailable.

To test:
1. Backend down = Mock data
2. Backend up = Real validation

No code changes needed.

## Troubleshooting

**"Cannot connect to server"**
- Check backend is running on :5000
- Check browser console for actual error

**"File type not supported"**
- Upload only: CSV, Excel, JSON, XML
- Check file extension

**Styles not loading**
- Hard refresh: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows/Linux)
- Restart dev server

**Port 3000 already in use**
```bash
# Kill process on port 3000, or:
npm run dev -- --port 3001
```

## Key Files

| File | Purpose |
|------|---------|
| `src/App.jsx` | Main app, workflow state |
| `src/api.js` | API client |
| `src/components/UploadZone.jsx` | File upload |
| `src/components/ValidationResults.jsx` | Phase cards |
| `src/components/ResultsDetail.jsx` | Detail modal |
| `src/components/SchemaTagging.jsx` | Schema form |

## Next Steps

1. Run the app: `npm run dev`
2. Upload a test file
3. Review validation results
4. Tag with schema
5. Check browser console for any errors

For full documentation, see `README.md`
