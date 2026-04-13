# DataPraat Part 1 MVP — Agentic Build Specification

**Objective:** Build a fully functional MVP in one agentic pass (~1 hour). No planning phases, no approvals. Just execute.

---

## What Gets Built

### Backend (Python/Node)
- File upload endpoint (POST /validate)
- 48 validation functions (all implemented)
- SQLite/DuckDB database for schema storage
- JSON report generation
- Single executable script or web server

### Frontend (React/Vue/Plain HTML+JS)
- Single page: upload form + results display
- Stap 1, 2, 3 results shown (file check, structure, content)
- Schema tagging UI (after validation)
- No routing complexity, no fancy components

### Database
- One table: schemas (id, name, description, columns_json, created_at)
- One table: uploads (id, schema_id, file_hash, validation_result_json, uploaded_at)
- Simple.

---

## The 48 Validators (All Required)

**Phase 1 (10 checks):**
```
1.1 File exists
1.2 Format recognition (CSV/Excel/JSON/XML)
1.3 Not empty
1.4 Encoding detection
1.5 Delimiter detection (CSV)
1.6 Structural integrity (parseable)
1.7 File size ≤ 50MB
1.8 Column widths defined (Fixed-width)
1.9 Repeating element (XML/YAML)
1.10 Root type (JSON)
```

**Phase 2 (13 checks):**
```
2.1 Column headers valid (unique, non-empty)
2.2 Consistent column count
2.3 Empty rows & columns
2.4 File dimensions (rows, cols)
2.5 Sheets validated (Excel)
2.6 Hidden rows/columns
2.7 Consistent array structure (JSON)
2.8 No duplicate key names
2.9 Nesting depth acceptable
2.10 Merged cells
2.11 Formulas in cells
2.12 Repeated header rows
2.13 Signs of manual editing
```

**Phase 3 (7 checks):**
```
3.1 Fill rate per column
3.2 Data type detection (number/date/text/boolean/mixed)
3.3 Uniqueness per column
3.4 Most frequent values (top 5)
3.5 Numeric statistics (min/max/mean/median/stddev)
3.6 Date range
3.7 Text length
```

**Phase 4 (12 MVP checks):**
```
4.1 Empty and whitespace cells
4.2 Required columns filled
4.3 Correct value type
4.4 Valid and consistent dates
4.5 Numbers without formatting noise
4.11 Value on allowed list
4.12 Value outside range
4.13 Duplicate rows and keys
4.16 Known placeholder values
4.17 Number notation ambiguity (Dutch vs international)
4.18 Leading zeros lost
4.19 Inconsistent spelling/whitespace
```

**Phase 5 (2 MVP checks):**
```
5.1 Dates in logical order (start ≤ end)
5.2 Amounts add up (P × Q = Total)
```

**Phase 6 (2 MVP checks):**
```
6.1 Statistical outliers (IQR or 3-sigma)
6.6 Homogeneity detection (>80% same value)
```

**Phase 7 (2 MVP checks):**
```
7.1 Semantic column interpretation (column name + sample → likely meaning)
7.5 Data quality score (0-100, weighted by errors/warnings)
```

---

## Architecture (Python Backend + React Frontend)

### Tech Stack
- **Backend:** Python (pyproject.toml, src/ package)
- **Database:** PostgreSQL (with TimescaleDB potential)
- **Frontend:** React (simple, minimal)
- **Server:** FastAPI (async, JSON responses)

### Backend Project Structure (VDDMCP-style)
```
datahubspecs/
├── pyproject.toml (dependencies: fastapi, psycopg2/sqlalchemy, pandas, openpyxl, etc.)
├── src/
│   ├── __init__.py
│   ├── config.py (DB_PATH, DATABASE_URL, constants)
│   ├── database.py (PostgreSQL connection, schema setup)
│   ├── rule_registry.py (RuleRegistry class - Gap 7)
│   ├── schema_registry.py (SchemaRegistry class - Gap 3)
│   ├── engine.py (ValidationEngine - orchestrates all phases)
│   ├── validators/
│   │   ├── __init__.py
│   │   ├── phase1.py (10 validators, self-register)
│   │   ├── phase2.py (13 validators, self-register)
│   │   ├── phase3.py (7 validators, self-register)
│   │   ├── phase4.py (12 validators, self-register)
│   │   ├── phase5.py (2 validators, self-register)
│   │   ├── phase6.py (2 validators, self-register)
│   │   └── phase7.py (2 validators, self-register)
│   └── server.py (FastAPI app, /validate endpoint)
├── frontend/
│   ├── package.json
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   └── ValidationFlow.jsx
│   │   └── components/
│   │       ├── UploadZone.jsx
│   │       ├── ResultsDisplay.jsx
│   │       └── SchemaTagging.jsx
│   └── index.html
└── README.md
```

