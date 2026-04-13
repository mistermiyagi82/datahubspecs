# DataPraat — UI Flow Analysis

> This document captures the analysis of the UI screenshots and HTML prototype screens in `docs/ui/` and maps them to the product vision and validation framework. It serves as context for GSD-driven implementation planning.
>
> The HTML prototypes in `docs/ui/Example code/` are **guidance only, not end product**. They demonstrate intended layout, interaction states, design token values, and component hierarchy. Use them as a design reference when planning phases — do not copy the HTML directly.

---

## 1. Overview

All five UI screenshots and all ten HTML prototype screens represent **Part 1 — Validate & Understand** of the DataPraat product vision. No Part 2 (Transform & Trace) or Part 3 (Talk to Your Data) UI is shown.

The flow is a **5-step linear wizard** that takes a user from raw file upload to a validated, cross-checked dataset ready for AI audit:

```
Stap 1: Bestandscontrole   → Can we open and parse this file?
Stap 2: Veldcontrole        → Are the column values valid against the schema?
Stap 3: Kruiscontrole       → Do values cross-validate against domain rules?
Stap 4: AI-Audit            → (Not yet designed) Phase 6+7 anomaly detection
Stap 5: Rapport             → (Not yet designed) Final validation report
```

This maps directly to the product vision description:
> *"Parses it → Profiles it → Validates it → Flags anomalies"*

And to the validation framework phases:
- Steps 1–2 → Framework Phase 1+2 (hard gates: GESLAAGD or GEFAALD)
- Step 2 → Framework Phase 3+4 (profiling + content validation)
- Step 3 → Framework Phase 5 (consistency checks)
- Step 4 → Framework Phase 6+7 (statistical + AI/LLM analysis)

---

## 2. Screen Inventory

### HTML Prototype Files

| Directory | Step | State | Nav label |
|---|---|---|---|
| `data_validation_flow/` | 1 | Empty (no file) | Stap 1 van 5: Bestandscontrole |
| `stap_1_upload_leeg_1/` | 1 | Empty (no file) | Stap 1 van 5: Bestandscontrole |
| `stap_1_upload_leeg_2/` | 1 | Empty (no file) | Stap 1 van 5: Bestandscontrole |
| `stap_1_upload_actief/` | 1 | Processing (checks running) | Stap 01 + "Stap 1 van 3" footer |
| `stap_1_upload_foutmelding_1/` | 1 | Error (check failed) | same as actief |
| `stap_1_upload_foutmelding_2/` | 1 | Error (check failed) | same as actief |
| `stap_2_veldcontrole/` | 2 | Column validation | Stap 2 van 5: Veldcontrole |
| `stap_2_foutdetails_veldcontrole/` | — | Error drill-down | Validatie › Foutdetails |
| `stap_3_kruiscontrole/` | 3 | Cross-field rules | Stap 3 van 5: Kruiscontrole |
| `stad_valideren/DESIGN.md` | — | Design system doc | — |

### Screenshots to Vision Mapping

| Screenshot | Step label | Screen | Framework phases | Vision section |
|---|---|---|---|---|
| Screenshot 1 | Stap 1 van 5 | Bestandscontrole (leeg) | Phase 1+2 | Part 1: "Parses it" |
| Screenshot 2 | Stap 01 | Bestand uploaden (actief) | Phase 1+2 | Part 1: "Parses it" |
| Screenshot 3 | Stap 2 van 5 | Veldcontrole | Phase 3+4 | Part 1: "Validates it" |
| Screenshot 4 | — | Foutdetails: kosten_totaal | Phase 4 | Part 1: Key Principle 4 ("Provide proof") |
| Screenshot 5 | Stap 3 van 5 | Kruis-veld Validatie | Phase 5 | Part 1: "Flags anomalies" / Validation ladder Step 2–4 |

---

## 3. Element-to-Check Mapping

### Step 1 — Bestandscontrole

The right-hand panel shows a structural checklist. Each item maps to a specific framework check:

| UI label | Framework check ID | Description |
|---|---|---|
| Bestand openen | 1.1 | File exists and is accessible |
| Tekencodering | 1.4 | Encoding detection (UTF-8, Latin-1) |
| Scheidingsteken | 1.5 | Delimiter detection (`,` `;` tab) |
| Kolomaantal | 2.2 / 2.4 | Consistent column count per row + total dimensions |
| Kopregel | 2.1 | Column titles valid, non-empty, unique |
| Bestandsgrootte | 1.7 | File size within bounds |

**UI states for each check item:**
- `pending` — grey circle with pending icon (no file uploaded yet)
- `processing` — animated spinner (check running)
- `passed` — green `secondary-container` circle with checkmark + "Geslaagd"
- `failed` — red `error-container` circle with × + "Fout" + inline error message below

**The foutmelding screens show a specific failure:** "Kopregel aanwezig" fails with message: *"Er zijn dubbele kolomnamen gevonden (ID, ID). Pas de kopregel aan en upload opnieuw."* — maps to framework check 2.1.

