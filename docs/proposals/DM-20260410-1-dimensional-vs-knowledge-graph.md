# Proposal: Dimensional Model vs Knowledge Graph — Which Layer Does What

- **ID:** DM-20260410-1
- **Topic:** Canonical Data Model Architecture
- **Author:** Harry (design discussion)
- **Status:** `PROPOSED`
- **Relates to:** [CS-20260410-1](CS-20260410-1-canonical-schema.md), Decision 1 and Decision 10 in PART2_INFRASTRUCTURE_DECISIONS.md

---

## Background

The current architecture (Decision 1) commits DataPraat to a **dimensional model** for the canonical store. This proposal documents a design discussion that challenges whether a dimensional model alone is sufficient, or whether a **knowledge graph** layer is needed alongside it — and if so, what each layer should own.

---

## The Core Distinction

### Dimensional Model
Built for analytics on measurable business events. Organizes data into:
- **Fact tables** — events/measurements (invoices, care trajectories, budget lines)
- **Dimension tables** — business context (entity, time, category, source)

Usually arranged as a star schema. Optimized for aggregate queries, BI dashboards, and period-over-period analysis.

> *"What happened, how much, when, by product/customer/region?"*

### Knowledge Graph
Built for representing entities, their relationships, and meaning. Nodes are things; edges are labeled relationships. Enriched with semantics so data can be interpreted in context.

> *"What is connected to what, how, and why does that relationship matter?"*

---

## What Each Is Good At

| Capability | Dimensional Model | Knowledge Graph |
| --- | --- | --- |
| BI dashboards and KPI reporting | ✓ Strong | — |
| Period-over-period analysis | ✓ Strong | — |
| Slice-and-dice by known business axes | ✓ Strong | — |
| Finance, operations, standard reporting | ✓ Strong | — |
| Entity resolution | — | ✓ Strong |
| Metadata and lineage | Partial | ✓ Strong |
| Many-to-many, highly connected domains | Difficult | ✓ Strong |
| Semantic search and discovery | — | ✓ Strong |
| Path-based / traversal queries | Difficult | ✓ Strong |
| Integrating heterogeneous sources | Requires ETL | ✓ More flexible |
| Cross-domain relationship reasoning | — | ✓ Strong |

---

## The Enterprise-Scale Implication

At scale, these two models solve different classes of problem and typically **complement each other** rather than compete.

A strong enterprise architecture looks like:

```
Dimensional model  →  KPI reporting, BI, finance, operations, dashboards
Knowledge graph    →  metadata, lineage, semantic integration, entity
                      resolution, relationship-centric queries, RAG/search
```

The warehouse tells you *what happened*. The graph helps explain *what it means and what it touches*.

### Query Pattern Difference

A dimensional model excels when users know the cuts they want upfront: by month, by client, by category. These are predictable aggregate queries.

A knowledge graph shines when the question is **path-based or exploratory**:
- Which source systems indirectly feed this dashboard number?
- How is this KPI connected to upstream datasets and their owners?
- Which municipalities are two hops from this care trajectory type?
- What datasets depend on this mapping version?

That kind of traversal is unnatural in a warehouse schema and natural in a graph.

### Governance Difference

| Concern | Dimensional Model | Knowledge Graph |
| --- | --- | --- |
| Core governance artifact | Metric definitions, conformed dimensions | Ontology / schema design |
| Key challenge | Grain of fact tables, SCD handling | Entity identity, relationship semantics |
| Versioning | Values and structure | *Meaning*, not just values |
| Ownership | Analytics / data warehouse team | Cross-domain — data stewardship + architecture |

---

## Implications for DataPraat Specifically

DataPraat is unusual: it needs **both** in the same system.

The **canonical store** (facts + dimensions) already maps cleanly to a dimensional model:
- Fact families: `fact_financial_transaction`, `fact_service_event`, `fact_period_snapshot`
- Dimensions: entity, time, category, source file, mapping version
- This is what powers Part 3's aggregate queries and norm comparisons

The **semantic store** — currently defined as "PostgreSQL JSONB for relationships, mappings, context" — is doing knowledge graph work, just without a proper graph model:
- Which column in source file X maps to which canonical concept?
- Which mapping versions are compatible with which source fingerprints?
- Which entities are related (municipality → provider → care type → trajectory)?
- What is the lineage chain from a dashboard number back through operations to source rows?

These are **graph traversal problems**. JSONB in PostgreSQL can store this data but cannot traverse it efficiently or semantically.

### The Open Question

Should the semantic store be:

**Option A: Stay PostgreSQL JSONB**
- Simpler operationally (one database)
- Sufficient for shallow lookups (one-hop: "which mapping applies to this file?")
- Breaks down for multi-hop traversal and semantic queries
- Part 3's "explain this number's full context" becomes expensive joined SQL

