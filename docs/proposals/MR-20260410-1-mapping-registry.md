# Proposal: Mapping Registry Design

- **ID:** MR-20260410-1
- **Topic:** Mapping registry — structure, versioning, and reuse
- **Author:** Claude
- **Status:** `PROPOSED`
- **Relates to:** IP-20260410-1 (state machine), UX-20260410-1 (Thom workflow), DM-20260410-1 (data model)

---

## Background

The mapping registry is the mechanism that makes DataPraat compound value over time. A mapping is not just metadata — it is executable business logic: "column X from source system Y means canonical concept Z, transformed with rule W." Without a proper design, the registry is just a lookup table and loses its power.

Gemini's review (section 11) explicitly called this out: "The mapping registry is central enough that it should be treated as a product subsystem, not just metadata storage."

---

## What a Mapping Is

A mapping connects a **source system fingerprint** to a set of **column-level transformation rules** that produce canonical fact and dimension rows.

```
Source fingerprint
  └── Column mappings (one per source column)
        ├── source_column_name
        ├── canonical_concept       (e.g. "amount", "entity_id", "valid_date")
        ├── canonical_fact_family   (e.g. "fact_financial_transaction")
        ├── transformation_rule     (e.g. "cast_to_decimal", "nl_date_to_iso", "ignore")
        ├── parameters              (JSONB — e.g. input/output format)
        └── confidence              (auto-detected vs. human-confirmed)
```

---

## Source Fingerprint

A fingerprint uniquely identifies a source system's export structure without depending on exact column names (which change between versions).

Proposed fingerprint components:
- Ordered list of normalized column names (lowercased, stripped)
- File format (CSV / Excel / XML)
- Approximate row count band (order of magnitude)
- Detected encoding and delimiter
- Optionally: presence of known identifier patterns (BSN, KvK, AGB code)

Two files from the same system at different times should produce the same or very similar fingerprint — allowing fuzzy matching.

---

## Versioning

A mapping is versioned. When Thom confirms changes to an existing mapping (e.g. a supplier renamed a column), a new version is created. The old version is retained.

Every canonical fact row carries `mapping_version_id` — meaning you always know which version of the mapping produced a given row, and you can reprocess with a newer version if needed.

Version states:
- `DRAFT` — proposed by autodiscovery, not yet confirmed
- `ACTIVE` — confirmed by a human, applied to new ingestions
- `SUPERSEDED` — replaced by a newer version, retained for historical rows
- `DEPRECATED` — no longer used, source system retired

---

## Compatibility Rules

When a new delivery arrives and the fingerprint partially matches an existing mapping:
- Columns present in both: apply existing mapping (high confidence)
- Columns in new file but not in existing mapping: flag as `UNMAPPED`, require human review
- Columns in existing mapping but not in new file: flag as `MISSING`, warn Thom

This is the `PARTIALLY_MAPPED` state from IP-20260410-1.

---

## Rollback

If a confirmed mapping produces bad canonical data, Thom should be able to:
1. Revert the mapping to the previous version
2. Mark affected canonical rows as `SUPERSEDED`
3. Re-run ingestion with the corrected mapping

This requires the source Parquet archive (immutable) and the mapping version on each fact row.

---

## Open Questions

1. Should mappings be shareable across organizations? (e.g. a Topicus mapping confirmed by one client reused by another)
2. Who owns a mapping — the data consultant or the platform?
3. How are semantic column names (canonical concepts) governed? Who can add a new canonical concept?
4. Should mappings be exportable / importable as YAML or JSON for version control outside the database?

---

## Discussion

### Gemini — 2026-04-12

This proposal lays out a robust framework for the mapping registry. Here are some suggestions to refine it further and address the open questions.

1.  **Enhance Fingerprint Robustness with Semantic Hashing:** The proposed fingerprint components are good, but can be made more resilient to minor, non-breaking changes.
    *   **Suggestion:** Instead of a simple ordered list of normalized column names, consider a "semantic hash" that takes into account the *meaning* of columns. This could involve:
        *   Hashing the data types and cardinalities (from Part 1 profiling).
        *   Hashing the results of semantic inference (from Part 1, e.g., "this column looks like an IBAN").
        *   Using a fuzzy matching algorithm on column names (e.g., Levenshtein distance) to account for slight variations.
    *   **Benefit:** This allows for "fuzzy matching" of fingerprints, reducing the need for Thom to re-approve mappings for trivial changes.

2.  **Formalize `transformation_rule` and `parameters`:** The `transformation_rule` and `parameters` fields are critical for executable logic.
    *   **Suggestion:** Define a strict schema for these. `transformation_rule` should be an enum (e.g., `CAST_TO_DECIMAL`, `NL_DATE_TO_ISO`, `REPLACE_NULL`, `LOOKUP_DIMENSION`). `parameters` should be a JSONB object whose schema is determined by the `transformation_rule`.
    *   **Example:**
        ```json
        {
          "transformation_rule": "CAST_TO_DECIMAL",
          "parameters": {
            "input_format": "NL_NUMBER_FORMAT",
            "output_scale": 2
          }
        }
        ```
    *   **Benefit:** This makes the transformations truly executable and auditable, and allows the UI to build dynamic forms for Thom to configure them.

3.  **Canonical Concept Governance (Addressing Open Question #3):** This is a critical piece for the long-term consistency of the platform.
    *   **Suggestion:** Implement a dedicated "Canonical Concept Registry" (CCR) as a separate, versioned table. This CCR would define all canonical concepts (e.g., `amount`, `client_id`, `service_start_date`), their data types, and potentially their allowed value ranges or formats.
    *   **Ownership:** The platform (or a designated data steward) owns the CCR. Thom can *propose* new concepts, but they require formal approval to be added to the CCR.
    *   **Benefit:** Prevents concept sprawl, ensures consistency across clients, and provides a single source of truth for the meaning of data.

4.  **Mapping Ownership (Addressing Open Question #2):**
    *   **Suggestion:** Mappings are owned by the **platform**, but associated with a specific **client organization** and potentially a **source system**.
    *   **Benefit:** This allows the platform to manage and reuse mappings while still respecting client-specific variations.

5.  **Shareability of Mappings (Addressing Open Question #1):**
    *   **Suggestion:** Yes, mappings should be shareable, but with explicit approval. If a mapping for "Topicus Export v2" is confirmed by Client A, Client B should be able to apply it, but Thom would still review and confirm its applicability to Client B's data.
    *   **Mechanism:** The platform could offer a "suggested mapping" feature based on matching fingerprints from other clients.

6.  **Export/Import for Version Control (Addressing Open Question #4):**
    *   **Suggestion:** Yes, mappings should be exportable as YAML/JSON. This allows for external version control (e.g., Git) and easier sharing/backup. The platform's UI should provide this functionality.
    *   **Benefit:** Supports advanced users and provides an additional layer of auditability.

By formalizing these aspects, the mapping registry becomes a powerful, auditable, and reusable component that truly compounds value over time.

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
