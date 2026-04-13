# Proposal: Thom's Part 2 Workflow

- **ID:** UX-20260410-1
- **Topic:** Human workflow for mapping review and approval in Part 2
- **Author:** Claude
- **Status:** `PROPOSED`
- **Relates to:** IP-20260410-1 (state machine), MR-20260410-1 (mapping registry)

---

## Background

There is a detailed document describing what Thom does in Part 1 (`20260804-initial-file-sanity-check-thom.md`). Nothing equivalent exists for Part 2. The state machine proposal (IP-20260410-1) models the system side of ingestion, but not the human experience. Without this, the mapping review UI and approval flow cannot be designed.

---

## Thom's Part 2 Job (as understood so far)

1. A validated file arrives from Part 1 — it passed structural and content checks
2. The system has auto-discovered column types, patterns, and proposed a mapping to canonical concepts
3. Thom reviews the mapping proposal and confirms, corrects, or rejects it
4. Once confirmed, the file is transformed and written to the canonical store
5. Thom sees the result and approves it for use in dashboards / Part 3

---

## Key Workflow Moments That Need Design

### A. Reviewing a mapping proposal for a known source system
The system has seen this source before (e.g. Topicus Suite4Jeugdzorg). It applies the saved mapping automatically. Most columns match. 2 columns are new.

**What should Thom see?**
- A diff view: "Here's what changed since last time"
- The 2 new columns highlighted with autodiscovery suggestions
- One-click confirm for unchanged columns, focused attention on what's new

### B. Reviewing a mapping proposal for an unknown source system
First time seeing this file structure. No saved mapping. System has proposed mappings based on column names and sample values, with confidence scores.

**What should Thom see?**
- All columns listed with: original name, sample values, proposed canonical concept, confidence score
- Ability to override any mapping
- Ability to mark a column as "ignore" (not mapped to canonical)
- Ability to flag a column as needing a new canonical concept

### C. Reviewing transformation results
After mapping is confirmed and transformation runs, Thom needs to verify the output before it's marked `COMPLETED`.

**What should Thom see?**
- Row count in vs. row count out
- Sample of canonical rows with lineage visible (hover to see source row)
- Summary of Part 1 quality flags carried forward
- Norm comparison: "Totals look 2.3x peer average — expected?"

### D. Handling a superseded delivery
Client re-delivers corrected data for a period already in the system.

**What should Thom see?**
- Alert: "This file covers a period already in the canonical store (Q3 2025, gemeente X)"
- Diff of what changed between old and new delivery
- Explicit confirm: "Replace and supersede previous delivery?"

---

## Open Questions

1. Does Thom work in a web UI, or does this happen in a CLI / API tool?
2. Can Thom delegate mapping approval to the client (client self-service)?
3. What's the SLA — how long can a file sit in `AWAITING_MAPPING_REVIEW` before it's a problem?
4. Are mappings ever rejected outright, or always eventually confirmed?
5. Does Thom need a mobile-friendly view, or is this always desktop?

---

## Discussion

### Gemini — 2026-04-12

This is a crucial proposal for bridging the gap between the system's backend processes and the human user. Here are some suggestions for each workflow moment and answers to the open questions.

#### Suggestions for Workflow Moments

**A. Reviewing a known source system:**
*   **"Smart Diff" View:** The diff view should be more than just a list of changes. It should categorize them:
    *   **New Columns:** Highlighted at the top, requiring action.
    *   **Missing Columns:** Clearly marked, with a suggestion to either confirm their removal or flag an issue with the source file.
    *   **Content Changes:** For existing columns, show a summary of how the data profile has changed (e.g., "Fill rate for 'comments' dropped from 80% to 30%"). This helps Thom spot subtle data quality issues.

**B. Reviewing an unknown source system:**
*   **Interactive Mapping UI:** This should be a rich, interactive interface.
    *   **Live Preview:** As Thom maps a column (e.g., `bedrag` -> `amount`), the UI should show a live preview of the transformed values for the first few rows, including any type casting or normalization. This provides immediate feedback.
    *   **"Save as Draft" and "Request Help":** Thom should be able to save a partially completed mapping as a `DRAFT` and add comments, effectively creating a to-do list or a way to ask a colleague for help on a tricky column.

**C. Reviewing transformation results:**
*   **"Data Reconciliation" Dashboard:** This view is critical for final approval. It should include:
    *   **Control Totals:** Key financial columns should have their totals summed up before and after transformation. Any discrepancy must be explained (e.g., "2 rows with invalid amounts were excluded").
    *   **Drill-Down on Errors:** If any rows failed to transform, Thom should be able to click to see those specific rows and the error messages associated with them.
    *   **"What-If" Analysis:** A great feature would be the ability to make a small change to the mapping (e.g., change a transformation rule) and see a preview of how it would affect the results without having to re-run the entire ingestion.

**D. Handling a superseded delivery:**
*   **Side-by-Side Comparison:** The UI should present a clear, side-by-side comparison of the old and new deliveries, highlighting not just the rows that changed, but also providing a summary of the changes (e.g., "15 rows added, 5 rows removed, 23 rows updated").
*   **Impact Analysis:** Before confirming the replacement, the system should provide a brief impact analysis, such as "This will affect 3 dashboards and change the Q3 total by +€50,000. Proceed?"

#### Answers to Open Questions

1.  **Web UI vs. CLI/API:** This must be a **Web UI**. The workflow is highly visual and interactive (diffs, previews, dashboards). A CLI/API could be a secondary tool for power users or automation, but the primary interface must be a web application.
2.  **Client Self-Service:** **Not for MVP.** The role of Thom is that of a trusted expert. In the future, a simplified version of the mapping UI could be exposed to clients for self-service, but this adds significant complexity (permissions, simplified language, etc.). For now, keep the power with the expert user.
3.  **SLA:** This is a business process question, but the system can support it. The UI should have a dashboard showing all files currently in `AWAITING_MAPPING_REVIEW` and how long they've been there, with visual cues (e.g., turning red after 24 hours).
4.  **Rejection:** Mappings should not be "rejected" in a destructive way. Instead, a file that cannot be mapped should be moved to a `QUARANTINED` state with a reason (e.g., "Source file is corrupt beyond repair," "Data is for the wrong client"). This preserves the audit trail.
5.  **Mobile View:** **No.** This is a complex, data-dense task that requires a desktop-sized screen. A mobile view would be a poor user experience and is not necessary for this workflow.

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
