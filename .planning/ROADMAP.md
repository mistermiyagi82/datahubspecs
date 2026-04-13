# DataPraat — Product Roadmap

> **Project:** Data Validation System (Parts 1, 2, 3)  
> **Focus:** Part 1 (Validate & Understand) MVP  
> **Status:** Planning Phase  
> **Last Updated:** 2026-04-13  

---

## Product Vision

DataPraat is a general-purpose data validation system that **guarantees data integrity before any downstream processing**. It validates CSV, Excel, JSON, and XML uploads against 48 structured validation checks across 7 phases, generates detailed reports, and enables schema tagging for recurring dataset tracking.

The system is built in three parts:
- **Part 1 (Validate & Understand):** Read-only validation engine with 48 MVP checks → this roadmap
- **Part 2 (Transform & Trace):** Data transformation and warehouse integration (TBD, out of current scope)
- **Part 3 (Talk to Your Data):** AI-driven insights and anomaly reporting (TBD, out of current scope)

---

## Release Roadmap

### Phase 1: Vision & Architecture Documentation (Week 1)

**Goal:** Establish shared understanding of product vision, architecture decisions, and design direction

**Deliverables:**
- [x] `docs/DEMO_PLAN.md` — Implementation plan with all 7 gap decisions
- [x] `.planning/PROJECT.md` — Project context and scope
- [x] `.planning/REQUIREMENTS.md` — 48 MVP checks mapped to requirements
- [ ] `docs/PRODUCT_VISION.md` — Civic Curator persona, Civic Tip component, Part 1/2/3 architecture
- [ ] `docs/design/INPUT_SCHEMA_REGISTRY.md` — Schema tagging workflow and design
- [ ] `.planning/ROADMAP.md` — This document

**Exit Criteria:**
- All gap decisions documented and understood
- Architecture is leading (not design system)
- Product vision is authoritative
- Part 1 scope is clearly bounded

---

### Phase 2: Core Backend Services (Week 2-3)

**Goal:** Build validation engine and supporting infrastructure

**Deliverables:**

#### 2.1 Function/Rule Registry Service
- Validation functions self-register on initialization
- Registry stores: rule ID, name, description, check ID, function reference
- Discovery API: `registry.get(check_id)` → function
- Invocation API: `registry.run(check_id, params)` → result

**Files to create:**
- `services/RuleRegistry.ts` (or language equivalent)
  
**Exit Criteria:**
- [ ] Registry service can register and discover rules
- [ ] Rules auto-register on module init
- [ ] Registry is queryable by check ID and rule name

#### 2.2 Validation Engine (Phases 1-7)
Implement all 48 MVP validation functions, organized by phase:

**Phase 1 (File Check) — 10 checks:**
- File exists (1.1)
- Format recognition (1.2)
- Not empty (1.3)
- Encoding detection (1.4)
- Delimiter detection (1.5)
- Structural integrity (1.6)
- File size (1.7)
- Column widths defined (1.8)
- Repeating element (1.9)
- Root type (1.10)

**Phase 2 (Structure) — 13 checks:**
- Column headers valid (2.1)
- Consistent column count (2.2)
- Empty rows/columns (2.3)
- File dimensions (2.4)
- Sheets validated (2.5)
- Hidden rows/columns (2.6)
- Consistent array structure (2.7)
- No duplicate keys (2.8)
- Nesting depth (2.9)
- Merged cells (2.10)
- Formulas in cells (2.11)
- Repeated header rows (2.12)
- Signs of manual editing (2.13)

**Phase 3 (Statistics) — 7 checks:**
- Fill rate (3.1)
- Type detection (3.2)
- Uniqueness (3.3)
- Most frequent values (3.4)
- Numeric statistics (3.5)
- Date range (3.6)
- Text length (3.7)

**Phase 4 (Content) — 12 MVP checks:**
- Empty/whitespace cells (4.1)
- Required columns (4.2)
- Correct type (4.3)
- Valid dates (4.4)
- Numbers without noise (4.5)
- Values on list (4.11)
- Values in range (4.12)
- Duplicate rows/keys (4.13)
- Placeholder values (4.16)
- Number notation (4.17)
- Leading zeros (4.18)
- Spelling/whitespace (4.19)

**Phase 5 (Consistency) — 2 MVP checks:**
- Dates in order (5.1)
- Amounts add up (5.2)

**Phase 6 (Statistical) — 2 MVP checks:**
- Outliers (6.1)
- Homogeneity (6.6)

**Phase 7 (Intelligent) — 2 MVP checks:**
- Semantic interpretation (7.1)
- Quality score (7.5)

