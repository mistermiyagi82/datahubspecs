# DataPraat — Data Validation System

## What This Is

A general-purpose data validation system that validates CSV, Excel, JSON, and XML uploads against 48 structured validation checks across 7 phases (file integrity, structure, statistics, content, consistency, anomaly detection, AI analysis). Users upload files, receive detailed validation reports, fix issues offline, and re-upload—maintaining data integrity and file hash trust throughout.

## Core Value

**Guarantee data integrity before any downstream processing** — every analysis or transformation depends on validated, trustworthy source data.

## Requirements

### Validated

(None yet — shipping Part 1 MVP will validate our approach)

### Active

- Implement Part 1 (Validate & Understand) with 48 MVP validation checks
- Validate files without in-place editing (users fix offline, re-upload)
- Generate structured validation reports with findings per phase
- Support CSV, Excel, JSON, XML, and fixed-width formats
- Enable schema tagging and upload history tracking for recurring datasets

### Out of Scope

- **File editing/correction in-place** — breaks data integrity and hash trust; users fix offline
- **Part 2 (Transform & Trace)** — design TBD, not in current scope
- **Part 3 (Talk to Your Data / AI analysis)** — out of scope for MVP
- **User authentication/multi-tenancy** — assumes single-user or pre-authenticated context
- **Advanced ML anomaly detection** — Phase 6/7 checks deferred to later phases

## Context

### Architecture

- **Part 1 (MVP):** 48 validation checks across 7 phases (VALIDATION_FRAMEWORK_COMPLETE_EN.md)
  - Phases 1-2: Hard gates (file accessible, structure valid) → PASSED/FAILED
  - Phases 3-7: Content & consistency checks → errors/warnings/info findings
- **Part 2 (TBD):** Data transformation/warehouse integration (placeholder)
- **Part 3 (TBD):** AI-driven insights and anomaly reporting (placeholder, out of scope)

### Validation Framework

48 total checks implemented as Part 1 MVP:
- **Phase 1 (File Check):** 10 checks — file exists, format, encoding, delimiters, integrity
- **Phase 2 (Structure Recognition):** 13 checks — headers, column consistency, dimensions, sheets, merged cells, formulas, manual editing signals
- **Phase 3 (Descriptive Statistics):** 7 checks — fill rate, type detection, uniqueness, value frequency, numeric/date/text stats
- **Phase 4 (Content Validation):** 12 MVP checks — required fields, type validation, dates, numbers, duplicates, placeholders, whitespace
- **Phase 5 (Consistency Checks):** 2 MVP checks — date ordering, amounts add up (13 deferred)
- **Phase 6 (Statistical Analysis):** 2 MVP checks — outlier detection, homogeneity detection (4 deferred)
- **Phase 7 (Intelligent Analysis):** 2 MVP checks — semantic column interpretation, quality score (4 deferred)

### Design Direction

- **Architecture leads.** UI components inspired by prototypes but built to serve validation engine
- **Product vision is leading.** Design system (stad_valideren) provides tokens, not authority
- **No external integrations.** All validation is internal to the file
- **Function/rule registry.** Validation functions self-register with human-readable identifiers
- **Input Schema Registry.** Manual tagging of recurring datasets for trend tracking across uploads

### Prior Work

- VALIDATION_FRAMEWORK_COMPLETE_EN.md — complete framework with all 76 checks
- DEMO_PLAN.md — implementation roadmap for Part 1 MVP
- UI prototypes in docs/ui/Example code/ — design reference (not authoritative)
- Design system tokens in docs/ui/Example code/stad_valideren/DESIGN.md — styling reference

## Constraints

- **Data Integrity:** No in-place file editing. Users receive report, fix offline, re-upload. Maintains file hash trust.
- **MVP Scope:** 48 checks from validation framework only. Phases 1-7 MVP variants, defer non-MVP checks to later phases.
- **Format Support:** CSV, Excel, JSON, XML, fixed-width (required). JSONL, YAML (nice-to-have).
- **No External Data:** All validation is internal. No external lookups, API integrations, or reference data sources.
- **UI/Architecture:** UI must support validation engine, not the reverse. Design system is styling guidance.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| No in-place file editing | Maintains data integrity and file hash trust; users fix offline | ✓ Clarified file correction workflow |
| 48 MVP checks from framework | Comprehensive validation without deferring architecture; phases 1-7 MVP variants prioritized | ✓ Clear scope for Part 1 |
| Self-registering rule functions | Decoupled rule discovery; functions register on init with human-readable ID | ✓ Scalable rule system |
| Manual schema tagging | Users tag datasets after upload; enables trend tracking and change detection | ✓ Recurring dataset support |
| General-purpose (not municipal) | Framework applies to any CSV/data format; no domain-specific constraints | ✓ Broader applicability |
| Parts 2 & 3 as placeholders | Part 1 alone is shippable MVP; Parts 2 & 3 architecture TBD | — Pending (roadmap phase gates) |

---

**Last updated:** 2026-04-13 after initial project discovery
