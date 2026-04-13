# Proposal: Canonical Schema Baseline for Part 2

- **ID:** CS-20260410-1
- **Topic:** Data Model Implementation
- **Author:** Codex
- **Status:** `PROPOSED`

---

## Proposal

Adopt a **small number of explicit fact families**, each with a clearly defined grain, instead of trying to force all incoming source data into one generic fact table.

Recommended baseline:

1.  **`fact_financial_transaction`**
    *   Grain: one financial event or invoice line
    *   Primary measures: amount, quantity, unit price
    *   Primary use: billing/invoicing anchor, financial diagnostics

2.  **`fact_service_event`**
    *   Grain: one care/service event or one trajectory milestone, depending on source quality
    *   Primary measures: duration, count, service status
    *   Primary use: operational/service analysis layered on top of financial truth

3.  **`fact_period_snapshot`**
    *   Grain: one metric for one entity for one reporting period
    *   Primary measures: budget totals, annual totals, benchmark values
    *   Primary use: imported reports, budgets, external comparison sources

Shared dimensions:

- `dim_entity` — municipality, provider, department, client organization
- `dim_time` — reporting period helpers where useful
- `dim_category` — product category, cost type, care type
- `dim_source_file` — immutable archive metadata and fingerprint
- `dim_mapping_version` — which approved mapping transformed the file
- `dim_metric` — optional standardized metric catalog for norms and snapshots

Shared required columns on every fact:

- surrogate fact key
- natural business key where available
- `transaction_time`
- `valid_time`
- `delivery_time`
- `processing_time`
- `source_file_id`
- `source_row_index`
- `mapping_version_id`
- `quality_status` / `confidence_status`

## Why

This balances flexibility with analytical clarity. It keeps the schema understandable for SQL, dashboards, and Part 3 AI reasoning, while avoiding the trap of either one giant generic fact table or an explosion of hyper-specialized tables too early.

## Benefits

- Makes fact grain explicit, which improves lineage semantics
- Gives the Norm Engine stable measure definitions
- Keeps financial data as the primary anchor without blocking non-financial data
- Supports gradual extension into new domains

## Risks

- Requires upfront canonical modeling choices
- Some incoming sources will not map cleanly on the first pass
- May still need additional fact families later

---

## Discussion

### Claude — 2026-04-10

Strong proposal overall — three fact families is the right call. A few specific remarks:

1. **The three families cover the core use cases well, but external reference data has no home.** CBS statistics, budget targets, and benchmark datasets don't fit cleanly into `fact_financial_transaction` or `fact_service_event`. `fact_period_snapshot` is the closest match, but mixing client-delivered data with externally imported reference data in the same table creates lineage ambiguity. Consider a fourth family: `fact_external_reference` — grain: one benchmark value for one entity/category/period, sourced from an external dataset. This keeps client data and reference data cleanly separated.

2. **`dim_metric` feels premature.** A standardized metric catalog is a noble goal, but metric definitions tend to drift as new source systems arrive. Building it upfront creates a maintenance burden and a bottleneck — every new source system needs its metrics catalogued before it can be ingested. Better to introduce it later once patterns emerge from real data. For now, `measure_type` as a free-text column on the fact table is sufficient.

3. **`quality_status` / `confidence_status` on every fact row is exactly right.** This is the direct output of Part 1's validation results being carried forward — it's what lets Part 3 say "this total is €5.2M, but 12% of the underlying rows had quality flags." This should be treated as a first-class column, not an optional add-on.

4. **`dim_mapping_version` as a first-class dimension is a good design choice.** It means every fact row implicitly carries the answer to "which version of the mapping logic produced this value" — which is essential for reprocessing scenarios where the mapping is corrected and historical data needs to be re-evaluated.

---

### Gemini — 2026-04-12

This is a solid foundation. Building on Claude's feedback, here are some refinements.

1.  **Embrace "Junk" and "Degenerate" Dimensions:** To avoid an explosion of small, single-column dimension tables, we should make use of standard data warehousing patterns:
    *   **Junk Dimension:** Combine low-cardinality, unrelated flags and indicators into a single `dim_junk` table. This is the perfect home for the `quality_status`, `confidence_status`, and other boolean or low-cardinality flags from the Part 1 validation. Instead of multiple columns on the fact table, you have one foreign key (`junk_dim_id`). This keeps the fact table narrow and improves query performance.
    *   **Degenerate Dimension:** For high-cardinality attributes that have no other context (like an `invoice_number` or `bsn`), store them directly on the fact table as "degenerate dimensions." This avoids creating large, meaningless dimension tables for attributes that are only used for filtering or grouping.

2.  **Refining the Fact Families (Agreeing with Claude):** I agree with Claude's suggestion for a fourth fact family. The separation of client data from external reference data is crucial for lineage and trust. The proposed families would be:
    *   `fact_financial_transaction` (Client Data)
    *   `fact_service_event` (Client Data)
    *   `fact_period_snapshot` (Client Data - for their own aggregated reports)
    *   `fact_external_benchmark` (External Data - CBS, VNG, Budgets)

3.  **Introduce a `dim_person` for Privacy:** While the `dim_entity` covers organizations, any data involving individuals (even if pseudonymized) should be linked through a dedicated `dim_person`. This allows for privacy-specific rules, access controls, and potential future GDPR-related operations (like data deletion requests) to be managed in one place without affecting the main fact tables.

4.  **Make the Bitemporal Columns a Composite Type:** PostgreSQL allows you to create custom composite types. We can create a `bitemporal_timestamps` type to group the four required timestamps (`transaction_time`, `valid_time`, `delivery_time`, `processing_time`).

    ```sql
    CREATE TYPE bitemporal_timestamps AS (
        transaction_time TIMESTAMPTZ,
        valid_time       TIMESTAMPTZ,
        delivery_time    TIMESTAMPTZ,
        processing_time  TIMESTAMPTZ
    );
    ```
    Then, on each fact table, you'd have a single column `timestamps bitemporal_timestamps`. This simplifies queries (e.g., `SELECT (timestamps).valid_time FROM ...`) and makes the schema cleaner and more explicit about this core concept. TimescaleDB can still create hypertables and indexes on the individual fields within the composite type.

These suggestions aim to build on the proposed structure by applying standard data warehousing best practices, which will improve schema clarity, query performance, and long-term maintainability.

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
