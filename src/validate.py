"""
Validation stage: apply rules R2–R9 to normalized panels.

Rule ownership
──────────────
  R1  →  normalize.py   (type coercion / unit detection)
  R2  →  here           (duplicate IDs)
  R3  →  here           (openings within panel; openings do not overlap)
  R4  →  here           (100 mm edge clearance)
  R5  →  here           (missing required fields → rejected panel)
  R6  →  here           (embeds not inside openings)
  R7  →  here           (allowed concrete grades)
  R8  →  here           (fabrication rounding deviations vs source)
  R9  →  here           (traceability — any rounded deviation is a recorded defect)
  R10 →  compute.py     (transport verdict)

One bad panel never aborts the run; defects accumulate across all panels.
"""
from __future__ import annotations

from collections import Counter
from typing import List

from models import Defect, NormalizedOpening, NormalizedPanel, ProjectMeta
from geometry import (
    rect_bounds,
    rect_contains_point,
    rects_overlap,
    opening_within_panel,
    opening_clearances,
)

MIN_CLEARANCE_MM = 100.0
REQUIRED_FIELDS = ("width", "height", "thickness", "concrete_grade")


# ── Public API ────────────────────────────────────────────────────────────────

def validate_all(
    panels: List[NormalizedPanel],
    project: ProjectMeta,
) -> List[Defect]:
    """
    Run all validation rules (R2–R9) against normalized panels.
    Returns a flat list of Defect objects.
    """
    defects: List[Defect] = []
    _check_r2_duplicates(panels, defects)
    for panel in panels:
        _validate_panel(panel, project, defects)
    return defects


# ── R2: Duplicate IDs ─────────────────────────────────────────────────────────

def _check_r2_duplicates(
    panels: List[NormalizedPanel],
    defects: List[Defect],
) -> None:
    counts = Counter(p.original_id for p in panels)
    for panel in panels:
        if counts[panel.original_id] > 1:
            defects.append(Defect(
                panel_id=panel.id,
                entity_id=panel.id,
                rule="R2",
                severity="error",
                message=(
                    f"Panel ID '{panel.original_id}' appears "
                    f"{counts[panel.original_id]} times. "
                    f"This panel has been assigned id '{panel.id}'."
                ),
                details={
                    "original_id": panel.original_id,
                    "assigned_id": panel.id,
                    "occurrences": counts[panel.original_id],
                },
            ))


# ── Per-panel validation ──────────────────────────────────────────────────────

def _validate_panel(
    panel: NormalizedPanel,
    project: ProjectMeta,
    defects: List[Defect],
) -> None:
    pid = panel.id

    # R5: Missing required fields → rejected; skip geometric checks
    if panel.status == "rejected":
        missing = [f for f in REQUIRED_FIELDS if getattr(panel, f) is None]
        defects.append(Defect(
            panel_id=pid,
            entity_id=pid,
            rule="R5",
            severity="error",
            message=(
                f"Panel is missing required field(s) {missing}. "
                f"Quantities cannot be computed. No values were guessed."
            ),
            details={"missing_fields": missing},
        ))
        return  # geometric checks require all dims

    # R7: Concrete grade
    if panel.concrete_grade not in project.allowed_concrete_grades:
        defects.append(Defect(
            panel_id=pid,
            entity_id=pid,
            rule="R7",
            severity="error",
            message=(
                f"concrete_grade '{panel.concrete_grade}' is not in the "
                f"project's allowed grades "
                f"{project.allowed_concrete_grades}."
            ),
            details={
                "grade": panel.concrete_grade,
                "allowed_grades": project.allowed_concrete_grades,
            },
        ))

    # R8 + R9: Fabrication rounding deviations
    _check_r8_r9(panel, defects)

    # R3 + R4: Opening geometry
    _check_openings(panel, defects)

    # R6: Embed positions
    _check_embeds(panel, defects)


# ── R8/R9: Rounding deviations ────────────────────────────────────────────────

def _check_r8_r9(panel: NormalizedPanel, defects: List[Defect]) -> None:
    """
    R8: Fabrication dims must be rounded to nearest 5 mm.
    R9: Any such deviation from the source model is a defect to record.

    We compare the source (normalized) value against the fabrication (rounded)
    value and emit one R8 defect per deviation.
    """
    fab = panel.fabrication
    pid = panel.id

    for field_name in ("width", "height", "thickness"):
        src = getattr(panel, field_name)
        fab_val = fab.get(field_name)
        if src is not None and fab_val is not None and src != fab_val:
            defects.append(Defect(
                panel_id=pid,
                entity_id=pid,
                rule="R8",
                severity="warning",
                message=(
                    f"Fabrication '{field_name}' rounded {src} → {fab_val} mm "
                    f"(deviation {abs(src - fab_val):.1f} mm, R9 traceability recorded)."
                ),
                details={
                    "field": field_name,
                    "source_mm": src,
                    "fabrication_mm": fab_val,
                    "deviation_mm": abs(src - fab_val),
                },
            ))

    fab_openings_by_id = {fo["id"]: fo for fo in fab.get("openings", [])}
    for o in panel.openings:
        fo = fab_openings_by_id.get(o.id, {})
        for dim, src_val in (("x", o.x), ("y", o.y), ("w", o.w), ("h", o.h)):
            fab_val = fo.get(dim)
            if fab_val is not None and src_val != fab_val:
                defects.append(Defect(
                    panel_id=pid,
                    entity_id=o.id,
                    rule="R8",
                    severity="warning",
                    message=(
                        f"Fabrication opening dim '{o.id}.{dim}' rounded "
                        f"{src_val} → {fab_val} mm "
                        f"(deviation {abs(src_val - fab_val):.1f} mm)."
                    ),
                    details={
                        "opening_id": o.id,
                        "field": dim,
                        "source_mm": src_val,
                        "fabrication_mm": fab_val,
                        "deviation_mm": abs(src_val - fab_val),
                    },
                ))