### PostgreSQL Schema
```sql
-- Schemas table
CREATE TABLE schemas (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL UNIQUE,
  description TEXT,
  columns_json JSONB,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Uploads table
CREATE TABLE uploads (
  id SERIAL PRIMARY KEY,
  schema_id INT REFERENCES schemas(id),
  file_hash VARCHAR(255) NOT NULL,
  file_name VARCHAR(255),
  validation_result_json JSONB,
  quality_status VARCHAR(50),
  uploaded_at TIMESTAMPTZ DEFAULT now()
);

-- Index for fast schema lookups
CREATE INDEX idx_schemas_name ON schemas(name);
CREATE INDEX idx_uploads_schema_id ON uploads(schema_id);
CREATE INDEX idx_uploads_file_hash ON uploads(file_hash);
```

### Validator Function Signature
```python
def validate_X(file_data) -> dict:
    """
    Returns:
    {
        "check_id": "1.1",
        "status": "PASSED" | "FAILED" | "WARNING" | "INFO",
        "message": "human readable",
        "value": any,
        "rows_affected": [1, 5, 10] or None
    }
    """
```

### Validation Engine Flow
```
user uploads file
    ↓
phase1_checks() → [result1, result2, ..., result10]
    ↓
if any FAILED: return REJECTED report (stop)
    ↓
phase2_checks() → [result1, ..., result13]
    ↓
if any FAILED: return REJECTED report (stop)
    ↓
phase3_checks() → [...7 results...]
    ↓
phase4_checks() → [...12 results...]
    ↓
phase5_checks() → [...2 results...]
    ↓
phase6_checks() → [...2 results...]
    ↓
phase7_checks() → [...2 results...]
    ↓
aggregate all results → JSON report
    ↓
user sees report + schema tagging UI
```

### API Endpoints

**POST /validate**
- Accept: file upload
- Returns: `{ report: {...}, file_hash: "..." }`

**POST /schema/tag**
- Accept: `{ file_hash, schema_name, description }`
- Store in DB

**GET /schema/<name>**
- Return: schema definition + upload history

**GET /health**
- Returns: {"status": "ok"}

---

## Frontend (Minimal)

**Single HTML page with:**
- File drop zone (drag-drop)
- Upload button
- Progress indicator (uploading...)
- Results table showing:
  - Phase 1 results (all 10)
  - Phase 2 results (all 13)
  - Phase 3 results (all 7)
  - Phase 4-7 results summary (count of errors/warnings)
- Schema tagging form (after validation succeeds)
- Download report button (JSON)

**No routing, no components library.** Just vanilla HTML/JS or minimal React.

---

## How Agents Build This

### Agent 1: Backend Setup + Phases 1-3 Validators
- Create Flask app with /validate endpoint
- Implement all Phase 1 checks (10 functions)
- Implement all Phase 2 checks (13 functions)
- Implement all Phase 3 checks (7 functions)
- Test with sample CSV

### Agent 2: Phases 4-7 Validators + Schema Registry
- Implement Phase 4 checks (12 functions)
- Implement Phase 5-7 checks (6 functions)
- Build schema_registry.py (store/compare)
- Build validation engine (orchestrate all phases)
- Test end-to-end with sample CSV

### Agent 3: Frontend + Integration
- Build simple HTML form + results display
- Build API client (JavaScript)
- Connect upload → backend → results display
- Add schema tagging UI
- Test in browser

### Agent 4: Polish + Verification
- Test all 48 validators with edge cases
- Verify JSON report format
- Test end-to-end: upload → validate → tag schema → re-upload
- Ensure database persists correctly

---

## Success Criteria (Final Verification)

- [ ] CLI works: `python backend/server.py` starts server
- [ ] Endpoint works: POST /validate accepts CSV, returns JSON report
- [ ] All 48 validators implemented and return correct format
- [ ] Phase 1-2 checks stop validation on FAILED
- [ ] Phase 3-7 checks continue even on errors (produce warnings/info)
- [ ] Results tagged with quality_status
- [ ] Schema tagging UI saves to database
- [ ] Re-upload with same schema detects column changes
- [ ] Frontend displays results correctly
- [ ] End-to-end: upload CSV → see results → tag schema → upload again → compare

---

## What Gets Skipped (Not MVP)

- ❌ Civic Tip component
- ❌ Multi-step wizard navigation
- ❌ Function/Rule Registry pattern (not needed yet)
- ❌ Complex schema versioning
- ❌ User authentication
- ❌ External lookups (BSN/gemeente)
- ❌ Advanced styling
- ❌ Tests (speed over rigor)

---

## Output Deliverable

When done, agents deliver:

1. **Live backend** running on localhost:5000
2. **Frontend** accessible in browser
3. **SQLite database** with persistent schema storage
4. **README.md** with: "python backend/server.py" to start
5. **48 validators** all working
6. **Sample output** showing validation report + schema tagging

**Total time target:** ~60 minutes for all agents to complete and integrate

---

## Agent Execution Order

1. **Agent 1 & 2 run in parallel** (backend validators)
2. **Agent 3 runs in parallel with 1-2** (frontend)
3. **Agent 4 runs last** (testing + verification)

All agents use the same repo, commit frequently, no merge conflicts by design (different files/modules).
