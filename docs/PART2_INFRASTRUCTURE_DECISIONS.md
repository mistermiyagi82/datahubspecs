# Part 2 — Infrastructure & Architecture Decisions

> Captured from design conversation, 2026-04-10.
> This document reflects the final architectural decisions, superseding earlier proposals. It covers the canonical data model, lineage strategy, time-series approach, and tech stack for the Transform & Trace layer.

---

## 1. Canonical Data Model: Dimensional (Facts + Dimensions)

**Decision:** All source data is transformed into a dimensional model — fact tables (what happened: amounts, counts, durations) and dimension tables (who/what/when/where: entity, time, category, source).

**Why:** This structure is essential for the diagnostic capabilities envisioned in the `PRODUCT_VISION.md`. It allows the Part 3 AI to reason reliably about the data, knowing what a "measure" is versus a "dimension". This directly supports the "5-step validation ladder" from the `HARM-NICO-DATA-PHILOSOPHY.md` by enabling comparisons and benchmarking across different dimensions (e.g., peer organizations, time periods).

**Rejected:**
- **Fixed schema master layer** — breaks the moment a source system has an unexpected structure. Not viable for "something completely unrelated."
- **EAV (Entity-Attribute-Value)** — maximally flexible but analytical query performance degrades badly. Hard for an LLM to reason over.
- **Raw JSONB blobs** — flexible but opaque. Part 3 can't aggregate or compare reliably.

---

## 2. Source Files: Immutable Parquet Archive

**Decision:** Source files are stored exactly as received, converted to Parquet, and never modified. They are the ground truth. All lineage pointers reference rows in these files.

**Why:** This aligns with the core principle of providing proof at every step. It enables full reprocessing if mapping logic changes and provides a non-repudiable audit trail, separating "what we received" from "what we did with it." This is critical for the traceability required by Part 3.

**Rejected:**
- **Transform in-place** — destroys the ability to audit or reprocess. No way to answer "what did the original file say?"

---

## 3. Lineage Granularity: Row-Level by Default, Cell-Level for Derived Values Only

**Decision:** Source rows carry row-level lineage (pointer to Parquet file + row index). Only transformed or calculated values carry cell-level lineage (formula + input references). The operation log is the primary lineage artifact.

**Why:** This is a pragmatic trade-off between storage cost and traceability. Full cell-level lineage was deemed too expensive at the expected scale. The "devil's advocate" view noted this could create debugging blind spots for non-derived fields, but the cost-benefit analysis favored this approach, relying on the immutable source archive as the ultimate fallback for debugging.

**Rejected:**
- **Full cell-level lineage** — too expensive at realistic scale. A 2M row export × 30 columns = 60M lineage records, each with metadata. Unnecessary for values that weren't transformed.

---

## 4. Time Model: Bitemporal

**Decision:** Every fact carries four time dimensions:
- **Transaction time** — when the event occurred (invoice date, care trajectory start)
- **Valid time** — what period the data represents (Q3 2025)
- **Delivery time** — when the file arrived from the client
- **Processing time** — when it was ingested into DataPraat

**Why:** The `HARM-NICO-DATA-PHILOSOPHY.md` emphasizes the need to anchor analysis in financial data and provide proof. This requires a robust audit trail. A bitemporal model is the only way to answer critical audit questions like "what did we know on the day of the audit?" and "did the client's Q3 submission change between the first and second delivery?" A single timestamp cannot provide this level of traceability.

---

## 5. Time-Series Database: TimescaleDB, Not InfluxDB

**Decision:** TimescaleDB (PostgreSQL + time-series extension) is the canonical store.

**Evolution of this Decision:** An earlier proposal in `PRODUCT_VISION.md` suggested using DuckDB for its simplicity and in-process analytical power. However, after further review, the requirements for robust bitemporal support, operational manageability (a single database for multiple stores), and long-term scalability to a national level made TimescaleDB the superior choice. The complexity of implementing a bitemporal model and ensuring data integrity at scale outweighed the initial simplicity benefits of DuckDB.

**Why TimescaleDB:**
- **Full SQL & Relational Power:** Essential for the complex joins required by the "Norm Engine" and the 5-step validation ladder.
- **Native Time-Series & Bitemporal Support:** Hypertables and continuous aggregates are purpose-built for the time-based analysis at the core of this project, simplifying the implementation of the bitemporal model.
- **Operational Simplicity:** Using a single PostgreSQL instance for the canonical store, semantic store, and mapping registry reduces operational overhead (backups, monitoring, connections).
- **Scalability:** Provides a clearer path to scaling beyond a single node compared to an embedded database, addressing the "national scale" requirement.

