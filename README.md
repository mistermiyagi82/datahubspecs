# DataHub Specs — Part 1 MVP

> **Data validation and schema registry system** with 48 comprehensive validation checks across 7 validation phases.

## Overview

DataHubSpecs Part 1 is a general-purpose data validation engine that validates CSV, Excel, JSON, and XML files through structured checks, generates detailed reports, and enables schema tagging for recurring dataset tracking.

**Key Features:**
- 48 MVP validation checks organized in 7 phases (file, structure, statistics, content, consistency, statistical analysis, intelligent analysis)
- Self-registering validator functions (Function/Rule Registry pattern)
- Manual schema tagging with version tracking and change detection
- FastAPI backend with PostgreSQL database
- React frontend with drag-drop file upload and detailed error drilling
- Comprehensive validation reports with quality status tagging

## Architecture

```
datahubspecs/
├── src/                          # Python backend
│   ├── config.py                 # Configuration and constants
│   ├── database.py               # SQLAlchemy models and initialization
│   ├── engine.py                 # ValidationEngine orchestration
│   ├── rule_registry.py          # Self-registering validator registry (Gap 7)
│   ├── schema_registry.py        # Schema storage and version tracking (Gap 3)
│   ├── server.py                 # FastAPI application and endpoints
│   ├── validators/               # Validation functions (all 48 checks)
│   │   ├── phase1.py             # File checks (10 validators)
│   │   ├── phase2.py             # Structure checks (13 validators)
│   │   ├── phase3.py             # Statistics (7 validators)
│   │   ├── phase4.py             # Content validation (12 validators)
│   │   ├── phase5.py             # Consistency checks (2 validators)
│   │   ├── phase6.py             # Statistical analysis (2 validators)
│   │   └── phase7.py             # Intelligent analysis (2 validators)
│   └── __init__.py
├── frontend/                     # React frontend
│   ├── src/
│   │   ├── App.jsx               # Main app orchestration
│   │   ├── api.js                # Backend API client
│   │   ├── components/           # React components
│   │   │   ├── UploadZone.jsx
│   │   │   ├── ValidationResults.jsx
│   │   │   ├── ResultsDetail.jsx
│   │   │   ├── SchemaTagging.jsx
│   │   │   └── *.css             # Component styling
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
├── pyproject.toml                # Python dependencies
├── sample_data.csv               # Sample test data
└── README.md                     # This file
```

## Installation

### Prerequisites
- Python 3.9+
- Node.js 16+
- PostgreSQL 12+ (local or remote)

### Backend Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .

# Set environment variables (optional, defaults provided)
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/datahub"
export SERVER_HOST="0.0.0.0"
export SERVER_PORT="5000"
export DEBUG="False"
```

### Frontend Setup

```bash
cd frontend
npm install
```

## Running the Application

### Start Backend

```bash
# Ensure PostgreSQL is running
# Create database (if not exists):
# createdb datahub

# Run server
python -m src.server

# Server will start on http://localhost:5000
```

**API Endpoints:**
- `POST /validate` — Upload file for validation
- `POST /schema/tag` — Tag file with schema name
- `GET /schema/<name>` — Get schema definition and upload history
- `GET /schemas` — List all registered schemas
- `GET /health` — Health check

### Start Frontend

```bash
cd frontend
npm run dev

# Frontend will start on http://localhost:5173
```

## Usage

### Basic Validation Flow

1. **Upload** — Drag-drop or select a CSV/Excel/JSON/XML file
2. **Validate** — System runs 48 checks across 7 phases:
   - Phase 1: File structure and integrity checks (HARD-GATE: stops if any FAIL)
   - Phase 2: Format and structure validation (HARD-GATE: stops if any FAIL)
   - Phase 3: Statistical analysis and type detection
   - Phase 4: Content validation and data quality checks
   - Phase 5: Cross-field consistency checks
   - Phase 6: Statistical outlier detection
   - Phase 7: Intelligent data interpretation
3. **Review Results** — Examine validation findings with drill-down detail views
4. **Tag Schema** — Optionally tag file with schema name for future tracking
5. **Download Report** — Export full validation report as JSON

### Schema Tagging Workflow

After validation passes Phases 1-2:
1. Click "Tag Schema" button
2. Select existing schema or create new schema
3. Provide optional description
4. Save

On subsequent uploads with same schema tag:
- System compares file structure to original schema
- Alerts user to any column additions/removals/renames
- Enables trend analysis across versions

## Validation Framework

All 48 checks return structured results with:
- `check_id` — Unique identifier (e.g., "1.1", "2.3")
- `status` — PASSED | FAILED | WARNING | INFO
- `message` — Human-readable explanation
- `quality_status` — high | medium | low (for downstream use)
- `rows_affected` — Array of row numbers (if applicable)

### Phase Descriptions

**Phase 1 — Bestandscontrole (File Check)**
- File exists and is accessible
- Format recognized (CSV, Excel, JSON, XML)
- File is not empty
- Encoding valid (UTF-8, Latin-1, etc.)
- Delimiter consistent (for CSV)
- Structural integrity (not corrupted)
- File size ≤ 50MB
- Column widths defined (for fixed-width)
- Repeating elements detected (XML/JSON)
- Root type valid (JSON)

**Phase 2 — Structuurherkenning (Structure Recognition)**
- Column headers valid, unique, non-empty
- Consistent column count across rows
- No empty rows/columns
- File dimensions sensible
- Sheets validated (Excel)
- Hidden rows/columns detected
- Consistent array structure (JSON)
- No duplicate key names
- Nesting depth acceptable
- Merged cells detected (Excel)
- Formulas detected (Excel)
- Repeated header rows detected
- Signs of manual editing

**Phase 3 — Beschrijvende Statistieken (Descriptive Statistics)**
- Fill rate per column
- Data type detection (number/date/text/boolean/mixed)
- Uniqueness per column
- Most frequent values (top 5)
- Numeric statistics (min/max/mean/median/stddev)
- Date range
- Text length distribution

**Phases 4-7** — Content validation, consistency checks, statistical analysis, and intelligent interpretation

## Testing

### Manual Testing with Sample Data

```bash
# Sample CSV is included:
curl -X POST http://localhost:5000/validate \
  -F "file=@sample_data.csv"

