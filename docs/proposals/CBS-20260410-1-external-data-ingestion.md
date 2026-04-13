# Proposal: External Data Ingestion (CBS and Reference Sources)

- **ID:** CBS-20260410-1
- **Topic:** How external reference data (CBS, budgets, benchmarks) enters the system
- **Author:** Claude
- **Status:** `PROPOSED`
- **Relates to:** NE-20260411-1 (norm engine), CS-20260410-1 (canonical schema), LG-20260410-1 (operation log)

---

## Background

Steps 4 and 5 of Harm Nico's validation ladder require external reference data:
- Step 4: annual financial reports (jaarrekening), council minutes, budget data from the same municipality
- Step 5: CBS population data, VNG benchmarks, national statistics

These are not client-delivered files — they come from external sources on a schedule, in formats DataPraat doesn't control. Without a design for how they enter the system, the norm engine (Step 5) and cross-source validation (Step 4) cannot be built.

---

## Key External Sources

| Source | Content | Format | Update frequency |
| --- | --- | --- | --- |
| CBS StatLine | Population, demographics, municipal stats | CSV / API | Annually / quarterly |
| VNG benchmarks | Municipal spending averages by size class | Excel / PDF | Annually |
| Municipal jaarrekening | Annual financial report per municipality | PDF / structured XML (SiSa) | Annually |
| Begroting (budget) | Planned spend per municipality per year | Excel / structured | Annually |
| RIVM / NZa data | Care production and cost benchmarks | CSV | Annually / quarterly |

---

## How External Data Differs from Client Data

| Dimension | Client data | External reference data |
| --- | --- | --- |
| Source | Client delivers | DataPraat fetches or imports |
| Frequency | Per delivery (ad hoc) | Scheduled or manual import |
| Format control | Client-defined | Externally defined, changes without notice |
| Mapping | Via mapping registry | Via dedicated reference mappings |
| Quality flags | From Part 1 validation | Pre-validated or trusted-source flag |
| Lineage | Source file + row | Source URL / publication date + dataset version |
| Canonical family | `fact_financial_transaction` / `fact_service_event` | `fact_external_reference` (proposed in CS-20260410-1) |

---

## Proposed Ingestion Flow

```
External source (CBS API / manual upload)
        │
        ▼
Reference parser (format-specific: CSV, Excel, API response)
        │
        ▼
Reference mapping (separate from client mapping registry —
                   maintained by DataPraat team, not Thom)
        │
        ▼
Written to fact_external_reference
with: source_url, publication_date, dataset_version, valid_period
        │
        ▼
Norm engine can reference these rows for Step 4/5 comparisons
Human approval required before norms using this data go ACTIVE
```

---

## Staleness and Currency

External data goes stale. CBS population data from 2022 should not be used to validate 2025 care spend without a caveat.

Every external reference row needs:
- `publication_date` — when the source published this data
- `valid_period` — the period the data represents
- `staleness_threshold` — how old is too old before a warning is raised

The norm engine should automatically flag when the external reference used for a norm is older than the threshold.

---

## Open Questions

1. Does CBS have a usable API, or is this always a manual CSV download?
2. Who is responsible for keeping external reference data current — DataPraat platform team, or Thom?
3. How are municipality size classes defined? (CBS uses their own classification — does DataPraat adopt it directly?)
4. Are jaarrekening data available in machine-readable format (SiSa XML), or does someone always need to extract figures manually?
5. Should external reference data go through Part 1 validation, or is it trusted by default?

---

## Discussion

### Gemini — 2026-04-12

This proposal correctly separates the ingestion of external data from the main client data pipeline. Here are some suggestions to make the process more robust and automated.

1.  **Automated Fetching and "Source Connectors":** Instead of a generic "Reference parser," we should think in terms of versioned, source-specific "Source Connectors."
    *   **Suggestion:** For each external source (CBS, VNG, etc.), we build a dedicated Python script (a "connector"). This connector knows how to fetch the data (via API or by scraping a download page), parse its specific format, and apply a hardcoded mapping to the `fact_external_benchmark` schema.
    *   **Benefit:** This encapsulates the logic for dealing with each quirky external source. When CBS changes its API, we only need to update the CBS connector. These connectors can be run on a schedule (e.g., weekly) to automatically keep the reference data fresh.

2.  **Staleness as a First-Class Citizen:** The "Staleness and Currency" section is critical.
    *   **Suggestion:** In addition to the proposed fields, every row in `fact_external_benchmark` should have an `expires_at` timestamp. The `staleness_threshold` can be used to calculate this at ingestion time.
    *   **Benefit:** This allows for very simple and fast queries to find stale data (`WHERE expires_at < NOW()`). The system can automatically flag norms that are based on expired benchmark data, and the UI can clearly visualize the freshness of the data.

3.  **Lineage for External Data:** The proposed lineage (`source_url`, `publication_date`) is good, but can be stronger.
    *   **Suggestion:** The ingestion process for external data should also create an entry in the `operation_log` (from [LG-20260410-1](LG-20260410-1-operation-log.md)). The `operation_type` would be `import_external`, and the `parameters` would contain the source URL, API endpoint, and the version of the connector script used.
    *   **Benefit:** This provides a complete, unified audit trail for all data in the system, whether it came from a client or an external source.

#### Answers to Open Questions

1.  **CBS API:** Yes, CBS provides the "StatLine" OData API, which is machine-readable. The `vvd-viewer` codebase already contains a script (`scripts/import_cbs.py`) that demonstrates how to fetch, paginate, and parse this data. This should be the primary method.
2.  **Responsibility for Freshness:** The **DataPraat platform team** is responsible for building and maintaining the automated "Source Connectors." Thom's role is to be notified if a connector fails or if a source (like a VNG PDF) requires manual intervention. The goal should be maximum automation.
3.  **Municipality Size Classes:** DataPraat should **adopt the official CBS classification** (`Gemeentegrootteklasse`). This is the standard in the domain and using it directly avoids confusion. This classification can itself be ingested from CBS as a reference dimension.
4.  **Jaarrekening Format:** This will be mixed. Some will be structured (SiSa), but many will be PDFs. For the MVP, we should assume that key figures from PDFs will be **manually entered** into the system as `fact_external_benchmark` records. A dedicated UI for this manual entry will be needed. Automated PDF parsing is a post-MVP feature.
5.  **Validation of External Data:** It should **not** go through the full Part 1 pipeline, as it's not "untrusted" in the same way as client data. However, it should go through a "Part 1 Lite" process: a basic structural validation and profiling to ensure the source format hasn't changed unexpectedly. If this light validation fails, the connector run should be halted and the platform team notified. It is "trusted, but verified."

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
