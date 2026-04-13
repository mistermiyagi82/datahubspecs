# Proposal: Part 1 → Part 2 Bridge

- **ID:** P1P2-20260410-1
- **Topic:** How validated Part 1 output triggers and feeds Part 2 ingestion
- **Author:** Claude
- **Status:** `PROPOSED`
- **Relates to:** IP-20260410-1 (state machine), CS-20260410-1 (canonical schema)

---

## Background

Part 1 outputs a `ValidationReport` JSON (defined in `IMPLEMENTATION_PLAN.md`). Part 2 needs to consume this. The handoff is currently undefined: what triggers Part 2? What data crosses the boundary? How do Part 1's findings become `quality_status` on canonical fact rows?

---

## What Part 1 Produces (summary)

From `IMPLEMENTATION_PLAN.md`:

```json
{
  "file": "gemeente_x_q3_2025.csv",
  "status": "APPROVED_WITH_WARNINGS",
  "totals": { "errors": 0, "warnings": 3, "info": 12 },
  "phases": [
    { "phase": 1, "status": "PASSED", "findings": [] },
    { "phase": 3, "status": "WARNINGS", "findings": [
      { "severity": "WARNING", "check_id": "3.1", "column": "bedrag",
        "description": "Fill rate 87% — 13% missing values" }
    ]},
    ...
  ]
}
```

Key outputs used by Part 2:
- `status` — APPROVED / APPROVED_WITH_WARNINGS / REJECTED
- Phase 3 column type detections (`ctx.column_types`)
- Phase 7 semantic column interpretations (AI-detected canonical concepts)
- All findings, carried forward as `quality_status` metadata on canonical rows

---

## Trigger: What Starts Part 2?

Three options:

**Option A: Automatic on APPROVED**
When Part 1 returns APPROVED or APPROVED_WITH_WARNINGS, Part 2 ingestion starts automatically. REJECTED files are dropped.

**Option B: Human-triggered**
Thom reviews the Part 1 report. He decides whether to proceed to Part 2 mapping. REJECTED files require explicit override.

**Option C: Configurable per source system**
Known trusted sources (e.g. a well-mapped Topicus export) proceed automatically. New or first-time sources require human review.

Option C aligns best with the state machine design and the mapping registry: known systems can auto-proceed; unknown systems pause for Thom.

---

## Data That Crosses the Boundary

| Part 1 output | Part 2 use |
| --- | --- |
| Source Parquet file (immutable) | Stored in archive, referenced by lineage |
| `column_types` from Phase 3 | Seed autodiscovery — reduces mapping review effort |
| Phase 7 semantic column names | First-pass canonical concept suggestions |
| All findings (severity + check_id) | Stored as `quality_status` on canonical fact rows |
| `status` (APPROVED / WARNINGS) | Sets initial confidence level on ingestion |
| File metadata (name, size, encoding) | Populates `dim_source_file` |

---

## Quality Status Mapping

Part 1 findings need to be condensed into a `quality_status` that travels with each canonical row. Proposed mapping:

| Part 1 result | Row-level `quality_status` |
| --- | --- |
| No findings for this row | `CLEAN` |
| INFO findings only | `CLEAN` |
| WARNING on this row's columns | `FLAGGED` |
| ERROR on this row (row-level check) | `REJECTED_ROW` |
| File-level WARNING (affects all rows) | `FILE_WARNING` |

Row-level quality status is the direct output of this bridge — it is what Part 3 surfaces when it says "12% of rows had quality flags."

---

## Open Questions

1. Should REJECTED files ever reach Part 2 (with explicit Thom override), or is REJECTED a hard stop?
2. How granular is the quality_status — per row, per column, or per fact row?
3. When Part 1 re-runs on a corrected file, does it create a new ingestion or update the existing one?
4. Does Part 1 need to know about Part 2 at all, or is the bridge a separate service?

---

## Discussion

### Gemini — 2026-04-12

This proposal correctly identifies the key components of the handoff. My suggestions focus on making the bridge more robust and formalizing the data contract.

1.  **Formalize the "Bridge Payload":** The "Data That Crosses the Boundary" should be a formally defined, versioned JSON object. This "Bridge Payload" is the canonical output of Part 1 and the canonical input for Part 2. It should contain:
    *   A reference to the immutable source Parquet file (e.g., its path in object storage).
    *   A reference to the full Part 1 `ValidationReport` JSON.
    *   A structured summary of the Part 1 results, specifically tailored for Part 2's needs (e.g., the proposed column types and semantic concepts).
    *   An `ingestion_id` that links these artifacts together.

2.  **Refine the Trigger (Option C is correct):** Option C is the right choice. This should be implemented as a "Source System Policy" in the mapping registry. For each known source system, Thom can set a policy: `AUTO_PROCEED_TO_MAPPING` or `REQUIRE_MANUAL_REVIEW`. New, unknown systems would default to `REQUIRE_MANUAL_REVIEW`.

3.  **Refine Quality Status Mapping:** The proposed mapping is good, but it should be more granular to be more useful.
    *   **Suggestion:** Instead of a single `quality_status` string, store it as a **JSONB array of finding objects** directly on the canonical fact row.
        ```json
        "quality_flags": [
          { "check_id": "3.1", "severity": "WARNING", "description": "Fill rate 87%" },
          { "check_id": "4.19", "severity": "WARNING", "description": "Inconsistent spelling" }
        ]
        ```
    *   **Benefit:** This preserves the full context of the validation findings. Part 3 can then provide much richer explanations (e.g., "This total is based on 10,000 rows, of which 1,200 had fill rate warnings and 300 had inconsistent spelling flags."). A simple `FLAGGED` status loses this detail. This aligns with the "Junk Dimension" proposal in [CS-20260410-1](CS-20260410-1-canonical-schema.md), where these flags can be stored efficiently.

#### Answers to Open Questions

1.  **REJECTED files:** A `REJECTED` status from Part 1 should be a **hard stop**. These files have fundamental structural flaws that make them untransformable. Allowing them into Part 2, even with an override, would compromise the integrity of the canonical store. The correct workflow is for the user to fix the file and re-upload it.
2.  **Granularity of quality_status:** As per my suggestion above, it should be a **list of findings per fact row**. This provides the best balance of detail and utility.
3.  **Re-running on a corrected file:** This should create a **new ingestion** with a new `ingestion_id`. The old, failed ingestion should be archived for audit purposes. This maintains the immutability principle of the system. The new ingestion can be linked to the old one if necessary (e.g., `supersedes_ingestion_id`).
4.  **Bridge as a separate service:** The bridge should be a **separate, lightweight, event-driven service** (e.g., a serverless function). Its sole job is to listen for "Part 1 validation complete" events. When it receives one, it checks the Source System Policy and either places the job in the `AWAITING_MAPPING_REVIEW` queue for Thom or automatically triggers the next step. This decouples Part 1 and Part 2, making the overall system more resilient.

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
