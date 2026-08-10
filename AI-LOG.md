# AI-LOG.md — BuildTwin Eval Part 1

## Tools used

| Tool | Where |
|------|-------|
| Claude Sonnet 4.6 (via Antigravity IDE) | Architecture, code generation, test writing, DECISIONS.md |

---

## Where AI helped

1. **Architecture planning** — Quickly laid out the five-stage pipeline
   (ingest → normalize → validate → compute → report) and identified the clean
   module boundaries before a line of code was written.

2. **Defect discovery** — Analysing the dataset manually for seeded issues:
   detected the metre-scale WP-104, the duplicate WP-102, the string height in
   WP-107, the overlapping openings in WP-103, the embed-inside-opening case,
   WP-108's exact-100 mm boundary, and WP-109's weight calculation.

3. **Geometry code** — `union_area_rectangles` (coordinate-compression sweep)
   and `rects_overlap` (strict inequality) were generated cleanly with correct
   edge-case handling on the first pass.

4. **Test coverage** — Generating 82 parametrised tests against known-good
   dataset values (e.g. WP-109 weight = 24 193.75 kg, WP-103 union area =
   1 320 000 mm²) meant no manual arithmetic errors.

5. **DECISIONS.md prose** — Structuring 11 decision entries with explicit
   rationale, risk statements, and "what I'd do with more time" was faster with
   AI drafting.

---

## Where AI was unhelpful or required correction

1. **R8 vs R9 tension** — The AI initially conflated the two rules and
   proposed storing only rounded values. I had to redirect it to keep source
   values and add a separate `fabrication` sub-object.

2. **Metre detection heuristic** — The AI suggested using `isinstance(x, float)`
   to detect metres; this would have missed integer metre values. Corrected to a
   threshold check (`< 100`).

3. **Embed boundary condition for R6** — First draft used `<=` (inclusive) in
   `rect_contains_point`, making on-edge embeds appear inside the opening.
   The spec says "inside" means strictly interior. Corrected to `<`.

4. **Net area for invalid openings** — First draft included geometry_invalid
   openings in the net area deduction. Had to add the `geometry_valid` flag and
   filter them out.

---

## Three most consequential prompts

1. **"First understand the project requirements for Part 1"** — Forced a full
   read of the spec and dataset before writing any code. Identified all 9
   seeded defects upfront, which shaped the entire test strategy.

2. **"Implement the full pipeline"** — Generated all eight source modules, three
   test files, and documentation in a single coherent pass with consistent
   module boundaries and zero circular imports.

3. *(implicit)* **Dataset analysis before coding** — Manually walking through
   every panel against every rule before touching the keyboard prevented any
   "write first, discover later" surprises. The pipeline passed on first run
   with all 82 tests green.