**Side panel elements:**
- **Audit Voortgang** (dark blue card): real-time percentage + phase label ("Structureel"). Not currently described in vision or framework — new UX concept.
- **Metadata Insights**: auto-detected period ("Kwartaal 4, 2024") and data type ("Jeugdzorg Declaraties"). Implies metadata extraction happens at upload time.
- **Civic Tip**: contextual guidance card (e.g., "Zorg ervoor dat de kopregels exact overeenkomen met het vastgestelde JSON-schema"). The "Civic Curator" persona is defined in the design system.

### Step 2 — Veldcontrole

**Schema selector:** Auto-detects schema from column names — shown as "Jeugdzorg productieoverzicht (P×Q)". This requires a **schema registry** (see Gap #3 below). The schema determines which columns are required, their types, and which validation rules apply.

**Column card variants:**

| Variant | Trigger | Visual |
|---|---|---|
| OK | Column passes all checks | Green left accent bar, 100% fill bar |
| Warning | Non-blocking issue (e.g., 2% empty) | Amber warning icon, fill rate bar, empty-count message |
| Error (expanded) | Blocking issue found | Red border + background, sample error values, "Toon alle N rijen" |
| Info | Non-validation note | Info icon, italic note (e.g., "Voorloopnullen mogelijk verwijderd") |

**Column cards map to:** Framework Phase 4 (Inhoudsvalidatie) per column, with type and required status from the detected schema.

**Summary footer (sticky bottom):** Shows count of OK / warnings / fout as coloured dots + mini SVG donut chart. Two CTAs: "Doorgaan naar kruiscontrole" (primary, always visible even with errors) + "Bestand corrigeren en opnieuw uploaden" (secondary).

Note on footer text: *"Waarschuwingen blokkeren niet, fouten worden gemarkeerd in elk AI-antwoord."* — confirms that field errors don't hard-block progression, they carry forward as quality flags into Part 3.

### Foutdetails (drill-down)

Reached by clicking an error column card in Step 2.

| UI element | Content | Maps to |
|---|---|---|
| H1 | Column name (e.g., "kosten_totaal") | Column identifier |
| Error badge | "12 rijen met fouten" | Error row count from Phase 4 |
| Beschrijving card | Human-readable rule explanation | Check description |
| Validatieregel card | "Minimale Waarde: 0.00" + Rule ID (VAL-FIN-NEG-042) | Structured rule registry entry |
| Afwijkingen table | Row index + failing value + explanation | Phase 4 per-row findings |
| "Bekijk alle 12 rijen" | Paginated view | Full error list |
| "Download foutenrapport (.csv)" | Export | Backend export endpoint |
| "Bestand corrigeren" | Action | See Gap #4 below |

### Step 3 — Kruiscontrole

Five domain-specific cross-field rules, all specific to Jeugdzorg (youth care) data. These are only active because the schema was auto-detected as "Jeugdzorg productieoverzicht (P×Q)" in Step 2.

| Rule | Status shown | Framework mapping | Description |
|---|---|---|---|
| Chronologie data | KRITIEK (124 rijen) | Phase 5: date-range consistency | Einddatum must be ≥ Startdatum |
| Budget uitputting | OK (0 rijen) | Phase 5: domain business rule | Cost within product maximum |
| Client matching | ONBEKEND (2 rijen) | Phase 4/5: referential integrity | BSN known in gemeente registry |
| Leeftijdscheck | OK (0 rijen) | Phase 5: domain rule | Age matches product code eligibility |
| Dubbele declaraties | MOGELIJK DUBBEL (15 rijen) | Phase 5: duplicate detection | No overlapping care periods per client |

**Status chip variants:** KRITIEK (red/error) / OK (green/secondary) / ONBEKEND (amber/tertiary) / MOGELIJK DUBBEL (amber/tertiary)

**Expanded row (Chronologie data):** Shows a monospace example data row: `Client: 8829 · Start: 2024-10-01 → Eind: 2024-09-15`

**Summary card (right panel):** Totals — Totaal gecontroleerd / Kritieke fouten / Waarschuwingen / Correcte rijen. CTA: "Doorgaan naar AI-Audit" (bridges to Phase 6+7 / Part 3 entry).

---

## 4. Design System Reference

The design system is fully documented in `docs/ui/Example code/stad_valideren/DESIGN.md`. Key concepts for implementation:

### Identity: "The Civic Curator"
The design persona. Treats data validation as a high-end auditing experience — "Editorial Authority" for the Dutch municipal context. Not yet referenced in `PRODUCT_VISION.md`.

### Color Tokens (Tailwind)

```js
// Surface hierarchy (light to elevated)
"surface": "#fbf8ff",              // canvas
"surface-container-low": "#f4f2fc", // large layout blocks
"surface-container": "#eeedf7",
"surface-container-high": "#e8e7f1",
"surface-container-highest": "#e3e1eb",
"surface-container-lowest": "#ffffff", // high-priority cards / input areas

// Brand
"primary": "#00288e",
"primary-container": "#1e40af",
"on-primary": "#ffffff",

// Success / validated
"secondary": "#006c49",
"secondary-container": "#6cf8bb",
"secondary-fixed": "#6ffbbe",

// Warning / attention
"on-tertiary-container": "#ffa929",
"tertiary-fixed": "#ffddb8",
"on-tertiary-fixed-variant": "#653e00",

// Error
"error": "#ba1a1a",
"error-container": "#ffdad6",
"on-error-container": "#93000a",

// Text
"on-surface": "#1a1b22",          // never pure black
"on-surface-variant": "#444653",
"outline": "#757684",
"outline-variant": "#c4c5d5",
```

### Border Radius Scale
```js
DEFAULT: "0.125rem",   // almost none
lg: "0.25rem",
xl: "0.5rem",
full: "0.75rem",       // pill/capsule — used for upload zone, progress card, metadata card
```

### Key Design Rules

**No-Line Rule:** Prohibited from using 1px solid borders to section off content. Use background color shifts instead. If WCAG forces it: `outline-variant` at max 15% opacity.

**Glass Header:** `background: rgba(251, 248, 255, 0.8); backdrop-filter: blur(12px)`

**Gradient CTAs:** `bg-gradient-to-br from-primary to-primary-container` with `shadow-lg shadow-primary/20`

**Ambient Shadows (floating elements only):** 24–48px blur, 4–6% opacity, tinted with primary. No pure black.

**Validation accent bar:** 4px wide `secondary-container` left border on validated list items (not a heavy green background).

**`rounded-full` as section shape:** Upload zone, Audit Voortgang card, Metadata card use `rounded-full`. Inner interactive cards use `rounded-xl`.

**Donut chart:** Pure SVG — two `<circle>` elements with `stroke-dasharray`. No chart library needed.

---

## 5. Identified Gaps

These gaps were identified during analysis. All remain unresolved and should be addressed during GSD planning or design before those phases are built.

| # | Gap | Location | Impact |
|---|---|---|---|
| 1 | **Nav inconsistency** — "Stap 1 van 5" (leeg screens) vs "Stap 1 van 3" (actief/foutmelding screens). Two design iterations in the prototypes. Canonical is **5-step**. | Upload screens | Must resolve before building nav component |
| 2 | **"Civic Curator" / "Civic Tip"** — Design persona and contextual tip component not defined in `PRODUCT_VISION.md`. What triggers a tip? Is the content static or dynamic? | All screens | Content strategy needed |
| 3 | **Schema auto-detection** — Step 2 shows schema auto-detected as "Jeugdzorg productieoverzicht (P×Q)" from column names. This requires a schema registry (see `docs/proposals/CS-20260410-1-canonical-schema.md`). Not yet in vision. | Step 2 | Architecture decision needed |
| 4 | **"Bestand corrigeren" button** — Present on both the Veldcontrole summary footer and the Foutdetails page. Part 1 is explicitly read-only (Key Principle 6: "Read-only first, edit later"). This button should route to Part 2, not modify the file in place. | Foutdetails, Stap 2 footer | Part 1/2 boundary must be clarified |
| 5 | **BSN / gemeente lookup** — "Client matching: BSN bekend bij gemeente" implies a live external lookup against a gemeente registry. This is not described in the validation framework (Phase 4/5 only describe internal consistency). | Step 3 | External data integration decision needed |
| 6 | **AI-Audit skips Part 2** — The "Doorgaan naar AI-Audit" CTA at the end of Step 3 goes directly from Part 1 to Part 3 (AI layer). The product vision states Part 2 (Transform & Trace) must happen between them. Is this a shortcut for a specific workflow, or a design error? | Step 3 CTA | Must resolve Part 1→2→3 flow |
| 7 | **Structured Rule IDs** — Rule IDs like `VAL-FIN-NEG-042` appear in the Foutdetails screen. This implies a formal rule registry with versioned identifiers. Not described in vision or framework. | Foutdetails | Rule registry architecture needed |

---

## 6. What the Example Code Demonstrates

The 10 HTML files in `docs/ui/Example code/` are static prototypes built with Tailwind CSS + Google Material Symbols + Inter font. They show:

- **Layout patterns**: 12-column asymmetric grid (desktop), single-column with sticky bottom actions (mobile)
- **Interaction states**: all states of each component (pending, processing, passed, failed, warning, error expanded)
- **Animation**: CSS `spin` keyframe for the processing spinner (`animate-spin-slow`)
- **Exact token values**: the Tailwind config is embedded in every file — this is the authoritative source for all color/radius/font tokens
- **Responsive breakpoints**: some screens are desktop-first (`max-w-6xl`, `lg:grid-cols-12`), others are mobile-first (`max-w-md`, single column with sticky footer)

Use these as a precise reference for visual design when building components. The underlying Next.js component architecture, state management, API integration, and routing should be designed independently.