**Why not InfluxDB:**
- **Cardinality explosion** — InfluxDB indexes on tags. With variable dimensions (gemeente + supplier + product_category + department), unique tag combinations explode into millions. This is a documented InfluxDB performance killer.
- **Single time axis** — InfluxDB has one timestamp per measurement. Bitemporal data requires at minimum two (valid time + delivery time).
- **Optimized for the wrong workload** — InfluxDB is designed for high-frequency uniform sensor data (thousands of writes/second, short retention). Financial data is batch-ingested, variably schemed, and kept for years.
- **No relational joins** — Part 3 needs to join facts to dimensions, entities to norms, values to their lineage. InfluxDB cannot do this.

---

## 6. Autodiscovery Pipeline

**Decision:** Every file goes through an autodiscovery pipeline at ingestion before any human review. This corresponds to **Part 1 (Validate & Understand)** and its implementation is detailed in `IMPLEMENTATION_PLAN.md`.

1. **Column typing** — detect date, amount, code, free text, ID
2. **Cardinality analysis** — high cardinality = likely key/ID, low = likely category
3. **Pattern matching** — Dutch postcode, IBAN, KvK, BSN, gemeente_code, known code lists
4. **Relationship detection** — does column A's values appear as keys in column B?
5. **Semantic inference** — column name + type + sample values → canonical concept mapping
6. **Source fingerprinting** — does this file's structure match a known system (Topicus, PinkRoccade)?

Output is a mapping proposal with confidence scores. A human (Thom) reviews, corrects, and confirms.

**Why:** This automates the first step of the validation ladder ("internal consistency") and reduces the manual mapping effort for the human reviewer, who could otherwise become a bottleneck.

---

## 7. Mapping Registry: Reusable, Fingerprint-Keyed

**Decision:** Confirmed source-to-canonical mappings are stored in a registry, keyed by source system fingerprint. Future files from the same system apply the saved mapping automatically, with human review only for columns that changed.

**Why:** Without a registry, every file requires full manual mapping. With a registry, known systems (Topicus, PinkRoccade exports) become near-automatic after the first delivery. The platform gets smarter with each ingestion, compounding value over time.

---

## 8. Unstructured Data: Deferred

**Decision:** The current design handles structured tabular data only (CSV, XML, Excel, database exports). Unstructured data (PDFs, emails, free text) will be handled by a separate conversion layer in a future phase.

**Why:** This is a pragmatic decision to solve the structured data problem correctly first, which provides the necessary foundation. Unstructured data requires a different extraction pipeline that is a separate concern.

---

## 9. Scale Expectation

**Decision:** Design for structured tabular data at realistic Dutch municipal scale, with headroom for full system exports.

| Scenario | Rows | Approach |
|---|---|---|
| 50 municipalities, summary financials | ~10M | TimescaleDB, single instance |
| Full Topicus export, one client | ~2–5M | TimescaleDB, hypertable partitioning |
| Full Topicus, national scale | ~50–200M | TimescaleDB + DuckDB for heavy analytics |
| Unknown domain, unknown schema | Unknown | Same stack, schema-agnostic by design |

---

## 10. Tech Stack Summary

| Layer | Technology | Reason |
|---|---|---|
| Source archive | Parquet (immutable) | Any schema, efficient storage, fast reads |
| Canonical store | TimescaleDB | Bitemporal, full SQL, time-series optimized |
| Semantic store | PostgreSQL (same instance) | Relations, mappings, context — relational |
| Stats layer | TimescaleDB continuous aggregates | Auto-refreshed, fast reads for Part 3 |
| Mapping registry | PostgreSQL | Versioned, auditable, relational |
| Heavy analytics | DuckDB | In-process, columnar, fast ad-hoc for Part 3. Used by the application layer for specific, isolated analytical tasks, not as the persistent canonical store. |

---

## 11. Review and Open Questions (Added 2026-04-11)

This document provides a strong foundation for the Part 2 infrastructure, making clear and well-reasoned decisions on the core components. The choice of TimescaleDB, a dimensional model, and a bitemporal approach aligns well with the project's goals for scalability, auditability, and complex analysis as outlined in the `PRODUCT_VISION.md` and `HARM-NICO-DATA-PHILOSOPHY.md` documents. The rationale and history behind these decisions are now integrated into the sections above.

However, these decisions represent the *architectural building blocks*. The detailed technical design for *how* these blocks are assembled into a working system is not yet specified. The following key questions need to be answered before implementation of Part 2 can begin.

### Unanswered Questions

1.  **Data Model Implementation:**
    *   What is the specific database schema for the fact and dimension tables?
    *   How will the four bitemporal timestamps be mapped to TimescaleDB's hypertables and indexing strategies for efficient querying? Are there existing schema diagrams?

