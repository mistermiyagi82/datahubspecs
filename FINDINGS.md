# DataPraat — Code Review Findings

> Reviewed 2026-04-14. Ranked by production impact.

---

## 🔴 Critical — fix before going online

### 1. Temp files never deleted
**`packages/backend/app/api/v1/upload.py:36`**

`tempfile.mkdtemp()` creates a directory that is never removed. At 170 MB per upload, disk space
exhausts quickly in production.

**Fix:** use `tempfile.TemporaryDirectory()` as a context manager, or explicitly call
`shutil.rmtree(tmp_dir)` after `validation_complete` is yielded.

---

### 2. In-memory stores grow unbounded
**`packages/backend/app/api/v1/upload.py:19-20`**

`_reports` and `_contexts` are module-level dicts with no TTL, eviction, or cleanup. Every upload
adds an entry that never leaves.

**Fix:** delete `_contexts[report_id]` after streaming completes. Add a background task or TTL
mechanism to expire old entries. Long-term: use Redis or a database.

---

### 3. No authentication on any endpoint
**`packages/backend/app/api/v1/upload.py`, `packages/backend/app/api/v1/health.py`**

Anyone with the URL can upload files and retrieve reports. No auth layer exists.

**Fix:** add API key or JWT validation before going online. At minimum, gate behind a reverse proxy
with HTTP basic auth. Add a `Depends(verify_token)` FastAPI dependency.

---

### 4. File path traversal
**`packages/backend/app/api/v1/upload.py:38`**

`file.filename` is used directly in path construction. A filename of `../../etc/passwd` could
escape the temp directory.

**Fix:**
```python
safe_name = pathlib.Path(file.filename or "upload").name
file_path = tmp_dir / safe_name
```

---

### 5. XXE vulnerability in XML parser
**`packages/backend/app/parsing/xml_parser.py:18`**

`etree.parse()` with default settings is vulnerable to XML External Entity injection. The
`# noqa: S320` comment acknowledges the warning without fixing it.

**Fix:**
```python
parser = etree.XMLParser(load_dtd=False, no_network=True, resolve_entities=False)
tree = etree.parse(ctx.file_path, parser)
```

---

## 🟠 High — causes real bugs or maintenance pain

### 6. Double-streaming the same report
**`packages/backend/app/api/v1/upload.py:67`**

The stream endpoint can be called multiple times on the same `report_id`. `FileContext` is mutated
in-place during phase 1 (dataframe, encoding, delimiter set). A second call produces corrupt
results.

**Fix:** pop from `_contexts` when streaming starts:
```python
ctx, config = _contexts.pop(report_id)
```
Return 409 if `report_id` not in `_contexts` but is in `_reports`.

---

### 7. `StatusIcon` / `StatusBadge` defined locally in Sectie1
**`packages/frontend/components/sections/Sectie1Bestandscontrole.tsx:12-125`**

These components are copy-pasted into multiple section files. The same status rendering logic lives
in several places. `components/shared/CheckProgressItem.tsx` already exists — these should live
there.

**Fix:** move both components to `components/shared/`, export and import them in all sections.

---

### 8. Phase name mapping defined twice
**`packages/backend/app/engine/registry.py:7-15` and `packages/backend/app/engine/pipeline.py:62-70`**

`PHASE_NAMES` and the Dutch summary names are defined in two places with slight differences. They
will drift over time.

**Fix:** define once in `registry.py`, import in `pipeline.py`.

---

### 9. Section labels duplicated in frontend
**`packages/frontend/lib/reducer.ts:20-27` and `packages/frontend/lib/types.ts:195-201`**

`SECTION_LABELS` and the `labels` record inside `createSections()` are the same mapping. One will
drift.

**Fix:** use `SECTION_LABELS` from `types.ts` directly inside `createSections()`.

---

### 10. `statistics: Record<string, unknown>` unsafe casting
**`packages/frontend/lib/types.ts:34, 101`**

Phase statistics are cast throughout the frontend with `as string`, `as number`, etc. with no
compile-time safety. If a check renames a key, it silently returns `undefined`.

**Fix:** define typed interfaces:
```ts
interface Phase1Stats { encoding: string; delimiter: string; }
interface Phase2Stats { row_count: number; column_count: number; column_names: string[]; }
```
Cast once at the SSE boundary; everything downstream is typed.

---

### 11. Broad `except Exception` swallows programming errors
**Multiple check files in `phase2_structure/` and `phase1_file/`**

Several checks catch all exceptions and return empty findings. A bug in check logic fails silently —
users see a passing validation when the check never ran.

**Fix:** catch only the expected exceptions (`OSError`, `KeyError`, `ValueError`). Let unexpected
ones propagate so the pipeline emits a `pipeline_error` event.

---

### 12. Mock mode uses conditional hooks
**`packages/frontend/app/(app)/validatie/page.tsx:20-40`**

