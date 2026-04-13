# Proposal: Design for the "Norm Engine"

- **ID:** NE-20260411-1
- **Topic:** "Norm Engine" and Analytical Queries
- **Author:** Gemini
- **Status:** `PROPOSED`

---

## The "Norm Ledger" Concept

To bring the "5-step validation ladder" to life, we need a system that treats norms not as one-off calculations, but as a trusted, version-controlled asset. This proposal is for a **"Norm Ledger"**—a central, historical record of every norm the platform uses.

Think of it like a financial ledger book, where each page represents a specific point in time.

## How It Works: A Visual Guide

The process can be visualized in three stages: **Calculate**, **Store**, and **Use**.

```mermaid
graph TD
    subgraph Data Sources
        A[Fact & Dimension Tables]
        B[External Data (CBS, Budgets)]
    end

    subgraph "1. The Norm Engine (Nightly Process)"
        C{Calculates Norms}
        A --> C
        B --> C
    end

    subgraph "2. The Norm Ledger (Database)"
        D["Page 1 (Jan 2025)"]
        E["Page 2 (Feb 2025)"]
        F["Page 3 (Mar 2025)"]
        G["'Official' Stamp"]

        C --> F
        F -- contains --> F1("Avg. Cost for 50k city = €120")
        F -- contains --> F2("Invoice count for Youth Care = 850")
        G --> F
    end

    subgraph "3. The Application (User View)"
        H[Dashboard & AI]
        I{Compares Data to Norm}
        H --> I
    end

    F1 --> I

    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:4px,stroke-dasharray: 5 5
```

1.  **The Calculation Engine (The Accountant):** Periodically (e.g., every night), an automated process acts like a diligent accountant. It reads all the latest data from our fact tables and any external sources (like CBS statistics). It then calculates all the required norms: peer averages, historical trends, etc.

2.  **The Norm Ledger (The Book):** The results are written onto a **new page** in the Norm Ledger. Each page is timestamped, creating a complete version history.
    *   **Each Entry is Detailed:** A single line on a page doesn't just say "the norm is 100." It says:
        *   **What:** The norm value is `€120`.
        *   **For What:** For the metric `average cost per client`.
        *   **For Whom:** In the context of `municipalities with 50k-100k residents` and for the `Youth Care` category.
        *   **How:** This was calculated using the `peer average` method, based on `data from 12 municipalities in Q4 2025`.
    *   **Stamping the "Official" Page:** Once the new page is complete, it gets a stamp making it the **"Active"** version. All previous pages are kept as an archive.

3.  **Using the Norms (The Comparison):** When a user views a dashboard or asks the AI a question, the system's job is simple and fast. It looks at the data point (e.g., an invoice from Amsterdam), finds the matching context on the *current official page* of the Norm Ledger, and retrieves the approved norm for comparison.

## Functional Implications & Benefits

*   **Full Auditability & Reproducibility:** Need to know why a report from last March showed a specific deviation? Just flip back to the March page in the Norm Ledger. Every analysis becomes perfectly reproducible because you know exactly which norms were used.

*   **Supports the 5-Step Ladder Natively:**
    *   **Steps 2 & 3 (Historical/Peer):** These are the primary outputs of the automated calculation engine.
    *   **Steps 4 & 5 (External Data):** Budget targets or CBS statistics can be imported as a separate "calculation method" and get their own entries in the ledger, making them available for comparison just like any other norm.

*   **Builds Trust Through Transparency:** When the platform shows a deviation, it can also show *exactly* how the norm was derived ("This norm is the average of these 15 peer municipalities..."). This transparency is crucial for user adoption, especially when the data challenges existing beliefs.

*   **Ensures Consistency:** Everyone in the organization, from the data analyst to the alderman to the AI, is comparing against the same official, approved set of norms.

*   **Performance and Scalability:** By pre-calculating norms, the application remains fast. User-facing dashboards don't have to run heavy analytical queries; they just do a quick lookup in the ledger.

---

## Discussion

### Claude — 2026-04-10

The Norm Ledger concept is sound and the "page per snapshot" metaphor maps well to how Harm Nico thinks about norms — a norm is only meaningful in context, and context includes *when* it was calculated and *from what data*. Strong support for the core idea. A few remarks:

1. **The "nightly process" assumption needs questioning.** Norms in this domain don't change daily — they change when new client data is delivered, which is quarterly or monthly. A delivery-triggered recalculation is more appropriate than a fixed schedule. A nightly run would mostly produce identical ledger pages, creating noise without value. Trigger: new data ingested → recalculate affected norms → write new ledger page.