# Response: Full validation report in JSON
```

### Test with Your Own File

Use the web UI at `http://localhost:5173` or POST to `/validate` endpoint.

## Database Schema

**Tables:**
- `schemas` — Registered data schemas with column definitions
- `validation_results` — Validation report storage
- `schema_tags` — Links files to schemas for tracking
- `rule_executions` — Tracks which rules executed per validation

## Configuration

Environment variables (see `src/config.py`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/datahub` | PostgreSQL connection string |
| `SERVER_HOST` | `0.0.0.0` | Server bind address |
| `SERVER_PORT` | `5000` | Server port |
| `DEBUG` | `False` | Enable debug mode |

## Development

### Adding a New Validator

1. Create validator function in appropriate phase file (`src/validators/phaseN.py`)
2. Decorate with `@registry.register(check_id="X.Y", name="...", phase=N)`
3. Return dict with `passed`, `message`, `details` keys
4. Validator auto-registers on module import

Example:

```python
@registry.register(
    check_id="1.11",
    name="New Check",
    phase=1,
    description="What this checks"
)
def validate_new_check(df: pd.DataFrame, **kwargs) -> Dict[str, Any]:
    """Check description."""
    # Implementation
    return {
        "passed": True,
        "message": "Check passed",
        "details": {"key": "value"}
    }
```

### Adding a New Frontend Component

1. Create component in `frontend/src/components/`
2. Export from component's `__init__` or import directly in App.jsx
3. Add component-specific CSS file

## Troubleshooting

**Database Connection Error:**
- Verify PostgreSQL is running: `psql -U postgres`
- Check DATABASE_URL environment variable
- Ensure database exists: `createdb datahub`

**Port Already in Use:**
- Change `SERVER_PORT` environment variable
- Or kill existing process: `lsof -i :5000`

**Frontend Can't Reach Backend:**
- Verify backend is running on configured port
- Check `API_BASE_URL` in `frontend/src/api.js`
- Ensure CORS is enabled (check server.py)

**Validators Not Registering:**
- Verify imports in `src/validators/__init__.py`
- Check decorator syntax: `@registry.register(...)`
- Ensure phase files are in `src/validators/` directory

## Architecture Decisions (Gap Resolutions)

See `.planning/STATE.md` for detailed gap analysis and decisions:
- **Gap 2:** Product vision is authoritative, design system adapts
- **Gap 3:** Manual schema tagging with version tracking (implemented)
- **Gap 4:** No in-place file editing (read-only validation)
- **Gap 5:** No external lookups (internal validation only)
- **Gap 6:** Architecture leads UI design
- **Gap 7:** Self-registering Function/Rule Registry (implemented)

## Production Considerations

**Not Ready for Production:**
- No authentication/authorization
- Single-user only
- No rate limiting
- Synchronous validation (blocks on large files)
- SQLite/test database setup

**For Production:**
- Add user authentication (OAuth/JWT)
- Implement multi-tenancy
- Add rate limiting and request queuing
- Implement async validation with Celery/RQ
- Use production PostgreSQL setup
- Add comprehensive error logging
- Implement metrics and monitoring
- Add API documentation (Swagger/OpenAPI)

## Support

For questions or issues:
1. Check `.planning/STATE.md` for project context
2. Review `.planning/REQUIREMENTS.md` for validation framework details
3. See `docs/DEMO_PLAN.md` for implementation approach
4. Check validator source files for implementation details

## License

Internal use only - DataHub Specs Project

---

**Version:** 0.1.0  
**Last Updated:** April 13, 2026  
**Project Status:** Part 1 MVP Complete