# ── R3/R4: Opening checks ─────────────────────────────────────────────────────

def _check_openings(panel: NormalizedPanel, defects: List[Defect]) -> None:
    pid = panel.id
    W, H = panel.width, panel.height

    bounds_list = []

    for o in panel.openings:
        bounds = rect_bounds(o.x, o.y, o.w, o.h)  # (left, bottom, right, top)

        # R3a: Opening fully within panel
        if not opening_within_panel(W, H, o.x, o.y, o.w, o.h):
            o.geometry_valid = False
            defects.append(Defect(
                panel_id=pid,
                entity_id=o.id,
                rule="R3",
                severity="error",
                message=(
                    f"Opening {o.id} extends outside the panel outline "
                    f"(bounds L={o.x} B={o.y} R={o.x+o.w:.1f} T={o.y+o.h:.1f} "
                    f"vs panel 0,0–{W},{H})."
                ),
                details={
                    "opening_bounds": {
                        "left": o.x, "bottom": o.y,
                        "right": o.x + o.w, "top": o.y + o.h,
                    },
                    "panel_bounds": {"left": 0, "bottom": 0, "right": W, "top": H},
                },
            ))

        # R4: Edge clearances (even if outside — extra diagnostic info)
        clears = opening_clearances(W, H, o.x, o.y, o.w, o.h)
        for edge, clearance in clears.items():
            if clearance < MIN_CLEARANCE_MM:
                defects.append(Defect(
                    panel_id=pid,
                    entity_id=o.id,
                    rule="R4",
                    severity="error",
                    message=(
                        f"Opening {o.id} {edge} edge is {clearance:.1f} mm from "
                        f"the panel edge (minimum {MIN_CLEARANCE_MM:.0f} mm; "
                        f"exactly 100 mm is compliant)."
                    ),
                    details={
                        "edge": edge,
                        "clearance_mm": clearance,
                        "minimum_mm": MIN_CLEARANCE_MM,
                    },
                ))

        bounds_list.append((o, bounds))

    # R3b: No pair of openings overlaps
    for i in range(len(bounds_list)):
        for j in range(i + 1, len(bounds_list)):
            oi, bi = bounds_list[i]
            oj, bj = bounds_list[j]
            if rects_overlap(bi, bj):
                defects.append(Defect(
                    panel_id=pid,
                    entity_id=f"{oi.id}+{oj.id}",
                    rule="R3",
                    severity="error",
                    message=(
                        f"Openings {oi.id} and {oj.id} overlap each other."
                    ),
                    details={
                        "opening_1": oi.id,
                        "bounds_1": {
                            "left": bi[0], "bottom": bi[1],
                            "right": bi[2], "top": bi[3],
                        },
                        "opening_2": oj.id,
                        "bounds_2": {
                            "left": bj[0], "bottom": bj[1],
                            "right": bj[2], "top": bj[3],
                        },
                    },
                ))


# ── R6: Embed position checks ─────────────────────────────────────────────────

def _check_embeds(panel: NormalizedPanel, defects: List[Defect]) -> None:
    pid = panel.id
    # Pre-compute opening bounds once
    opening_bounds = [
        (o, rect_bounds(o.x, o.y, o.w, o.h))
        for o in panel.openings
    ]
    for embed in panel.embeds:
        for opening, bounds in opening_bounds:
            if rect_contains_point(bounds, embed.x, embed.y):
                defects.append(Defect(
                    panel_id=pid,
                    entity_id=embed.id,
                    rule="R6",
                    severity="error",
                    message=(
                        f"Embed {embed.id} at ({embed.x}, {embed.y}) lies "
                        f"strictly inside opening {opening.id} "
                        f"(bounds L={bounds[0]} B={bounds[1]} "
                        f"R={bounds[2]} T={bounds[3]})."
                    ),
                    details={
                        "embed_id": embed.id,
                        "embed_position": {"x": embed.x, "y": embed.y},
                        "opening_id": opening.id,
                        "opening_bounds": {
                            "left": bounds[0], "bottom": bounds[1],
                            "right": bounds[2], "top": bounds[3],
                        },
                    },
                ))
