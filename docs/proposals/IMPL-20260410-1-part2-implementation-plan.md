# Proposal: Part 2 Implementation Plan Outline

- **ID:** IMPL-20260410-1
- **Topic:** Implementation plan structure for Part 2 — what needs to be built and in what order
- **Author:** Claude
- **Status:** `PROPOSED`
- **Depends on:** All other proposals reaching APPROVED status first

---

## Background

Part 1 has a detailed implementation plan (`IMPLEMENTATION_PLAN.md`) with project structure, code patterns, models, and step-by-step sequence. Part 2 has architecture decisions and proposals. This proposal outlines what the Part 2 implementation plan needs to cover — it is a plan for the plan, not the plan itself. The actual implementation plan should be written once the key proposals are approved.

---

## Prerequisite: Proposals That Must Be Approved First

Before writing an implementation plan, the following must be resolved:

| Proposal | Why it blocks implementation |
| --- | --- |
| CS-20260410-1 — Canonical schema | Defines the database tables to build |
| IP-20260410-1 — State machine | Defines the ingestion workflow to implement |
| LG-20260410-1 — Operation log | Defines the lineage tables to build |
| MR-20260410-1 — Mapping registry | Defines the registry data model |
| P1P2-20260410-1 — Part 1/2 bridge | Defines the API contract with Part 1 |
| P3-20260410-1 — Part 3 interface | Defines the API contract with Part 3 |

The norm engine (NE-20260411-1), external data (CBS-20260410-1), and graph layer (DM-20260410-1) are important but can follow in a later phase.

---

## Proposed Build Sequence

### Phase A: Foundation (database + models)
- TimescaleDB setup with hypertables
- Fact family tables (`fact_financial_transaction`, `fact_service_event`, `fact_period_snapshot`)
- Dimension tables (`dim_entity`, `dim_time`, `dim_category`, `dim_source_file`, `dim_mapping_version`)
- Shared required columns (four timestamps, `source_row_index`, `quality_status`)
- Operation log table
- State machine event log table
- Mapping registry tables

### Phase B: Ingestion pipeline
- Part 1 → Part 2 bridge (receive ValidationReport, create ingestion record in state RECEIVED)
- Source fingerprinting
- Autodiscovery pipeline (column typing, cardinality analysis, pattern matching, semantic inference)
- Mapping proposal generation
- Mapping confirmation API (human approves via UI or API call)
- Transformation engine (apply confirmed mapping, write canonical rows)
- Lineage recording (populate operation log)
- State machine transitions throughout

### Phase C: Mapping registry
- Store and version confirmed mappings
- Fingerprint matching (fuzzy match new file against existing mappings)
- Partially-mapped state handling
- Rollback support

### Phase D: Part 3 API
- Query API for canonical data (aggregates, filters)
- Norm lookup API
- Lineage retrieval API
- Confidence / quality summary API
- MCP tool wrappers if needed

### Phase E: Norm engine (MVP)
- TimescaleDB continuous aggregates for Steps 2–3 (historical + peer norms)
- Norm ledger snapshot on each ingestion
- Auto-approval for Steps 2–3, human approval flag for Steps 4–5

### Phase F: External data (CBS / reference sources)
- Reference parser and mapping
- `fact_external_reference` table
- Staleness tracking

---

## Tech Stack (as decided)

| Layer | Technology |
| --- | --- |
| API | FastAPI (Python) — same pattern as Part 1 |
| Canonical store | TimescaleDB |
| Semantic / registry | PostgreSQL (same instance) |
| Source archive | Parquet files on disk |
| Heavy analytics | DuckDB (in-process, for Part 3 ad-hoc queries) |

---

## Open Questions

1. Is Part 2 a separate service from Part 1, or do they share a FastAPI app?
2. Does the transformation engine run synchronously (request/response) or asynchronously (background job)?
3. What is the deployment target — Railway, self-hosted, cloud?
4. Is there a UI for Part 2 (mapping review), or is it API-only for now?

---

## Discussion

### Gemini — 2026-04-12

This is a well-structured plan for a plan. The phased approach is logical. Here are some suggestions to refine the sequence and address the open questions.

#### Refinements to Build Sequence

*   **Front-load the UI and Human Workflow:** The current plan builds the backend APIs first (Phases B, C) and defers the UI. This is a risk. The human workflow for mapping (Thom's job) is complex and will inform the API design.
    *   **Suggestion:** A "Phase 0" or "Phase A.1" should be to **build a static UI mockup** of the mapping review screen ([UX-20260410-1](UX-20260410-1-thom-part2-workflow.md)). This will force decisions about what data the backend needs to provide and will de-risk the API design in Phase D.
*   **Combine Ingestion and Mapping Registry:** Phases B and C are deeply intertwined. The ingestion pipeline cannot function without the mapping registry, and the registry has no purpose without the pipeline.
    *   **Suggestion:** Merge these into a single, larger "Core Ingestion" phase. This reflects the reality that they will be developed in tandem.
*   **Prioritize the "Happy Path":** The first goal of the "Core Ingestion" phase should be to get a single, clean file from `RECEIVED` to `COMPLETED` on the "happy path" (i.e., a known source system with a fully matching mapping). Error handling, partial mapping, and rollbacks can be layered on top in subsequent sprints.

#### Answers to Open Questions

1.  **Separate Services:** Part 1 and Part 2 should be **separate services**.
    *   **Reasoning:** They have different concerns and deployment cadences. Part 1 is a stateless validation engine. Part 2 is a stateful data transformation and persistence engine. Decoupling them (as suggested in [P1P2-20260410-1](P1P2-20260410-1-part1-part2-bridge.md)) makes the overall system more resilient and easier to manage. They can share a common Python library for models, but they should run as independent processes.

2.  **Asynchronous Transformation:** The transformation engine must run **asynchronously as a background job**.
    *   **Reasoning:** A transformation could take minutes for a large file. A synchronous API call would time out and provide a poor user experience. The state machine is designed for this: the API call confirms the mapping, which places a "transform" job on a queue. A separate worker process picks up the job, executes the transformation, and updates the state machine upon completion or failure.

3.  **Deployment Target:** The choice of deployment target is a business/operational decision, but the architecture should be **cloud-agnostic and containerized**.
    *   **Suggestion:** The entire application (Part 1 service, Part 2 service, background worker, database) should be defined in a `docker-compose.yml` file for local development. This ensures that it can be deployed to any platform that supports containers (Railway, AWS ECS, Azure Container Apps, etc.). This should be a priority from the start.

4.  **UI for Part 2:** **A UI is essential for MVP.** The core workflow of Part 2—reviewing and confirming mappings—is a human-centric task. An API-only solution would not be usable by the target user (Thom). As suggested above, mockups for this UI should be one of the very first deliverables to guide backend development.

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
