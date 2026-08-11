# DECISIONS.md

Assumptions, ambiguities, contradictions, and trade-offs — everything I found and what I did about it.

---

## Part 1 — Pipeline

### Assumptions

- Coordinate origin: bottom-left, x→right, y→up (per spec).
- Density: 2500 kg/m³, units: mm (per spec).
- Quantities use raw source dimensions, not R8-rounded values.
- Only `geometry_valid` openings contribute to net area.

---

### Seeded Issues Found

**WP-104 — Dimensions in metres.**
Values like `width=3.6` are clearly metres. I infer metres when width or height < 100 mm (no real panel is that small) and scale ×1000. Flagged as R1 warning with full provenance. Risk: a sub-100 mm panel would be misclassified — documented, not hidden.

**WP-102 — Duplicate ID.**
Two different panels share `"WP-102"`. I rename the second to `WP-102-DUP4` and flag both with R2 errors. Choosing one over the other would require authority I don't have.

**WP-107 — String height `"2600"`.**
Coerced to float, flagged as R1 warning. Discarding the panel for a type error alone would be disproportionate.

**WP-106 — Missing thickness.**
Status → `rejected`. Per R5, never guess a value. No quantities produced.

**WP-103 — Overlapping openings + embed inside opening.**
O1 and O2 overlap by 300×700 mm. Embed E1 sits inside both. Net area uses the *union* of openings (not the sum) to avoid double-counting. E1 gets two R6 defects — one per containing opening. This is the "where two rules interact badly" the spec warns about.

**WP-107 — Opening at y = −50.**
Bottom edge below the panel. Marked `geometry_valid=False`, excluded from net area. Including an out-of-bounds opening would produce meaningless geometry.

**WP-102 — Opening extends past panel edge.**
Right edge = 3200 mm > panel width 3000 mm. Same treatment: R3 error, excluded from deduction.

**WP-108 — Clearance boundary: exactly 100 mm vs 60 mm.**
O1's left clearance = exactly 100 mm → **compliant** (spec says "closer than 100 mm" is a violation). O2's top clearance = 60 mm → R4 violation.

**WP-110 — Grade B45 (not allowed).**
R7 error. Quantities still computed — R5 is the only rule that blocks computation. Also triggers R8: five dimensions don't round to 5 mm (width 3201→3200, opening x/y/w/h all off by 1–2 mm).

**R8 vs R9 tension.**
R8 wants rounded fabrication dims; R9 wants source-exact traceability. Solution: `normalized_panels.json` stores source values (R9), each panel's `fabrication` sub-object stores rounded values (R8), and any deviation generates an R8 defect (which also satisfies R9's "record every deviation" requirement).

**WP-109 — Non-transportable.**
Weight = 24,194 kg (exceeds 12,000 kg limit). Height 3,500 mm is within 3,600 mm limit. Weight is the binding constraint.

---

### What I didn't do (Part 1)

- No geometry repair (invalid openings excluded, not clipped).
- No duplicate resolution (both WP-102 panels kept — choosing requires engineering authority).
- No separate fabrication drawing output.

---

## Part 2 — Agent

### Key Design Choices

**Hand-rolled state machine** instead of LangGraph. Every node is a Python method, every transition is visible. ~250 lines, zero framework dependencies. Easier to debug and walk through in a defense call.

**Markdown-aware chunking.** Split KB documents by headers. With only 14 chunks total, the 1500-token budget is the real constraint, not retrieval precision.

**tiktoken for context budget.** Exact token counting with `cl100k_base` encoding. The 1500-token limit is asserted in `DocumentStore.search()` before any LLM call.

**Durable memory ≠ chat history.** `SessionMemory` saves decisions to `session_memory.json` as key-value pairs. Injected into every prompt preamble. Turn 3 correctly recalls the UNION decision from Turn 1 even though Turn 1's raw text is gone from the context window.

**CachedLLM for offline grading.** Responses saved to `llm_cache.json` keyed by exact prompt. Graders get identical behaviour without API keys. Cache misses raise explicit errors — never silent fallbacks.

**Six tools** expose Part 1 as callable functions. The LLM never does arithmetic — it orchestrates tools that do. `check_all_clearances` was added specifically so the agent can answer "which panels violate the rule?" without needing to know panel IDs upfront.

**Conversation history for anaphora.** Q2 ("And for WP-109?") references Q1's topic. A minimal history (last 3 question texts) is injected so the LLM can resolve pronouns without blowing the token budget.

---

### Ambiguities Found (Part 2)

**Decoy document `10_travel_policy.md`.** Contains "clearance," "perimeter," "transport," "weight" — all keyword matches for engineering queries, but it's about office travel policy. No special filtering needed; the token budget and LLM judgment handle it.

**Rev A vs Rev B both retrieved.** FAISS returns both revisions. The ANSWER prompt enforces precedence; the VERIFY node catches superseded citations. This loop fired on Q1 — caught a Rev A citation and corrected it.

**Net area convention not standardized.** The glossary explicitly says this isn't decided project-wide. The `quantities` tool accepts `union_overlapping` as a parameter. The multi-turn session demonstrates how a user sets this via a project decision, and the agent honours it through memory.

---

### What I didn't do (Part 2)

- No BM25 hybrid retrieval (pure semantic search is sufficient for 14 chunks).
- Tool calls extracted via regex, not structured output parsing.
- No adversarial retrieval test cases committed (would need cache regeneration).

### What I'd do with one more day

- Add a document router that pre-filters by status (ACTIVE/SUPERSEDED/ARCHIVED) before semantic search.
- Implement BM25 hybrid retrieval for better keyword matching.
- Add 4+ custom eval cases including adversarial retrieval.
- Use OpenAI function calling instead of regex-based tool extraction.
- Add a `classify_panel` tool that directly returns perimeter/non-perimeter status.
