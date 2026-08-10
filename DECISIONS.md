# DECISIONS.md — BuildTwin Eval Part 1

All decisions made during implementation are documented here.
Where two rules interact or inputs are ambiguous, reasoning is explicit.
"Honesty clause": every inconsistency found is named.

---

## Assumptions (spec-compliant, no ambiguity)

| # | Assumption |
|---|-----------|
| A1 | Coordinate origin: bottom-left of panel elevation; x right, y upward (as specified). |
| A2 | Concrete density: 2500 kg/m³ (as specified). |
| A3 | `project.units = "mm"` is the declared target unit for all outputs. |
| A4 | All calculations use raw (source) dimensions, not R8-rounded values. |
| A5 | `geometry_valid=True` openings only contribute to net area. |

---

## Ambiguities and Contradictions Found

### 1 · WP-104: Dimensions in Metres (R1)

**What I found**: `width=3.6`, `height=2.85`, `thickness=0.2`, and all opening /
embed coordinates are also small floats (e.g. `x=1.1`).

**Decision**: If `width < 100` OR `height < 100` (in the source value), infer
the panel is in metres and multiply every dimension — panel dims AND opening
and embed coordinates — by 1 000.

**Rationale**: No real precast wall panel is < 100 mm wide. The 100 mm
threshold is the same minimum clearance as R4, making it a natural boundary.
The conversion is flagged as an R1 warning and recorded in `provenance`.

**Risk**: A legitimate 90 mm-thick internal separator panel (a niche product)
would be misclassified. Documented here; never silently fixed.

---

### 2 · WP-102: Duplicate Panel ID (R2)

**What I found**: Two panels in the source carry id `"WP-102"`.  The second
occurrence (list index 4) has different name, different width (2900 vs 3000),
and no openings — it is clearly a distinct physical panel with a data-entry error.

**Decision**: Rename the second occurrence to `WP-102-DUP4` (index-suffixed)
so both panels are processable and reportable. Both receive an R2 defect.
Neither is silently discarded.

**Rationale**: Choosing one over the other would require authoring-tool
authority we do not have. Downstream users can see both and decide.

---

### 3 · WP-107: `height` is a String (R1)

**What I found**: `"height": "2600"` (JSON string, not number).

**Decision**: Coerce to `float(2600.0)`, record as R1 warning with full
provenance. The value is unambiguously numeric; discarding the panel for a
type issue alone would be disproportionate.

---

### 4 · WP-106: Missing `thickness` Field (R5)

**What I found**: The panel object has no `thickness` key at all.

**Decision**: Status = `"rejected"`. Volume and weight require thickness; per
R5 we never guess a default. No quantities are produced. All other defect
checks are skipped for rejected panels.

---

### 5 · WP-103: Overlapping Openings (R3) and Embed Inside Opening (R6)

**What I found**:
- O1 bounds: (600, 800) → (1500, 1600) mm
- O2 bounds: (1200, 900) → (2100, 1800) mm
- Overlap region: (1200, 900) → (1500, 1600) = 300 × 700 = 210 000 mm²
- Embed E1 at (1300, 1200) lies **strictly inside both O1 and O2**.

**Decision for net area**: Use the *union* area of valid openings
(1 320 000 mm² = 1.32 m²), not the sum (1 530 000 mm²). Double-counting
would artificially reduce the net area, producing a lower (and wrong) weight.

**Decision for R6**: E1 gets two R6 defects — one per containing opening.
Both defects are diagnostic; the engineer can see the full picture.

**Status**: `"degraded"` (quantities still computable).

---

### 6 · WP-107: Opening `y = −50` (R3)

**What I found**: Opening O1 has `y = −50`, placing its bottom edge 50 mm
below the panel origin — outside the panel.

**Decision**: Mark `geometry_valid = False` for this opening; exclude it from
net area computation. Net area = gross area (no valid openings).

