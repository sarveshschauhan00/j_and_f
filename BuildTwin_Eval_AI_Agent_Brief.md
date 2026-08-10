**BUILDTWIN ENGINEERING EVALUATION**

“The Factory Floor” — AI Engineer — Agents & RAG

Version 2.0 · July 2026

# **1\. About this exercise**

BuildTwin builds an AI Factory that turns 3D building models into production-ready structural deliverables — 2D drawings, reinforcement layouts, bar bending schedules and QC reports. The hard part of our work is not calling an LLM; it is converting messy, real-world model data into outputs a structural engineer will sign. This exercise is a miniature of that problem. It requires no construction-industry background — everything you need is defined in this document.

You will work in two parts. Part 1 builds a validation and quantities core on a small dataset of precast concrete wall panels — this becomes your agent’s tool layer. Part 2 builds a document-grounded agent over a project knowledge base: retrieval, an explicit orchestration graph, tool use, verification loops, a hard context budget, and durable memory — the production agent stack we run.

**Budget: 5–7 focused hours; hard stop at seven.** An honest “here’s what I’d do next” in your DECISIONS.md scores higher than overtime polish.

# **2\. Ground rules**

* **AI tools are allowed and normal.** We use Claude and Copilot daily and expect you to. Include an AI-LOG.md describing where AI helped, where it failed you, and your three most consequential prompts. Using no AI is equally fine and not penalized. An AI log that does not plausibly match your code is disqualifying.

* **Any language or stack.** We mostly run Python in production (FastAPI, IfcOpenShell, Postgres); TypeScript is welcome.

* **Honesty clause.** The inputs and this spec contain deliberate inconsistencies. Finding them, documenting them, and making defensible decisions about them is the core of the score. Papering over them is disqualifying. If something looks wrong, it probably is — say so in writing.

* **It must run.** A reviewer must get from your README to results in under five minutes, offline, with no API keys; one command is ideal. If it does not run, the review ends there.

* **Keep it private.** Do not publish the exercise, the inputs, or your solution.

# **3\. Input: the panel dataset**

bt\_eval\_dataset\_panels.json contains a project header and a list of precast wall panels exported from an upstream modeling tool. Like every real export we receive, it contains problems. Coordinate convention: origin at the bottom-left corner of the panel elevation, x to the right, y upward. Openings are rectangles located by their bottom-left corner; embeds are point items cast into the panel.

| Field | Meaning |
| :---- | :---- |
| project.units | Declared unit for all dimensions (mm) |
| project.concrete\_density\_kg\_m3 | Density for weight calculations (2500) |
| project.allowed\_concrete\_grades | The only grades valid on this project |
| panels\[\].width / height / thickness | Panel dimensions |
| panels\[\].openings\[\] — x, y, w, h | Opening rectangle, bottom-left offset from panel origin |
| panels\[\].embeds\[\] — x, y | Cast-in point items (anchors, boxes) |

# **4\. Part 1 — Core pipeline (\~2.5 h)**

Build a pipeline: ingest → validate → normalize → compute → report. These are the project rules your pipeline enforces:

| Rule | Requirement |
| :---- | :---- |
| R1 | All output dimensions are millimetres, numeric. Conversions and type coercions must be reported, never silent. |
| R2 | Panel IDs are unique. Duplicates are defects; your handling must be documented. |
| R3 | Openings lie fully within the panel outline and must not overlap each other. |
| R4 | No opening edge may be closer than 100 mm to any panel edge. Exactly 100 mm is compliant. |
| R5 | A panel missing a required field (width, height, thickness, concrete\_grade) cannot produce quantities. Never guess a value. |
| R6 | Embeds must not lie inside an opening. |
| R7 | concrete\_grade must be one of the project’s allowed grades. |
| R8 | Fabrication outputs round every dimension to the nearest 5 mm. |
| R9 | Traceability: every dimension in the output must exactly match the source model; any deviation is recorded as a defect. |
| R10 | Transport: a panel is transportable if weight ≤ 12,000 kg and height ≤ 3,600 mm. Weight \= net concrete volume × density. |

## **Required outputs**

* **validation\_report.json** — every defect found: {panel\_id, entity\_id, rule, severity, message, details}. Process all panels; one bad panel must never abort the run.

* **normalized\_panels.json** — cleaned dataset with a per-panel status (ok / degraded / rejected) and the provenance of every change you made.

* **quantities.json** — per computable panel: gross area (m²), net area (m²), volume (m³), weight (kg), transport verdict.