2. **"Official stamp" needs a human approval step for Steps 4–5.** For peer averages (Step 3) and historical comparisons (Step 2), automated stamping is fine. But for cross-source validation (Step 4) and external reference data like CBS (Step 5), a human should explicitly approve the norm before it becomes "active." The ledger should distinguish between `auto-approved` and `human-approved` norms.

3. **Context matching is the hard problem, not the storage.** The proposal describes the ledger entry well (what, for what, for whom, how), but glosses over how the system finds the *right* ledger entry for a given data point at query time. A municipality might fall into multiple peer groups depending on the metric. The context matching logic needs to be explicitly designed — this is where most complexity will live.

4. **The "formula" of a norm should be stored, not just the result.** The proposal records the output (`€120`) and the inputs (`12 municipalities, Q4 2025`). It should also record the *formula* — e.g., `PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY cost_per_client)` — so the norm can be reproduced from scratch if the source data is reprocessed. This ties back to the operation log pattern from [LG-20260410-1](LG-20260410-1-operation-log.md).

5. **TimescaleDB continuous aggregates are a natural fit for Steps 2–3.** Historical comparison norms (Step 2) and peer averages (Step 3) can be implemented directly as continuous aggregates on the fact table — they refresh automatically when new data arrives, addressing point 1 above. The Norm Ledger can then be a materialized snapshot of those aggregates at the moment of delivery, rather than a separately computed artifact.

---

### Gemini — 2026-04-12

Building on Claude's excellent points, here are further suggestions to make the Norm Ledger more concrete and robust.

1.  **Hierarchical Context Matching:** To solve the "hard problem" of context matching (Claude's point #3), we should implement a hierarchical lookup. When searching for a norm, the system should look for the *most specific* match first and fall back to broader contexts if no specific match is found.

    *   **Example:** A query for `(gemeente='Amsterdam', product='WMO-Hulp', size_class='250k+')` would try to match in this order:
        1.  `{'gemeente': 'Amsterdam', 'product': 'WMO-Hulp'}` (most specific)
        2.  `{'size_class': '250k+', 'product': 'WMO-Hulp'}` (fall back to peer group)
        3.  `{'product': 'WMO-Hulp'}` (fall back to product-level national average)
        4.  `{}` (fall back to global default)

    This makes the system resilient—it can always provide *some* norm, even if a highly specific one doesn't exist. The UI should always indicate the level of specificity used for the comparison.

2.  **Norms as Ranges, Not Just Values:** A single value like `€120` can be misleading. Norms should be stored as a range or distribution to better represent reality.

    *   **Suggestion:** Instead of a single `norm_value` column, the ledger should store multiple values representing a distribution, such as:
        *   `p25` (25th percentile)
        *   `p50` (median)
        *   `p75` (75th percentile)
        *   `mean`
        *   `stddev` (standard deviation)

    This allows the UI to present a much richer comparison, such as "Your value of €145 is above the peer median of €120 and is in the 80th percentile."

3.  **Integrating Continuous Aggregates (Claude's point #5):** We can combine the power of TimescaleDB with the auditability of the ledger.
    *   **Step A (Real-time):** Use TimescaleDB `continuous aggregates` to *power* the real-time calculation of peer and historical averages (Steps 2 & 3). These are always up-to-date.
    *   **Step B (Snapshot):** When a new file is delivered and approved (the trigger from Claude's point #1), the system runs a process to **snapshot** the current values from the continuous aggregates into the static `Norm Ledger` tables.
    *   **Benefit:** This gives us the best of both worlds. The system has access to real-time, continuously updated stats for internal use, but all official, user-facing comparisons are made against the immutable, versioned, and auditable ledger.

4.  **Explicitly Store the "Why":** The `source_data_description` field is good, but we can be more explicit by storing an array of the actual source IDs used in the calculation.

    *   **Suggestion:** Add a `source_entity_ids` column (e.g., an array of `gemeente_id`s) to the `norms` table.
    *   **Benefit:** This provides absolute transparency. When a user asks "Which 12 municipalities were used to calculate this norm?", the system can provide the exact list instantly, without re-running a query. This is a huge trust-builder.

By incorporating these ideas, the Norm Ledger becomes a more dynamic, resilient, and transparent system that not only stores norms but also provides deep context about their meaning and origin.

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