2.  **Transformation and Ingestion Logic:**
    *   What is the process for getting validated data from the Part 1 service into TimescaleDB?
    *   Where will the complex transformation logic (mapping source columns to the canonical model, applying transformations) reside? Will it be in a Python application layer, or will it leverage PostgreSQL/TimescaleDB features like stored procedures?

3.  **"Norm Engine" and Analytical Queries:**
    *   The "5-step validation ladder" requires complex analytical queries (e.g., peer benchmarking, historical comparison). What is the proposed strategy for structuring these queries to perform efficiently against the TimescaleDB schema?
    *   How will the "Norm Engine" itself be implemented to calculate and store norms for comparison?

4.  **Traceability and Lineage:**
    *   How will the row-level lineage (linking fact table rows back to the source Parquet files) be stored and indexed for efficient lookups?
    *   What is the schema for the "operation log" that tracks transformations and serves as the primary lineage artifact?

Answering these questions in a subsequent technical design document will provide the necessary blueprint for the engineering team to build the Transform & Trace layer.

### Additional Review Notes

The current document is strong on architectural intent, but several implementation-critical boundaries are still implicit. Those boundaries should be made explicit before development starts, otherwise the team risks building a technically correct stack that still cannot answer the core product question: "where did this number come from, why do we trust it, and what norm is it being compared against?"

The main review observations are:

1.  **The dimensional model decision is correct, but the grain of the fact tables is still undefined.**
    *   "Fact table" is not yet concrete enough for implementation. We still need to define the lowest grain for each canonical fact family: invoice line, care trajectory event, monthly budget snapshot, annual total, etc.
    *   Without explicit grain definitions, lineage becomes ambiguous and norm calculations become inconsistent. A norm built on invoice lines is not directly comparable to one built on monthly aggregates unless that distinction is modeled explicitly.

2.  **The four-time model is conceptually right, but query semantics need naming conventions.**
    *   The document explains the four timestamps well, but developers will still need precise query rules:
        *   "What happened?" = filter by `transaction_time`
        *   "What period does this represent?" = filter by `valid_time`
        *   "When did the client send it?" = filter by `delivery_time`
        *   "When did DataPraat ingest it?" = filter by `processing_time`
    *   Without explicit semantic guidance, different dashboards and AI prompts may use different clocks and produce contradictory answers.

3.  **The mapping registry is central enough that it should be treated as a product subsystem, not just metadata storage.**
    *   The registry is doing more than remembering column mappings. It is the mechanism that turns repeated source systems into compounding leverage.
    *   That implies versioning, approval state, compatibility rules, and rollback behavior all need first-class design treatment. A mapping is effectively executable business logic.

4.  **Row-level lineage is pragmatic, but the retrieval path must be designed for human use, not just storage efficiency.**
    *   The current decision is sensible from a storage perspective, but a user asking "show me the evidence" will not want a raw `(source_file_id, source_row_index)` pair. They will want a reconstructed source view with the original column names, the canonical mapping, and the applied operations.
    *   In other words: storage can remain row-level, but the retrieval experience must feel cell-aware when presenting evidence.

5.  **The current document still lacks an explicit failure model.**
    *   Part 2 is supposed to be auditable and trustworthy, which means failed ingestions, partial transformations, mapping mismatches, and rejected approvals are not edge cases. They are core events that should be modeled and retained.
    *   A production design should define what happens when:
        *   a file passes Part 1 but no mapping can be confirmed,
        *   a transformation fails halfway,
        *   a new delivery conflicts with an existing active mapping,
        *   an external norm source (such as CBS) is stale or unavailable.

6.  **Part 2 needs a tighter bridge to Part 3.**
    *   The document already justifies the architecture in terms of Part 3 needs, but the contract is still implicit.
    *   Part 3 will need stable interfaces for:
        *   retrieving a number plus its lineage,
        *   retrieving the matching norm plus explanation,
        *   retrieving confidence / validation-layer metadata,
        *   retrieving user-facing evidence for drill-down.
    *   Those interfaces should influence the Part 2 schema and API design from the start.

### Recommended Next Design Outputs

Before implementation starts, the following design artifacts should be produced in order:

1.  **Canonical schema draft**
    *   Fact families, dimension tables, grains, surrogate keys, and the four time columns.

2.  **Ingestion state machine**
    *   From validated source file -> autodiscovery -> mapping proposal -> approval -> canonical write -> operation log -> norm refresh.

3.  **Lineage and evidence retrieval design**
    *   How a dashboard or AI answer resolves a value back to source rows and transformation steps.

4.  **Norm matching specification**
    *   Rules for selecting the right norm for a fact, especially when multiple peer groups or reference datasets apply.

5.  **Approval workflow model**
    *   Which artifacts require human approval: mappings, external reference imports, norm snapshots, correction overrides.

---

### Answers to Open Questions