**Option B: Introduce a graph layer (e.g. Apache AGE on Postgres, or Neo4j)**
- Native traversal — lineage chains, relationship paths, entity graphs are fast and natural
- Semantic layer becomes queryable by structure, not just by value
- Complexity cost: another technology, another operational concern
- Apache AGE keeps it inside Postgres (same connection string), reducing ops burden

**Option C: Hybrid — graph for lineage and semantics, relational for mappings**
- Graph owns: entity relationships, lineage chains, dependency graphs
- Relational owns: mapping registry, operation log, norm ledger
- Each tool does what it's best at
- Most complex to operate but most architecturally honest

---

## Recommendation for Discussion

The current design (Decision 1 + Decision 10) implicitly uses a dimensional model for the canonical store and PostgreSQL JSONB as a poor-man's graph for the semantic store.

This is probably **correct for MVP** — the operational simplicity of staying on PostgreSQL is real and valuable. JSONB handles one-hop lookups fine, and Part 3's first version won't need deep graph traversal.

However, the architecture should **explicitly acknowledge** that the semantic store is doing graph work, design it with that in mind (avoid patterns that make migration hard later), and plan for a graph layer when Part 3's "explain this number" use case demands multi-hop lineage traversal.

The practical signal for when to introduce a graph layer:
> When Part 3 needs to answer "show me the full context chain for this number" and the query requires more than 2–3 SQL joins to produce a readable answer.

---

## How This Affects PART2_INFRASTRUCTURE_DECISIONS.md

1. **Decision 1** should note that the dimensional model handles the *analytical* layer, and acknowledge that the semantic store is structurally a graph — even if implemented as relational initially.

2. **Decision 10** (tech stack) should explicitly position the semantic store as "relational now, graph-ready later" rather than treating PostgreSQL JSONB as the permanent answer.

3. **Proposal CS-20260410-1** (canonical schema) is unaffected — the fact/dimension structure is correct regardless of what the semantic layer looks like.

4. **Proposal LG-20260410-1** (operation log / lineage) is directly affected — the evidence retrieval path is a graph traversal problem. The operation log schema should be designed so it can be projected into a graph if needed.

---

## Discussion

### Gemini — 2026-04-12

This is an excellent, forward-looking proposal. The recommendation to start with a relational model while designing for a future graph migration is the right balance of pragmatism and strategic thinking. Here are some concrete suggestions for how to be "graph-ready" from day one.

1.  **Adopt a "Nodes and Edges" Table Structure:** Even within PostgreSQL, we can structure the semantic store as if it were a graph. This means designing tables to represent nodes and edges explicitly.
    *   **`nodes` table:** A central table for all unique entities. Each node has a unique ID, a `node_type` (e.g., `municipality`, `source_file`, `mapping_version`, `canonical_fact`), and a `properties` JSONB column.
    *   **`edges` table:** A table defining the relationships between nodes. Each row contains `source_node_id`, `target_node_id`, and an `edge_label` (e.g., `HAS_MAPPING`, `PRODUCED_BY`, `CONTAINS_DATA_FROM`).
    *   **Benefit:** This structure makes the eventual migration to a native graph database (like Neo4j or Apache AGE) a straightforward data export/import process. It also allows us to write graph-like traversal queries in SQL using Common Table Expressions (CTEs), which can handle multi-hop queries better than standard joins.

2.  **Use Globally Unique IDs (GUIDs) for Nodes:** Instead of relying on serial integers as primary keys for entities, use GUIDs (or UUIDs).
    *   **Benefit:** This ensures that an entity's ID is unique across the entire system, not just within its own table. When you merge data from different tables into a graph, you won't have ID collisions. This is a small change that makes future data integration vastly simpler.

3.  **Materialize Lineage Paths:** For the most common and critical traversal query—the "evidence retrieval path" from [LG-20260410-1](LG-20260410-1-operation-log.md)—we can pre-calculate and store the full path.
    *   **Suggestion:** When an operation is logged, a background process can trace the full lineage path and store it in a dedicated `lineage_paths` table, perhaps as a materialized path string (e.g., `fact/123 -> op/456 -> source/789`).
    *   **Benefit:** This de-normalizes the data for read performance. Instead of a complex, multi-hop query at read time, you perform a simple lookup. This is a classic trade-off that prioritizes the performance of the most critical user-facing query.

4.  **Define a Core Ontology Early:** Even if we don't have a full graph database, we can define the "ontology"—the allowed `node_types` and `edge_labels`.
    *   **Suggestion:** Store these in a dedicated `ontology` table and use foreign key constraints to ensure that only valid labels are used in the `nodes` and `edges` tables.
    *   **Benefit:** This brings discipline to the model from the start and prevents the semantic layer from becoming a chaotic collection of ad-hoc relationships.

By adopting these patterns, we are not just "graph-ready"; we are effectively building a graph within PostgreSQL from day one. This minimizes the initial operational complexity while maximizing our readiness for a future transition to a native graph database when the need arises.

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
