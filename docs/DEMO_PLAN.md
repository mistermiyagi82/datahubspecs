# DataPraat Part 1 Demo Implementation Plan

## Overview

This document captures all gap decisions from the UI Flow Analysis and describes how to build a working demo of Part 1 (Validate & Understand) based on the architecture documents.

---

## Gap Decisions Reference

### Gap 1: Navigation ✅ IMPLEMENT
**Decision:** Always show `Stap X van 5` (canonical 5-step wizard)
- Build the step counter with hardcoded total of 5
- Steps 1-3 are in scope for demo: Bestandscontrole → Veldcontrole → Kruiscontrole
- Steps 4-5 (AI-Audit, Rapport) are placeholders for later phases

### Gap 2: Design Direction ✅ IMPLEMENT
**Decision:** Product vision is leading. Design system is supporting.
- Document "Civic Curator" persona in PRODUCT_VISION.md
- Document "Civic Tip" component in PRODUCT_VISION.md
- Design system (`stad_valideren/DESIGN.md`) provides styling tokens—not authoritative on product decisions

### Gap 3: Input Schema Registry ✅ IMPLEMENT
**Decision:** Manual schema tagging for recurring uploads
- User uploads file → Part 1 validates → User manually tags with schema name
- System stores: schema name, description, columns/types, upload history
- On next upload with same tag: system compares structure, flags changes
- Enables trend analysis across multiple uploads of the same dataset type

### Gap 4: Bestand Corrigeren Button ❌ DO NOT IMPLEMENT
**Decision:** Remove from Part 1 entirely (documented but not in scope for demo)
- Part 1 stays read-only and diagnostic
- File correction belongs in Part 2 (Transform & Trace)

### Gap 5: External Lookups ❌ DO NOT IMPLEMENT
**Decision:** NO external BSN/gemeente lookups (documented but not in scope)
- "Client matching" rule is removed from Kruiscontrole
- All validation stays internal and self-contained

### Gap 6: UI-from-Architecture ✅ IMPLEMENT
**Decision:** Architecture leads. Build UI from architecture (not reverse).
- UI prototypes inspire component design (upload zone, cards, CTAs, error details)
- Architecture and vision define sequencing and flow
- Design system is styling reference only

### Gap 7: Function/Rule Registry ✅ IMPLEMENT
**Decision:** Build a service discovery registry for validation functions
- Each validation function self-registers with human-readable identifier
- Registry is source of truth for available validations
- Enables decoupled rule discovery and invocation

---

## Demo Scope: Part 1 MVP

The demo implements a working Part 1 (Validate & Understand) with the following:

### What's Included ✅
- File upload interface (Stap 1: Bestandscontrole)
- File structure validation (encoding, delimiters, column consistency)
- Column validation interface (Stap 2: Veldcontrole)
- Column-level checks (type, required fields, format)
- Cross-field validation interface (Stap 3: Kruiscontrole)
- Domain-specific cross-field rules
- Error drill-down (Foutdetails)
- Schema tagging workflow
- Schema version tracking and comparison
- Function/Rule registry
- Navigation with "Stap X van 5"
- Civic Tip contextual guidance
- Civic Curator design direction in vision

### What's Out of Scope ❌
- Part 2 (Transform & Trace) integration
- Part 3 (AI layer) integration
- File correction/editing features
- External data integrations (gemeente lookups, BSN validation)
- Steps 4 & 5 (AI-Audit, Rapport) screens

---

## Implementation Architecture

### Phase 1: Vision & Design Documentation
1. **Update PRODUCT_VISION.md**
   - Define "Civic Curator" persona
   - Define "Civic Tip" component and when it appears
   - Document Part 1 as read-only validation layer
   - Clarify Part 1 vs Part 2 boundaries

2. **Create INPUT_SCHEMA_REGISTRY.md**
   - Schema tagging workflow
   - Version tracking model
   - Upload history structure
   - Schema comparison logic

### Phase 2: Core Backend Services