**Files to create:**
- `services/ValidationEngine.ts` — Orchestrates all phases
- `validators/phase1/*.ts` — 10 file check functions
- `validators/phase2/*.ts` — 13 structure check functions
- `validators/phase3/*.ts` — 7 statistics functions
- `validators/phase4/*.ts` — 12 content validation functions
- `validators/phase5/*.ts` — 2 consistency check functions
- `validators/phase6/*.ts` — 2 statistical analysis functions
- `validators/phase7/*.ts` — 2 AI analysis functions

**Exit Criteria:**
- [ ] All 48 functions implemented and registered
- [ ] Validation engine orchestrates phases in sequence
- [ ] Phase 1-2 checks hard-gate (FAILED stops)
- [ ] Phases 3-7 continue on errors (produce findings)
- [ ] All results tagged with quality_status
- [ ] Results serializable to JSON report format

#### 2.3 Input Schema Registry Backend
- Schema CRUD: create, read, update, delete schemas
- Schema versioning: track when structure changed
- Upload history: link uploads to schema versions
- Schema comparison: detect column additions/removals/renames
- Change notification: flag structural differences for user approval

**Files to create:**
- `services/SchemaRegistry.ts`
- Database schema (tables: schemas, schema_versions, uploads, schema_mappings)

**Exit Criteria:**
- [ ] Schema storage working
- [ ] Version tracking working
- [ ] Comparison detects structural changes
- [ ] Upload history queryable

---

### Phase 3: UI Components & Integration (Week 3-4)

**Goal:** Build user-facing components and integrate with backend

**Deliverables:**

#### 3.1 Core Components
- `components/UploadZone.tsx` — File drop zone, drag-drop, progress
- `components/ValidationProgress.tsx` — Step counter "Stap X van 5", progress bar
- `components/ColumnCard.tsx` — Column validation card (OK/warning/error states)
- `components/ErrorDetails.tsx` — Error drill-down with table of issues
- `components/CrossFieldCard.tsx` — Cross-field validation result cards
- `components/SchemaSelector.tsx` — Schema selection/creation workflow
- `components/CivicTip.tsx` — Contextual guidance component
- `pages/Part1.tsx` — Main orchestration page

#### 3.2 Component States
- **Upload Zone:** empty, processing, complete
- **Column Card:** OK (green), warning (amber), error (red), info (blue)
- **Progress:** real-time percentage, phase label, step counter
- **Error Details:** paginated table, downloadable CSV export
- **Civic Tip:** contextual appearance based on validation state

**Files to create:**
- All component files above
- `pages/Part1.tsx` — Main flow orchestration
- Styling: apply design tokens from `stad_valideren/DESIGN.md`

**Exit Criteria:**
- [ ] All components render and respond to props
- [ ] Upload triggers validation engine
- [ ] Results flow from backend → UI in real time
- [ ] Navigation between steps works
- [ ] Error details drillable with pagination
- [ ] Schema selection integrated

#### 3.3 Integration Points
- Upload endpoint (accepts file, returns validation token)
- Validation status endpoint (token → progress, partial results)
- Schema selection/creation endpoints
- Report download endpoint (validation token → JSON/CSV)

**Exit Criteria:**
- [ ] Upload ↔ backend connected
- [ ] Validation results stream to UI
- [ ] Schema tagging saves to registry
- [ ] Reports downloadable

---

### Phase 4: Design System & Styling (Week 4)

**Goal:** Apply design tokens and visual consistency

**Deliverables:**