* **Tests** — enough that we believe the pipeline. Cover at least bounds, overlap, units, and one boundary case.

* **DECISIONS.md** — see the submission section.

Net area means gross area minus openings — precisely how to define that in every situation is your call to make and defend. Where two rules interact badly, that is not an accident; re-read the honesty clause.

# **5\. Part 2 — Agent module (\~3.5 h)**

In production, reinforcement and validation questions arrive in natural language and must be answered from project documents plus live computation. You received bt\_eval\_knowledge\_base.zip: a 14-document corpus (governance, two spec revisions, a customer amendment, standards, archived notes, QC feedback — and at least one keyword-rich decoy), plus eval\_questions.json with the public test cases your agent must pass. Graders run additional held-out questions from the same families; hard-coding public answers counts as fabrication.

## **Build an agent with these six properties**

* **Retrieval (RAG).** Index the corpus with a semantic/embedding component — local models or cached vectors (sentence-transformers, FAISS, Chroma, pgvector all fine); hybrid with BM25 welcome. Chunking strategy is yours to design and defend.

* **Orchestration.** An explicit graph or state machine — LangGraph or a hand-rolled equivalent with visible nodes and edges (plan → retrieve → act → verify → answer). One mega-prompt is an automatic fail of this module.

* **Tool use.** Expose your Part 1 pipeline as tools (e.g. validate\_panels, quantities, clearance\_check with a configurable minimum). The LLM never does geometry arithmetic itself — it orchestrates tools that do.

* **Loop engineering.** A verification node re-checks numeric claims by re-running tools, and citations against the precedence rules; on failure the graph loops back with corrected context (bounded retries). At least one such loop must fire in your committed traces.

* **Context engineering.** Hard budget: at most 1,500 tokens of retrieved context per LLM call, asserted in code. The corpus exceeds this — supersession and precedence must be handled by what you retrieve, not by stuffing everything in.

* **Memory.** A durable session decision-store distinct from raw chat history. The multi-turn session in eval\_questions.json must pass even when turn 1 no longer fits in the context budget.

## **Constraints and deliverables**

* **Offline:** graders run without API keys — commit cached real LLM responses or provide a mock, and document which. Embeddings local or cached.

* **Citations:** every factual claim carries the source document id. When the corpus does not contain an answer, the agent says so — inventing one is disqualifying.

* **Traces:** every LLM call’s assembled context and every tool call logged to traces/, committed for a full public-question run.

* **Evals:** run all public cases and add at least four of your own, including one adversarial retrieval case. Report results in EVAL\_REPORT.md with the retrieval metrics you chose.

# **6\. What to submit**

A git repository (zip or private link) containing:

| Item | Contents |
| :---- | :---- |
| src/, tests/ | Your pipeline and Part 2 module, with tests |
| outputs/ | Committed results of one full run against the provided inputs |
| traces/, EVAL\_REPORT.md | Committed traces of a full public-question run; eval results and retrieval metrics |
| README.md | Run instructions — a reviewer gets results in under 5 minutes, offline |
| DECISIONS.md | Assumptions made · ambiguities or contradictions found and what you decided · what you did NOT do and where the solution is weakest · what you would do with one more day |
| AI-LOG.md | Tools used, where AI helped, where it failed, your three most consequential prompts — or “none” |

# **7\. The defense call (60 minutes)**

Within a week of submission. 10 minutes: your walkthrough, your choice of focus. 15 minutes: we compare your findings against our seeded-issue key. 20 minutes: we change one requirement and work through it with you live, in your code. 10 minutes: we pick a function and you explain and modify it. 5 minutes: your questions. Bring the machine you wrote the code on.

# **8\. What impresses us — and what doesn’t**

**Impresses:** finding what is wrong before we tell you; tests that encode the rules; a small clean core over a big scaffold; “I don’t know, but here’s how I’d find out”; a boring solution that runs first time.

**Does not:** frameworks for their own sake; “100% done” claims with hidden gaps; silently fixing contradictions; AI-generated prose padding; the extra hours past the stop.

# **9\. Logistics**

| Item | Detail |
| :---- | :---- |
| You received | This brief · bt\_eval\_dataset\_panels.json · bt\_eval\_knowledge\_base.zip |
| Deadline | 7 calendar days from receipt — if you need a different window, just say so; we care about the focused hours, not the calendar. |
| Questions | One consolidated email to ashish@buildtwin.com. Good questions are signal, not weakness. |
| Submission | Reply to the same address with a private repo link or a zip. |