3. **Build Function/Rule Registry Service**
   ```
   - RuleRegistry interface/class
   - Rule self-registration on init
   - Rule discovery by name/identifier
   - Rule invocation with parameters
   - Results tagged with quality_status
   ```

4. **Implement Part 1 Validation Engine**
   ```
   Phase 1: File Structure (Bestandscontrole)
   - File access and parsing
   - Character encoding detection
   - Delimiter detection (,;tab)
   - Column count consistency
   - Column header validation (unique, non-empty)
   - File size validation
   
   Phase 2: Column Validation (Veldcontrole)
   - Schema/format detection from column names
   - Per-column type checking (int, float, date, text)
   - Required field validation
   - Format validation (date patterns, number precision)
   - Fill rate analysis
   - Sample error collection
   
   Phase 3: Cross-Field Validation (Kruiscontrole)
   - Date range consistency (start <= end)
   - Budget/amount limits
   - Value uniqueness
   - Domain-specific business rules
   - Duplicate detection
   ```
   
   All functions register with RuleRegistry

5. **Implement Input Schema Registry Backend**
   ```
   - Schema CRUD operations
   - Schema version storage
   - Column structure tracking
   - Upload history logging
   - Schema comparison (detect additions/removals)
   - Change notification logic
   ```

### Phase 3: UI Components & Integration

6. **Build Part 1 UI Components** (inspired by prototypes, aligned with architecture)
   ```
   Upload Zone (Stap 1):
   - File drop zone with drag/drop
   - Upload progress indicator
   - File metadata display
   
   Validation Progress:
   - Real-time step counter "Stap X van 5"
   - Phase label ("Structureel", "Inhoudsvalidatie", etc.)
   - Progress percentage
   
   Column Validation Cards (Stap 2):
   - OK state: green accent, 100% fill bar
   - Warning state: amber icon, fill rate bar, count message
   - Error state: red border, sample values, "Show all N rows"
   - Info state: info icon, italic note
   
   Error Details (Foutdetails):
   - Column name heading
   - Error badge ("N rows with errors")
   - Rule description card
   - Rule ID/identifier
   - Sample error table (row index, value, explanation)
   - "View all N rows" paginated link
   - "Download error report (CSV)" button
   
   Cross-Field Validation (Stap 3):
   - Rule cards with status chips (KRITIEK, OK, ONBEKEND, MOGELIJK DUBBEL)
   - Example data row for failed rules
   - Summary card: total checked, critical errors, warnings, passing rows
   
   Navigation:
   - Step progress display
   - CTA buttons (Doorgaan naar [next step])
   
   Schema Workflow:
   - Schema selector (existing or new)
   - Schema creation modal
   - Change approval dialog (on structural differences)
   
   Civic Tip:
   - Contextual guidance card
   - Appears based on validation state/rules
   ```

7. **Connect UI to Backend**
   ```
   - Upload triggers validation engine
   - Rules invoked via registry
   - Results flow to UI
   - Schema tagging saves to registry backend
   - Schema comparison on re-upload
   ```

### Phase 4: Design System Integration

8. **Apply Design Tokens** (from stad_valideren/DESIGN.md)
   ```
   Colors:
   - primary: #00288e
   - secondary (OK): #006c49
   - error: #ba1a1a
   - tertiary (warning): #ffa929
   
   Spacing & Shapes:
   - rounded-full for upload zone, cards
   - rounded-xl for inner interactive elements
   - Validation accent bar: 4px secondary-container left border
   
   Typography & Shadows:
   - Glass header: rgba(251, 248, 255, 0.8) + backdrop blur
   - Ambient shadows: 24-48px blur, tinted with primary
   - Text never pure black: use on-surface (#1a1b22)
   ```

### Phase 5: Documentation & Cleanup

9. **Update UI_FLOW_ANALYSIS.md**
   - Mark all gaps as resolved
   - Document what's implemented vs deferred

---

## Data Flow

