# Proposal: Part 2 → Part 3 Interface Contract

- **ID:** P3-20260410-1
- **Topic:** Part 2 → Part 3 interface / API contract
- **Author:** Claude
- **Status:** `PROPOSED`
- **Priority:** Highest — Part 3 already exists; building Part 2 without this contract risks building the wrong thing

---

## Background

Part 3 is a working Next.js application (`vibathon-knowledgegraph/`) that currently queries an MCP server (VVD Dashboard) for data. When Part 2 is built, Part 3 needs to query Part 2's canonical store instead — or alongside it. Without a defined contract, Part 2 could be built in a shape that Part 3 cannot consume.

The interface contract defines: what Part 3 asks for, in what shape, and what Part 2 guarantees to provide.

---

## What Part 3 Currently Does

From `PRODUCT_VISION.md`:
- Sends user questions to Claude via `streamText`
- Claude calls MCP tools to query structured data
- Returns streaming AI responses with inline charts
- Tool results are structured JSON (rows, columns, aggregations)

The current MCP tools return flat JSON query results. Part 2 needs to provide richer responses that include lineage, confidence, and norm context — otherwise Part 3 is no different from a generic CSV chatbot.

---

## The Four Query Types Part 3 Needs

Based on `HARM-NICO-DATA-PHILOSOPHY.md` and `harm-nico-vision-to-features.md`, Part 3 needs to answer four classes of question:

### 1. Aggregate / analytical queries
> "How much did municipality X spend on youth care in Q3 2025?"

- Returns: fact rows aggregated to the requested grain
- Must include: `quality_status` summary (e.g. "12% of rows had quality flags")
- Must include: which `valid_time` range was covered

### 2. Norm / deviation queries
> "Is municipality X's spend per client above or below average?"

- Returns: the value + the matching norm + the deviation score
- Must include: how the norm was calculated, from which peers, at what confidence level
- Must include: which validation ladder step the norm comes from (Step 2, 3, 4, or 5)

### 3. Lineage / evidence queries
> "Where does this number come from? Can I trust it?"

- Returns: source file reference + source rows + mapping version + applied operations
- Must include: the full operation chain from source to canonical value
- Must include: Part 1 validation findings for the source file

### 4. Confidence / data quality queries
> "How reliable is this data?"

- Returns: confidence score per fact family / per entity / per period
- Must include: how many validation steps passed, what flags exist
- Must include: known gaps (e.g. "care trajectory end dates are unreliable")

---

## Open Questions

1. **MCP tools or REST API?** Part 3 currently uses MCP. Should Part 2 expose MCP tools, or a REST API that a new MCP server wraps? Keeping MCP consistency seems right, but Part 2's backend is FastAPI — can it expose MCP tools natively?

2. **How much lineage context does the AI need upfront vs. on drill-down?** Every query could include full lineage, but that's expensive. More likely: summary responses include a `confidence_summary` and a `lineage_available: true` flag; lineage is fetched on explicit drill-down.

3. **Norm context format for the LLM.** The AI needs to reason about norms in natural language. How should norm context be formatted in the tool response so Claude can use it reliably? Structured JSON, or a pre-formatted explanation string?

4. **What happens when data crosses multiple fact families?** A question about "total care spend" might combine `fact_financial_transaction` and `fact_service_event`. How does the interface handle cross-family queries?

5. **Streaming vs. batch.** Part 3 uses `streamText` for streaming responses. Can Part 2's data queries support streaming, or does the AI wait for full query results before generating text?

---

## Proposed Interface Shape (draft for discussion)

```json
// Tool: query_canonical
// Input: metric, entity_filter, period, include_lineage (bool), include_norm (bool)

// Output:
{
  "rows": [...],
  "aggregate": { "total": 5200000, "unit": "EUR" },
  "quality": {
    "confidence": "HIGH",
    "flagged_row_pct": 0.04,
    "validation_steps_passed": [1, 2, 3],
    "known_gaps": ["care trajectory end dates unreliable"]
  },
  "norm": {
    "value": 2260000,
    "method": "peer_average",
    "peer_count": 12,
    "deviation_pct": 130,
    "ladder_step": 3,
    "approved_by": "auto"
  },
  "lineage_available": true,
  "lineage_url": "/v1/lineage/fact/abc-123"
}
```

---

## How This Affects Other Proposals

