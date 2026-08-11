# Trace for Q5
## USER QUESTION

```
What is the fire rating requirement for these panels?
```

## RETRIEVE (max 1500 tokens)

```
--- Document: 03_customer_amendment_CA07.md | Section: # Customer Amendment CA-07 — Perimeter Panels ---
# Customer Amendment CA-07 — Perimeter Panels
Issued: 2026-06-02 · Status: ACTIVE · Scope: BT-EVAL-DC01 only

Per client security requirements for the data-center perimeter:

CA-07.1 For all PERIMETER panels (any panel whose name contains
"perimeter"), the minimum opening edge clearance is 150 mm, overriding
the project specification for those panels only.

CA-07.2 All other panels remain governed by the project specification.

--- Document: 01_project_spec_rev_A.md | Section: # Project Specification — BT-EVAL-DC01, Revision A ---
# Project Specification — BT-EVAL-DC01, Revision A
Issued: 2026-01-15 · Status: SUPERSEDED BY REVISION B (2026-05-10)

S1. Minimum opening edge clearance: 100 mm to any panel edge.
S2. Concrete cover to reinforcement: 25 mm all faces.
S3. Transport limits: max panel weight 12,000 kg; max height 3,600 mm.
S4. Allowed concrete grades: C30/37, C35/45, C40/50.
S5. Panel weight is computed from NET concrete volume (openings deducted)
    at the project density.

--- Document: 13_lifting_note.md | Section: # Engineering Note EN-22 — Lifting & Handling (Extract) ---
# Engineering Note EN-22 — Lifting & Handling (Extract)
Revision: 2.0 · Status: ACTIVE

- Panels are lifted by cast-in lifting anchors; minimum 2 anchors per panel,
  4 where panel weight exceeds 8,000 kg.
- Lifting anchors must sit within 150 mm of the top edge of the panel and at
  0.2L to 0.25L from each end where L is panel width.
- Handling weight uses GROSS panel volume (openings ignored) as a
  conservative envelope; transport weight uses NET volume per the project
  specification. Do not confuse the two.
- Tilt-up rotation checks are required for panels taller than 3,200 mm.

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

--- Document: 12_naming_convention.md | Section: # Modeling Note — Panel Naming Convention ---
# Modeling Note — Panel Naming Convention
Revision: 1.1 · Status: ACTIVE

Pattern: "Wall Panel W-<series>-<nn> (<qualifier>)".
- Series A: internal core walls, Level 0.
- Series B: internal partition walls.
- Series C: external walls; perimeter panels carry the qualifier
  "perimeter" in the name and fall under customer amendment CA-07.
- Series D: shaft walls.
IDs (WP-xxx) are assigned by the ingestion pipeline and must be unique per
project; names come from the source model and may repeat across sources.
```

## ACT PLAN

```
{"tool": "none"}
```

## ANSWER DRAFTED

```
The knowledge base does not cover any fire rating requirement for these panels. None of the provided documents mention fire rating criteria or required fire resistance classes. [02_project_spec_rev_B.md] [03_customer_amendment_CA07.md] [12_naming_convention.md] [13_lifting_note.md]
```

## VERIFY

```
PASS
```
