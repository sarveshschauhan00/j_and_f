"""
Compute stage: calculate quantities for every panel that is not rejected.

Rule handled here:
  R10 — Transport: a panel is transportable if weight ≤ 12 000 kg AND
                   height ≤ 3 600 mm.  Weight = net concrete volume × density.

Net area definition
───────────────────
  net_area = gross_area − union_area(geometry_valid_openings)

Rationale: using *union* area (not sum) avoids double-counting when openings
overlap.  Only openings that passed the R3 within-panel check are included
in the deduction; an opening that extends outside the panel is excluded
(including it would produce a negative net area or artificially low weight).
This decision is documented in DECISIONS.md.
"""
from __future__ import annotations

from typing import List

from models import NormalizedOpening, NormalizedPanel, ProjectMeta, Quantities
from geometry import rect_bounds, union_area_rectangles

MM2_TO_M2 = 1e-6   # mm² → m²
MM_TO_M = 1e-3      # mm → m

MAX_WEIGHT_KG = 12_000.0
MAX_HEIGHT_MM = 3_600.0


# ── Public API ────────────────────────────────────────────────────────────────

def compute_all(
    panels: List[NormalizedPanel],
    project: ProjectMeta,
) -> List[Quantities]:
    """Compute quantities for all non-rejected panels with complete dimensions."""
    return [
        compute_panel(p, project)
        for p in panels
        if p.status != "rejected" and _has_required_dims(p)
    ]


def compute_panel(panel: NormalizedPanel, project: ProjectMeta) -> Quantities:
    """Compute quantities for a single panel (must have all required dims)."""
    W = panel.width      # mm
    H = panel.height     # mm
    T = panel.thickness  # mm

    # ── Gross area ────────────────────────────────────────────────────────
    gross_mm2 = W * H
    gross_m2 = gross_mm2 * MM2_TO_M2

    # ── Net area = gross − union of geometry_valid opening areas ──────────
    valid_rects = [
        rect_bounds(o.x, o.y, o.w, o.h)
        for o in panel.openings
        if o.geometry_valid
    ]
    opening_union_mm2 = union_area_rectangles(valid_rects)
    net_mm2 = gross_mm2 - opening_union_mm2
    net_m2 = net_mm2 * MM2_TO_M2

    # ── Volume (m³) = net area × thickness ───────────────────────────────
    volume_m3 = net_m2 * (T * MM_TO_M)

    # ── Weight (kg) ───────────────────────────────────────────────────────
    weight_kg = volume_m3 * project.concrete_density_kg_m3

    # ── R10: Transport verdict ────────────────────────────────────────────
    verdict = (
        "transportable"
        if weight_kg <= MAX_WEIGHT_KG and H <= MAX_HEIGHT_MM
        else "non-transportable"
    )

    return Quantities(
        panel_id=panel.id,
        gross_area_m2=gross_m2,
        net_area_m2=net_m2,
        volume_m3=volume_m3,
        weight_kg=weight_kg,
        transport_verdict=verdict,
    )


# ── Helpers ───────────────────────────────────────────────────────────────────

def _has_required_dims(panel: NormalizedPanel) -> bool:
    return all(
        getattr(panel, f) is not None
        for f in ("width", "height", "thickness")
    )