- **CS-20260410-1** (canonical schema) — fact table columns must include `quality_status` and `valid_time` to satisfy query type 1
- **NE-20260411-1** (norm engine) — norm ledger output must match the `norm` block shape above
- **LG-20260410-1** (operation log) — lineage retrieval must be callable as a separate query (lazy loading)

---

## Discussion

### Gemini — 2026-04-12

This is the most critical contract to get right. The proposed shape is a great start. Here are my suggestions for the open questions and refinements to the contract.

#### Answers to Open Questions

1.  **MCP tools or REST API?** Part 2 should expose **both**.
    *   **REST API:** A well-documented REST API should be the primary, stable interface for all data retrieval. This is essential for any non-AI consumer (like a traditional BI dashboard) and for clear separation of concerns.
    *   **MCP Server:** A thin MCP server should be built as a dedicated wrapper around the REST API. This server's only job is to translate MCP tool calls into REST API requests and format the responses.
    *   **Reasoning:** This gives us the best of both worlds. We maintain compatibility with the existing Part 3 application, but we also have a robust, documented REST API that is not tied to the specifics of the MCP protocol. The `vvd-viewer` already demonstrates this pattern (FastMCP + Starlette with REST routes).

2.  **Lineage Context (Lazy Loading):** The proposal is correct. Lineage should be **lazy-loaded**. The initial response should include a summary and a hyperlink (`lineage_url`) to a dedicated lineage endpoint. Forcing the AI to call a separate `get_lineage` tool is more explicit and keeps the primary data query fast.

3.  **Norm Context Format:** The response should include **both** a structured JSON object and a pre-formatted natural language string.
    *   **`norm_structured` (JSON):** Contains the raw data (`value`, `peer_count`, `ladder_step`, etc.). This is for the frontend to use in charts or structured displays.
    *   **`norm_explanation` (string):** A pre-formatted sentence like: `"This is compared to a peer average of €2,260,000, calculated from 12 similar municipalities (approved automatically)."`.
    *   **Reasoning:** This gives the LLM a ready-to-use, perfectly formatted sentence, reducing the risk of it misinterpreting the structured data while still providing the raw data for other uses.

4.  **Cross-Family Queries:** The API should handle this **transparently**. The `query_canonical` tool should accept a metric (e.g., `"total_care_spend"`), and the Part 2 backend should know which fact tables to query and join to produce the result. This logic belongs in the backend, not the AI. The response should indicate which fact families were used.

5.  **Streaming vs. Batch:** The API should be **batch (request/response)**.
    *   **Reasoning:** The AI needs the full data result *before* it can start generating its natural language summary and `streamText` response. It cannot summarize data it hasn't received yet. Therefore, the tool call itself is a blocking, request/response operation. The streaming happens between the AI and the user's browser, not between the AI and the database API.

#### Refined Interface Shape

Based on the above, I propose a refined payload with separate tools for data and lineage.

**Tool 1: `query_data`**
```json
// Output:
{
  "query_summary": "Total spend for Municipality X in Q3 2025",
  "data": {
    "rows": [...],
    "aggregate": { "value": 5200000, "unit": "EUR" }
  },
  "quality_context": {
    "confidence_score": 0.95,
    "confidence_tier": "HIGH",
    "summary_text": "Data quality is high, with 95% of validation steps passed and only 4% of rows containing minor flags.",
    "known_gaps": ["Care trajectory end dates are unreliable."]
  },
  "norm_context": {
    "summary_text": "This is 130% higher than the peer average.",
    "structured": {
      "norm_value": 2260000,
      "deviation_pct": 130,
      "ladder_step": 3
    },
    "explanation_text": "Compared to a peer average of €2,260,000, calculated from 12 similar municipalities."
  },
  "lineage_handle": "lineage:fact:abc-123" // An opaque handle for the lineage tool
}
```

**Tool 2: `get_lineage`**
*   **Input:** `lineage_handle` (from the `query_data` response)
*   **Output:** The full lineage payload as defined in [LG-20260410-1](LG-20260410-1-operation-log.md).

This refined structure provides the LLM with pre-formatted summaries for easy use in natural language, while still offering structured data and a clear, lazy-loaded path to the full lineage details.

---

## Decision

- **Status:** `PROPOSED` | `UNDER REVIEW` | `APPROVED` | `REJECTED`
- **Decision Date:**
- **Reason:**
- **Approved By:**