#### 4.1 Design Token Integration
- Colors: primary (#00288e), secondary (#006c49), error (#ba1a1a), tertiary (#ffa929)
- Spacing & border radius: rounded-full for cards, rounded-xl for inner elements
- Typography: Inter font, never pure black (use on-surface #1a1b22)
- Shadows: ambient 24-48px blur, tinted with primary
- Glass header: rgba(251, 248, 255, 0.8) + backdrop blur

#### 4.2 Component Refinement
- Validation accent bar: 4px secondary-container left border
- Donut chart: SVG-based (no library)
- Status chips: KRITIEK (red), OK (green), WARNING (amber), ONBEKEND (blue)
- CTA buttons: gradient primary→primary-container with shadow

**Files to modify:**
- All component files: apply tokens
- `tailwind.config.js`: register design system tokens
- Global styles: set baseline colors and typography

**Exit Criteria:**
- [ ] All design tokens applied
- [ ] No line borders (use background color instead)
- [ ] Color contrast passes WCAG AA
- [ ] Components match visual design from prototypes
- [ ] Responsive layouts work (mobile, tablet, desktop)

---

### Phase 5: Documentation & Verification (Week 4-5)

**Goal:** Finalize documentation and verify implementation against success criteria

**Deliverables:**

#### 5.1 Documentation Updates
- [ ] `docs/PRODUCT_VISION.md` updated with Civic Curator, Part 1/2/3 flows
- [ ] `docs/design/INPUT_SCHEMA_REGISTRY.md` completed
- [ ] `docs/ui/UI_FLOW_ANALYSIS.md` updated with gap resolutions
- [ ] Architecture decision records (ADRs) for key technical choices
- [ ] Deployment guide for Part 1 MVP

#### 5.2 Testing & Verification
- [ ] All 48 validation functions unit tested
- [ ] Integration tests for full validation flow (upload → report)
- [ ] UI component tests (rendering, interaction)
- [ ] E2E test: full user journey (upload → validation → schema tagging)
- [ ] Performance: validation of large files (<10MB, <50k rows)

#### 5.3 Success Criteria Checklist
- [ ] User can upload CSV/Excel/JSON/XML file
- [ ] System validates file structure (Phases 1-2)
- [ ] System validates content and consistency (Phases 3-5)
- [ ] System detects statistical anomalies (Phases 6-7)
- [ ] Errors displayable with drill-down detail
- [ ] User can tag file with schema name
- [ ] System stores schema definition
- [ ] On re-upload with same schema: system detects structural changes
- [ ] Validation functions registered and discoverable
- [ ] Navigation shows "Stap X van 5" step counter
- [ ] UI styled with design system tokens
- [ ] Civic Tip appears contextually
- [ ] All gap decisions documented

---

## Part 1 Implementation Timeline

| Week | Phase | Deliverables | Status |
|------|-------|--------------|--------|
| 1 | Vision & Docs | PROJECT.md, REQUIREMENTS.md, DEMO_PLAN.md, PRODUCT_VISION.md | 📋 Planning |
| 2-3 | Backend | RuleRegistry, 48 validation functions, SchemaRegistry | 🔧 Building |
| 3-4 | UI Components | 8 components, integration, navigation | 🎨 Building |
| 4 | Design & Styling | Design tokens applied, WCAG compliance | 🎨 Building |
| 4-5 | Documentation & Tests | Final docs, all tests passing, verification | ✅ Verification |

---

## Part 2 (Transform & Trace) — Placeholder

**Status:** Design phase TBD

**Scope:** Data transformation, mapping to warehouse schema (fact/dimension tables), lineage tracking, Part 1 → Part 3 bridge

**Key Decision:** File correction happens in Part 2, NOT Part 1. Users fix offline and re-upload to maintain hash integrity.

---

## Part 3 (Talk to Your Data) — Placeholder

**Status:** Design phase TBD

**Scope:** AI-driven insights, anomaly reporting, natural language queries, integration with LLMs

**Note:** Receives quality_status from Part 1 for every data point, enabling confidence-scored recommendations

---

## Out of Scope (Part 1 MVP)

- ❌ External data integrations (BSN/gemeente lookups)
- ❌ File editing/correction (belongs in Part 2)
- ❌ User authentication/multi-tenancy
- ❌ Advanced ML anomaly detection (Phase 6/7 non-MVP checks)
- ❌ Part 2 or Part 3 features
- ❌ Domain-specific (municipal) logic — general-purpose only

---

## Risk & Mitigation

| Risk | Impact | Mitigation |
|------|--------|-----------|
| 48 checks are complex | Schedule slippage | Parallel development of validator functions; strong test coverage |
| LLM dependency (Phase 7) | Latency, cost | Async LLM calls; fallback to heuristic scoring if LLM unavailable |
| Schema registry complexity | Feature creep | Start with minimal: name, description, column list + types; defer version comparison to Phase 2 |
| UI responsiveness | UX quality | Test on real files >5MB, >10k rows; profile rendering performance |
| File format variety | Edge cases | Prioritize CSV/Excel first; add JSON/XML later if time permits |

---

## Success Metrics

- **Functional:** All 48 MVP checks implemented and passing tests
- **Quality:** ≥95% test coverage; <50ms validation response per check
- **UX:** Schema tagging workflow takes <2 minutes; error drilldown is intuitive
- **Architecture:** Validation functions are decoupled and discoverable via registry
- **Documentation:** All gap decisions documented; technical decisions justified in ADRs

---

## Next Steps

1. ✅ Review and approve this roadmap
2. ⏭️ **Phase 1 Execution:** Update PRODUCT_VISION.md, create INPUT_SCHEMA_REGISTRY.md design
3. ⏭️ **Phase 2 Execution:** Build RuleRegistry and validation engine functions
4. ⏭️ **Phase 3 Execution:** Build UI components and integrate with backend
5. ⏭️ **Phase 4 Execution:** Apply design tokens and finalize styling
6. ⏭️ **Phase 5 Execution:** Complete testing, documentation, and verification

---

**Living Document:** This roadmap evolves as the project progresses. Update as constraints or learnings emerge.