**Rationale**: Including an out-of-bounds opening in quantities would produce a
net area larger than gross (if negative) or geometrically meaningless. The R3
error is recorded; the panel is still computed with `status = "degraded"`.

---

### 7 · WP-102 (first occurrence): Opening Outside Panel (R3)

**What I found**: Opening O1 at `x=2400, w=800` → right edge = 3 200 mm, but
`panel.width = 3 000` mm. The opening exceeds the right edge by 200 mm.

**Decision**: R3 error recorded, `geometry_valid = False`, excluded from net area.
Status `"degraded"` (on top of the R2 duplicate-ID defect).

---

### 8 · WP-108: O1 Left Clearance = Exactly 100 mm (R4 boundary)

**What I found**: `x = 100`, so the left edge clearance is **exactly** 100 mm.

**Decision**: **Compliant.** R4 states "closer than 100 mm is a violation;
exactly 100 mm is compliant."

**Also found**: O2 (`y=2000, h=740`) → top clearance = 2 800 − 2 740 = **60 mm** →
**R4 violation** (top edge too close).

---

### 9 · WP-110: Invalid Concrete Grade "B45" (R7)

**What I found**: `concrete_grade = "B45"`, not in `["C30/37", "C35/45", "C40/50"]`.
"B45" is a DIN grade designation; the project requires EN designations.

**Decision**: R7 error recorded, status `"degraded"`. Quantities ARE still
computed — R5 is the only rule that blocks computation (missing fields), not R7.

---

### 10 · R8 vs R9 Tension

**Interaction found**: R8 requires fabrication dims rounded to 5 mm; R9 requires
output dims to match the source model exactly.

**Decision**:
- `normalized_panels.json` stores **source values** (R9 compliance).
- Each panel's `fabrication` sub-object stores the **R8-rounded** values for
  the fabricator.
- Any dimension where rounding changes the value generates an **R8 defect**
  (which simultaneously satisfies R9's "any deviation is recorded" requirement).

**Effect on WP-110**: Seven dimensions deviate (width 3201→3200, O1.x 997→995,
O1.y 901→900, O1.w 1207→1205, O1.h 993→995). All produce R8 defects.

---

### 11 · WP-109: Transport Check (R10)

**Calculated**:
- Net area = 43.75 − 2.88 − 2.16 = **38.71 m²**
- Volume = 38.71 × 0.250 = 9.6775 m³
- Weight = 9.6775 × 2 500 = **24 193.75 kg** → exceeds 12 000 kg limit

**Verdict**: `"non-transportable"`.  Height (3 500 mm) is within the 3 600 mm
limit, so weight is the binding constraint.

---

## What I Did NOT Do

1. **No geometry repair**: Invalid openings are excluded, not clipped to the
   panel boundary.
2. **No duplicate resolution**: Both WP-102 panels are kept and processed.
   Choosing between them would require engineering authority not in the brief.
3. **No unit detection below 100 mm**: The heuristic (< 100 mm → metres) will
   misclassify a valid sub-100 mm panel. Accepted as a documented trade-off.
4. **No fabrication drawing output file**: Fabrication dims are embedded in
   `normalized_panels.json`. A separate CAD/PDF output was not in scope.
5. **No R3 overlap repair**: Overlapping openings are both flagged; no attempt
   is made to merge or clip them.

---

## What I Would Do With One More Day

1. Expose `validate_panels`, `quantities`, and `clearance_check(min_mm)` as
   tool-callable functions for the Part 2 agent.
2. More sophisticated unit detection: check dimensional consistency across
   panel + openings (a 3.6 m panel with a 1200 mm opening is self-contradictory).
3. Configurable clearance minimum (not hard-coded to 100 mm) to support the
   Part 2 `clearance_check` tool.
4. Parallel validation for large datasets using `concurrent.futures`.
5. Richer CLI: coloured output, JSON-streaming progress, machine-readable
   summary for CI pipelines.