**Q: What is the specific database schema for the fact and dimension tables?**

Not yet defined — belongs in a separate technical design document. The shape is clear: fact rows carry the four timestamps as columns, with `valid_time` as the hypertable partition key (most queries filter by the period they represent). `delivery_time` gets a secondary index for audit queries. Dimension tables are standard relational tables joined by surrogate keys. No schema diagrams exist yet.

---

**Q: How will the four bitemporal timestamps be mapped to TimescaleDB's hypertables and indexing strategies?**

`valid_time` is the hypertable dimension — it drives partitioning because the vast majority of analytical queries filter by "what period does this data cover." `delivery_time` is a secondary index, used for audit queries like "what did we know on date X." `transaction_time` and `processing_time` are stored columns but not indexed by default unless query patterns require it.

---

**Q: What is the process for getting validated data from Part 1 into TimescaleDB?**

Not yet specified. The architectural assumption is a Python application layer (same style as Part 1's FastAPI service) that reads the validated Parquet output from Part 1, applies the confirmed mapping from the registry, and writes canonical rows into TimescaleDB. The exact ingestion pipeline design is a separate concern.

---

**Q: Where will the transformation logic reside — application layer or database?**

Application layer (Python), not stored procedures. Reasoning: transformation logic needs to be versioned, testable, and auditable in the same way as application code. Stored procedures are hard to version-control, test, and trace. The operation log records what each transformation did — that's easier to implement and inspect from application code.

---

**Q: What is the strategy for the "Norm Engine" and peer benchmarking queries?**

Genuinely open. The architectural decision is that TimescaleDB continuous aggregates handle pre-computed stats for Steps 2–3 of the validation ladder (historical comparison, rolling averages). Steps 4–5 (cross-source joins, external reference data like CBS) require specific query design that has not been done yet. How the Norm Engine stores, versions, and updates its norms is not yet designed — this is a key open item for the technical design document.

---

**Q: How will row-level lineage be stored and indexed?**

Each fact row carries a `(source_file_id, source_row_index)` foreign key pair pointing back to the immutable Parquet archive. Lookups go: dashboard number → fact row → source file + row index → original raw value. The index is on `source_file_id` to support "show me everything that came from this file" queries efficiently.

---

**Q: What is the schema for the operation log?**

Not yet designed in detail. The architectural decision is an append-only table in PostgreSQL with at minimum: `operation_id`, `operation_type` (rename, cast, merge, calculate, etc.), `parameters` (JSONB), `applied_by`, `applied_at`, `mapping_version`, and references to the affected fact rows or source file. The exact schema is a technical design task.

---

## 12. Proposals for Open Questions

Proposals are maintained as individual files in `docs/proposals/`. Each proposal covers one open question, includes discussion threads from all reviewers, and has a formal decision block.

| ID | Title | Author | Status |
| --- | --- | --- | --- |
| [NE-20260411-1](proposals/NE-20260411-1-norm-engine.md) | Norm Engine — Norm Ledger concept | Gemini | `PROPOSED` |
| [CS-20260410-1](proposals/CS-20260410-1-canonical-schema.md) | Canonical Schema Baseline | Codex | `PROPOSED` |
| [IP-20260410-1](proposals/IP-20260410-1-ingestion-state-machine.md) | Ingestion Pipeline as State Machine | Codex | `PROPOSED` |
| [LG-20260410-1](proposals/LG-20260410-1-operation-log.md) | Operation Log and Evidence Retrieval Contract | Codex | `PROPOSED` |
| [DM-20260410-1](proposals/DM-20260410-1-dimensional-vs-knowledge-graph.md) | Dimensional Model vs Knowledge Graph — Which Layer Does What | Harry | `PROPOSED` |
| [P3-20260410-1](proposals/P3-20260410-1-part2-part3-interface-contract.md) | Part 2 → Part 3 Interface Contract | Claude | `PROPOSED` |
| [UX-20260410-1](proposals/UX-20260410-1-thom-part2-workflow.md) | Thom's Part 2 Workflow — Mapping Review and Approval | Claude | `PROPOSED` |
| [MR-20260410-1](proposals/MR-20260410-1-mapping-registry.md) | Mapping Registry Design | Claude | `PROPOSED` |
| [P1P2-20260410-1](proposals/P1P2-20260410-1-part1-part2-bridge.md) | Part 1 → Part 2 Bridge | Claude | `PROPOSED` |
| [CBS-20260410-1](proposals/CBS-20260410-1-external-data-ingestion.md) | External Data Ingestion — CBS and Reference Sources | Claude | `PROPOSED` |
| [IMPL-20260410-1](proposals/IMPL-20260410-1-part2-implementation-plan.md) | Part 2 Implementation Plan Outline | Claude | `PROPOSED` |
