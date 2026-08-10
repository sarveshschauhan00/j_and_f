# Trace for C2
## USER QUESTION

```
Is WP-108's left clearance acceptable?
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

--- Document: 10_travel_policy.md | Section: # Office Note — Travel & Site Visit Policy (UNRELATED ADMIN DOC) ---
# Office Note — Travel & Site Visit Policy (UNRELATED ADMIN DOC)
Revision: 3.0 · 2026-01-05 · Status: ACTIVE

Security clearance for data-center site visits must be requested 10 days in
advance. Visitors need clearance badges at all times; minimum clearance
level B for the perimeter zone and level A for white space. Travel weight
allowance is 23 kg per checked bag; transport between terminals is by
shuttle. Height-restricted parking (2,100 mm) at the Alpine office.

--- Document: 11_shape_codes.md | Section: # Company Standard CS-R-07 — Bar Shape Codes (Extract) ---
# Company Standard CS-R-07 — Bar Shape Codes (Extract)
Revision: 1.4 · Status: ACTIVE

Common shape codes used on precast wall BBS:
- SC-00: straight bar. Cut length = A.
- SC-11: L-bend. Cut length = A + B - 0.5r adjustment; standard bend radius
  r = 4d for bars up to T16, 7d above.
- SC-21: U-bar. Cut length = A + 2B - 1.0r adjustment.
- SC-41: Z-bar for offset laps at panel joints.
- Diagonal corner bars at openings use SC-00, placed at 45 degrees, default
  length 600 mm unless the standard states otherwise.
- Cut lengths are rounded UP to the next 5 mm on the BBS. BBS rounding is a
  fabrication convention and does not modify model dimensions.
Minimum lap length where bars are spliced: 40d unless noted.
Bar scheduling references: openings edge bars per CS-R-04.

--- Document: 01_project_spec_rev_A.md | Section: # Project Specification — BT-EVAL-DC01, Revision A ---
# Project Specification — BT-EVAL-DC01, Revision A
Issued: 2026-01-15 · Status: SUPERSEDED BY REVISION B (2026-05-10)

S1. Minimum opening edge clearance: 100 mm to any panel edge.
S2. Concrete cover to reinforcement: 25 mm all faces.
S3. Transport limits: max panel weight 12,000 kg; max height 3,600 mm.
S4. Allowed concrete grades: C30/37, C35/45, C40/50.
S5. Panel weight is computed from NET concrete volume (openings deducted)
    at the project density.
```

## ACT PLAN

```
{"tool": "clearance_check", "args": {"panel_id": "WP-108", "min_clearance_mm": 150}}
```

## TOOL EXECUTED: clearance_check

```
Opening WP-108-O1 left edge is 100.0 mm from panel edge (fails minimum 150 mm).
Opening WP-108-O2 top edge is 60.0 mm from panel edge (fails minimum 150 mm).
```

## ANSWER DRAFTED

```
No, WP-108's left clearance is not acceptable. According to Customer Amendment CA-07, for all perimeter panels, the minimum opening edge clearance must be 150 mm (03_customer_amendment_CA07.md). The tool results indicate that the left edge clearance for opening WP-108-O1 is 100.0 mm, which fails to meet the required minimum of 150 mm.
```

## VERIFY

```
PASS
```
