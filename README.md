# DataPraat — Data Validation Hub (Part 1 MVP)

A comprehensive data validation system that guarantees data integrity before downstream processing. Validates CSV, Excel, JSON, and XML files against 48 structured validation checks across 7 phases.

## Quick Start

### Prerequisites

- Python 3.9+
- pip or uv

### Installation

1. Clone the repository and install dependencies:

```bash
pip install -e .
```

Or with uv:

```bash
uv pip install -e .
```

2. Initialize the database (optional, for schema tagging):

```bash
python -c "from src.database import init_db; init_db()"
```

### Running the Backend Server

Start the FastAPI server:

```bash
python -m src.server
```

The server will be available at `http://localhost:5000`

### Health Check

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "ok",
  "service": "datahub-specs",
  "version": "0.1.0"
}
```

## Validation Phases

The system validates files through 7 phases:

| Phase | Name | Type | Behavior |
|-------|------|------|----------|
| 1 | Bestandscontrole (File Check) | Hard-gate | Stops validation on failure |
| 2 | Structuurherkenning (Structure) | Hard-gate | Stops validation on failure |
| 3 | Beschrijvende statistieken (Statistics) | Soft (warnings) | Continues, reports findings |
| 4 | Inhoudsvalidatie (Content) | Soft (warnings) | Continues, reports findings |
| 5 | Consistentiecontroles (Consistency) | Soft (warnings) | Continues, reports findings |
| 6 | Kruiscontrole (Cross-checks) | Soft (warnings) | Continues, reports findings |
| 7 | Aanbevelingen (AI/Semantic) | Soft (warnings) | Continues, reports findings |

**Total MVP checks: 48**

### Phase 1-2 (Hard-Gate)
If any check in Phase 1 or 2 fails, validation stops immediately and reports status as `invalid`.

### Phase 3-7 (Soft)
Checks run regardless of previous results. Failed checks generate warnings but validation continues.

## API Endpoints

### Validation

#### POST /validate
Validate a file.

**Request:**
```bash
curl -X POST http://localhost:5000/validate \
  -F "file=@test.csv" \
  -F "schema_name=my_schema" (optional)
```

**Response:**
```json
{
  "file_hash": "abc123...",
  "file_name": "test.csv",
  "status": "valid|invalid|warnings",
  "phases": {
    "1": {
      "name": "Bestandscontrole (File Check)",
      "status": "PASSED|FAILED",
      "checks": [...]
    },
    ...
  },
  "summary": {
    "total_checks": 48,
    "passed_checks": 42,
    "failed_checks": 6,
    "pass_rate": 87.5
  }
}
```

#### GET /validate/{file_hash}
Retrieve a previous validation result.

**Request:**
```bash
curl http://localhost:5000/validate/abc123...
```

### Schema Management

#### POST /schema
Create a new schema.

**Request:**
```bash
curl -X POST http://localhost:5000/schema \
  -F "name=my_schema" \
  -F "description=My first schema" \
  -F "columns_json=[{\"name\":\"id\",\"type\":\"integer\"},{\"name\":\"name\",\"type\":\"text\"}]"
```

**Response:**
```json
{
  "id": 1,
  "name": "my_schema",
  "description": "My first schema",
  "columns": [...],
  "created_at": "2026-04-13T10:30:00"
}
```

#### GET /schemas
List all registered schemas.

**Request:**
```bash
curl http://localhost:5000/schemas
```

#### GET /schema/{schema_name}
Get schema details and upload history.

**Request:**
```bash
curl http://localhost:5000/schema/my_schema
```

#### POST /schema/tag
Tag a validated file with a schema.

**Request:**
```bash
curl -X POST http://localhost:5000/schema/tag \
  -F "file_hash=abc123..." \
  -F "schema_name=my_schema"
```

#### GET /schema/{schema_name}/compare/{other_schema_name}
Compare two schemas.

**Request:**
```bash
curl http://localhost:5000/schema/schema1/compare/schema2
```

### Rules Management

#### GET /rules?phase=1
List registered validation rules.

**Request:**
```bash
curl "http://localhost:5000/rules"  # All rules
curl "http://localhost:5000/rules?phase=1"  # Phase 1 only
```

## Development

### Running Tests

The MVP uses manual end-to-end testing. To test the system:

1. Create a test CSV file
2. Upload it via POST /validate
3. Review the validation report
4. Tag the file with a schema via POST /schema/tag
5. Upload a different file and compare results

### Project Structure

```
src/
├── config.py              # Configuration
├── database.py            # Database models and initialization
├── rule_registry.py       # Validator registry
├── validation_engine.py   # Validation orchestration
├── schema_registry.py     # Schema management
├── server.py              # FastAPI server
├── validators/
│   ├── phase1.py         # File checks (10 validators)
│   ├── phase2.py         # Structure checks (13 validators)
│   ├── phase3.py         # Statistics (7 validators)
│   ├── phase4.py         # Content validation (12 validators)
│   ├── phase5.py         # Consistency (2 validators)
│   ├── phase6.py         # Statistical analysis (2 validators)
│   └── phase7.py         # AI/Semantic (2 validators)
└── validators_example.py # Import trigger for registration
```

## Key Architectural Decisions

1. **Self-registering validators** - Each validator registers itself via decorator at import time
2. **Hard-gate phases 1-2** - File and structure errors stop validation immediately
3. **Soft failures in phases 3-7** - Content/consistency issues generate warnings but continue
4. **No file editing** - Users fix files offline and re-upload
5. **Schema tagging** - Users tag validated files to track recurring datasets

## Configuration

Environment variables:

```bash
DATABASE_URL=postgresql://user:pass@localhost/datahub  # PostgreSQL or SQLite
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
DEBUG=False
```

## Database

The system uses SQLAlchemy ORM with the following tables:

- `schemas` - Registered data schemas
- `validation_results` - Validation reports (stored as JSON)
- `schema_tags` - File-to-schema associations
- `rule_executions` - Audit trail of rule executions

## What's Included (MVP)

✅ 48 validation checks across 7 phases
✅ Hard-gate logic for phases 1-2
✅ Soft validation for phases 3-7
✅ FastAPI server with full REST API
✅ Schema registry and tagging
✅ File hash-based deduplication
✅ Comprehensive JSON reports
✅ Self-registering rule system

## What's NOT Included (Part 2-3)

❌ File editing/transformation
❌ User authentication/multi-tenancy
❌ External data lookups (BSN, gemeente, etc.)
❌ Custom user-defined rules
❌ Advanced ML anomaly detection
❌ AI-driven insights (Part 3)

## License

DataPraat Part 1 (MVP) — 2026