```
User uploads CSV
    ↓
File validation (Bestandscontrole)
  → RuleRegistry invokes file structure rules
  → Results: encoding, delimiter, columns, headers
    ↓
Column validation (Veldcontrole)
  → Schema auto-detected from column names
  → RuleRegistry invokes column rules
  → Results: type errors, missing values, format issues
    ↓
Cross-field validation (Kruiscontrole)
  → RuleRegistry invokes domain-specific rules
  → Results: date consistency, business logic, duplicates
    ↓
All results tagged with quality_status
    ↓
User reviews results
    ↓
User tags file with schema name
    ↓
Schema Registry stores:
  - Schema name & description
  - Column structure (types, required flags)
  - Upload history entry
    ↓
Next upload with same schema:
  - Schema comparison detects changes
  - User approves or rejects schema migration
```

---

## Key Design Decisions

1. **Architecture Leads**: UI components are built to serve the architecture (Parts 1, 2, 3), not the other way around.

2. **Design System is Supporting**: Color tokens, spacing, shadows from `stad_valideren/DESIGN.md` are applied to components, but design system doesn't dictate product decisions.

3. **Read-Only First**: Part 1 is purely diagnostic and read-only. No file editing in Part 1.

4. **Self-Registering Rules**: Validation functions auto-register with RuleRegistry on initialization. No pre-registered rule catalogue.

5. **Manual Schema Tagging**: Users manually select/create schema names. System learns from uploads.

6. **Internal Consistency Only**: All validation is internal to the uploaded file. No external lookups.

7. **Quality Status on Everything**: Every validation result carries quality/confidence metadata for downstream use in Part 3.

---

## Success Criteria

When the demo is complete:

1. ✅ User can upload a CSV file
2. ✅ System validates file structure (encoding, delimiters, columns)
3. ✅ System validates individual columns (types, required, format)
4. ✅ System validates cross-field consistency (date ranges, business rules)
5. ✅ Errors are displayable with drill-down detail view
6. ✅ User can tag file with schema name
7. ✅ System stores schema definition and upload history
8. ✅ On next upload with same schema: system detects structural changes
9. ✅ Validation functions are registered and discoverable via RuleRegistry
10. ✅ Navigation shows "Stap X van 5" canonical step counter
11. ✅ UI components are styled with Civic Curator direction and design system tokens
12. ✅ Civic Tip component appears contextually
13. ✅ All gap decisions are documented in code/docs

---

## Files to Create/Modify

**Documentation:**
- `docs/PRODUCT_VISION.md` — Add Civic Curator, Civic Tip, Part 1/2/3 architecture
- `docs/design/INPUT_SCHEMA_REGISTRY.md` — Create schema registry design
- `docs/ui/UI_FLOW_ANALYSIS.md` — Update with gap resolutions

**Backend Code:**
- `services/RuleRegistry.ts` — Rule self-registration and discovery
- `services/ValidationEngine.ts` — Orchestrate all validation phases
- `services/SchemaRegistry.ts` — Schema storage, versioning, comparison
- `validators/*` — Individual validation functions (each self-registers)

**Frontend Code:**
- `components/UploadZone.tsx` — File drop zone
- `components/ValidationProgress.tsx` — Step counter and progress
- `components/ColumnCard.tsx` — Column validation card variants
- `components/ErrorDetails.tsx` — Error drill-down view
- `components/CrossFieldCard.tsx` — Cross-field validation results
- `components/SchemaSelector.tsx` — Schema selection/creation workflow
- `components/CivicTip.tsx` — Contextual guidance component
- `pages/Part1.tsx` — Main orchestration page

---

## Next Steps for GSD

1. Review this document and approve approach
2. Create GSD phases based on the 5 phases above
3. Execute Phase 1 (Vision & Design Documentation)
4. Execute Phase 2 (Core Backend Services)
5. Execute Phase 3 (UI Components & Integration)
6. Execute Phase 4 (Design System Integration)
7. Execute Phase 5 (Documentation & Cleanup)
8. Verify against success criteria

All decisions are documented. Ready for GSD execution.