`MOCK_MODE` switches between `useDashboard()` and `useMockDashboard()` at the component top level.
React's rules of hooks prohibit conditional hook calls — latent crash risk if the constant ever
becomes dynamic.

**Fix:** unify into one hook that accepts a mode flag internally, or remove mock mode from the
production component entirely and use a separate route.

---

### 13. `total_checks` off-by-one in progress tracking
**`packages/backend/app/engine/pipeline.py:100-105`**

`pipeline_start` counts enabled checks, but `check_skipped` is also emitted for
format-non-applicable checks (which ARE counted) and for disabled checks (which are NOT). The
frontend `completedChecks` counter can therefore exceed `totalChecks`.

**Fix:** count all checks that will emit any event (enabled OR skipped-for-format), or stop
incrementing `completedChecks` for disabled-check skip events.

---

## 🟡 Medium — worth fixing, not urgent

### 14. Openpyxl workbook not closed on exception
**`packages/backend/app/parsing/excel_parser.py`**

`wb.close()` is only called at the end of the function. An exception mid-parse leaks the file
handle.

**Fix:** `try/finally` or `with openpyxl.load_workbook(...) as wb:`.

---

### 15. `check_skipped` for pipeline-stopped phases has no `name`
**`packages/backend/app/engine/pipeline.py:114-129`**

When a blocking phase fails and all subsequent phases are skipped, those skip events carry no
`name` field. Fixed for format-non-applicable skips but not for this branch.

**Fix:** pass `check.name` in the pipeline-stopped skip block too.

---

### 16. `FileContext` accumulates everything
**`packages/backend/app/models/file_context.py`**

One dataclass holds phase 1 metadata, phase 2 structure, phase 3 stats, the full DataFrame, raw
JSON, XML tree, and a freeform `metadata` dict. Any check can write anything anywhere.

**Fix:** split into `FileMetadata` (pre-parse) and `ParsedFile` (post-parse). Makes ownership
clear, prevents accidental cross-phase coupling, and reduces memory footprint after phase 1 data
is no longer needed.

---

### 17. `PipelineRunner` does too much
**`packages/backend/app/engine/pipeline.py`**

250+ lines handling phase ordering, skip logic, SSE event generation, status computation, and
report assembly in one class. Adding a new event type or status rule requires touching this file.

**Fix:** extract `_build_report()` and `_build_phase_result()` as standalone functions (easy win).
Longer-term: separate `EventEmitter` from `ReportAssembler`.

---

### 18. `columnCardMap` rebuilt on every render
**`packages/frontend/app/(app)/validatie/page.tsx`**

`new Map(columnCards.map(...))` runs on every render, including renders unrelated to column data.

**Fix:**
```ts
const columnCardMap = useMemo(
  () => new Map(columnCards.map((c) => [c.name, c])),
  [columnCards]
)
```

---

### 19. Regex patterns likely recompiled per row
**Phase 4 check files**

Several content-validation checks use `re.search()` inside row-level loops without pre-compiling.

**Fix:** `PATTERN = re.compile(r'...')` at module level.

---

### 20. `allow_credentials=True` unnecessarily set
**`packages/backend/app/main.py:28`**

`allow_credentials=True` is only needed when using cookies or session auth. With API keys it is
unnecessary, and it prevents using wildcard origins later.

**Fix:** remove `allow_credentials=True` until cookie-based auth is actually implemented.

---

## 🔵 Low / housekeeping

### 21. Unused `config` parameter in multiple checks
Accepted in the method signature but never read. Either remove it or make the lint rule enforce
usage.

### 22. Anthropic API errors not distinguished
**`packages/backend/app/checks/phase7_ai/c0701_semantic_columns.py`**

Rate limit, auth failure, and network error all return the same "AI-analyse mislukt" message.
Catch `anthropic.APIError` subtypes separately for meaningful error reporting.

### 23. Phase 7 AI check is a synchronous HTTP call
`c0701` calls the Anthropic API synchronously inside `check.execute()`. With `run_in_executor`
this is fine, but it holds a thread-pool slot for the full API round-trip. Consider making it
async-native.

### 24. `SECTION_LABELS` / phase-to-section mapping implicit
The mapping from pipeline phases (1–7) to frontend sections (1–5) is spread across both
`reducer.ts` and `types.ts`. If phases are reordered the mapping breaks silently in one or both
places. Centralise and document.

---

## Priority shortlist

| # | Issue | Effort |
|---|-------|--------|
| 1 | Temp file cleanup | S |
| 4 | Path traversal fix | S |
| 6 | Double-stream guard | S |
| 13 | `total_checks` off-by-one | S |
| 3 | Authentication | M |
| 5 | XXE in XML parser | S |
| 7 | StatusIcon deduplication | S |
| 10 | Typed phase statistics | M |
| 2 | Bounded in-memory stores | M |
| 16 | Split FileContext | L |
