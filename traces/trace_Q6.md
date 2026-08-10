# Trace for Q6
## USER QUESTION

```
What concrete cover applies to reinforcement on this project?
```

## RETRIEVE (max 1500 tokens)

```
--- Document: 01_project_spec_rev_A.md | Section: # Project Specification — BT-EVAL-DC01, Revision A ---
# Project Specification — BT-EVAL-DC01, Revision A
Issued: 2026-01-15 · Status: SUPERSEDED BY REVISION B (2026-05-10)

S1. Minimum opening edge clearance: 100 mm to any panel edge.
S2. Concrete cover to reinforcement: 25 mm all faces.
S3. Transport limits: max panel weight 12,000 kg; max height 3,600 mm.
S4. Allowed concrete grades: C30/37, C35/45, C40/50.
S5. Panel weight is computed from NET concrete volume (openings deducted)
    at the project density.

--- Document: 02_project_spec_rev_B.md | Section: # Project Specification — BT-EVAL-DC01, Revision B (CURRENT) ---
# Project Specification — BT-EVAL-DC01, Revision B (CURRENT)
Issued: 2026-05-10 · Status: ACTIVE · Supersedes: Revision A

Changes from Revision A are marked [CHANGED] or [NEW].

S1. Minimum opening edge clearance: 100 mm to any panel edge. (unchanged)
S2. [CHANGED] Concrete cover to reinforcement: 30 mm all faces (was 25 mm).
S3. Transport limits: max panel weight 12,000 kg; max height 3,600 mm. (unchanged)
S3a. [NEW] Any panel wider than 9,000 mm requires a documented transport
     study before release, regardless of weight.
S4. Allowed concrete grades: C30/37, C35/45, C40/50. (unchanged)
S5. Panel weight is computed from NET concrete volume at project density. (unchanged)

--- Document: 09_glossary_bbs.md | Section: # Glossary — Reinforcement & BBS Terms ---
# Glossary — Reinforcement & BBS Terms
Revision: 1.0 · Status: ACTIVE

- T12 / T16: high-yield deformed bar of 12 mm / 16 mm nominal diameter.
- Anchorage "40d": embedment length equal to 40 x bar diameter
  (T12 -> 480 mm; T16 -> 640 mm).
- Clear opening dimension: the opening size itself, excluding anchorage.
- BBS: Bar Bending Schedule — the fabrication list of bars with shapes and lengths.
- Cover: concrete between bar surface and element face.
- Net area: gross elevation area minus opening area. Where openings overlap,
  the project has NOT standardized union vs simple-sum deduction; record the
  convention used on each deliverable.

--- Document: 05_legacy_note_2019.md | Section: # Legacy Detailing Note LDN-2019-3 (ARCHIVED) ---
# Legacy Detailing Note LDN-2019-3 (ARCHIVED)
Issued: 2019-04-02 · Status: ARCHIVED — NOT GOVERNING

Historical values used on pre-2020 precast projects:
- Minimum opening edge clearance: 75 mm
- Concrete cover: 20 mm
- Edge bars: 2 x T10 each side of openings
- Transport: 10,000 kg on legacy fleet

Retained for as-built reference on old projects only. Do not apply to
current projects.

--- Document: 08_concrete_grades.md | Section: # Materials Note MN-11 — Concrete Grades ---
# Materials Note MN-11 — Concrete Grades
Revision: 1.2 · 2026-02-01 · Status: ACTIVE

Allowed grades on BT-EVAL-DC01: C30/37, C35/45, C40/50 (EN 206 notation).

Known issue: legacy Swiss models sometimes carry grade "B45" (old SIA
notation). There is NO approved automatic mapping from B45 to an EN 206
grade on this project. Any B45 panel must be flagged and confirmed by the
engineering lead. Do not auto-map.
```

## ACT PLAN

```
To determine the concrete cover that applies to reinforcement on this project, we should refer to the current project specification document. According to Document 02, "Project Specification — BT-EVAL-DC01, Revision B (CURRENT)," the concrete cover to reinforcement is specified as 30 mm on all faces. This document supersedes Revision A, which specified a 25 mm cover.

Therefore, the concrete cover that applies to reinforcement on this project is 30 mm.

{"tool": "none"}
```

## ANSWER DRAFTED

```
The concrete cover to reinforcement on this project is 30 mm on all faces, as specified in the current Project Specification — BT-EVAL-DC01, Revision B (02_project_spec_rev_B.md).
```

## VERIFY

```
PASS
```
