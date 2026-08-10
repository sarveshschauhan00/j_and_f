"""
Normalisation stage: convert units, coerce types, produce NormalizedPanel objects.

Rules handled here:
  R1 — All output dimensions must be mm and numeric.
       Type coercions (str→float) and unit conversions (m→mm) are REPORTED,
       never silent.

Duplicate-ID handling (R2 detection support):
  The second and subsequent occurrences of an ID are renamed to
  "<id>-DUP<list-index>" so that all panels can be processed and reported.
  The R2 defect is raised by validate.py which sees the final ID set.

All other rules (R3–R10) are evaluated by validate.py on the normalised data.
"""
from __future__ import annotations

from typing import Optional, Tuple, List

from models import (
    Defect,
    NormalizedEmbed,
    NormalizedOpening,
    NormalizedPanel,
    ProjectMeta,
    ProvenanceEntry,
    RawEmbed,
    RawOpening,
    RawPanel,
)
from geometry import round_to_5

# Real precast wall panels are always ≥ 1 000 mm wide.
# If panel width OR height is below this threshold we infer the source unit
# is metres and multiply every coordinate by 1 000.
METRE_THRESHOLD = 100.0   # mm


# ── Public API ────────────────────────────────────────────────────────────────

def normalize_all(
    raw_panels: List[RawPanel],
    project: ProjectMeta,
) -> Tuple[List[NormalizedPanel], List[Defect]]:
    """
    Normalise every panel.  Returns (normalized_panels, r1_defects).

    Panels are processed in order; a duplicate ID at list-index i is
    renamed to '<original_id>-DUP<i>' so both can be tracked.
    """
    seen_ids: dict = {}   # original_id → first assigned_id
    all_defects: List[Defect] = []
    normalized: List[NormalizedPanel] = []

    for i, raw in enumerate(raw_panels):
        if raw.id in seen_ids:
            assigned_id = f"{raw.id}-DUP{i}"
        else:
            assigned_id = raw.id
            seen_ids[raw.id] = assigned_id

        panel, defects = _normalize_panel(raw, assigned_id)
        all_defects.extend(defects)
        normalized.append(panel)

    return normalized, all_defects


# ── Panel-level normalisation ─────────────────────────────────────────────────

def _normalize_panel(
    raw: RawPanel,
    assigned_id: str,
) -> Tuple[NormalizedPanel, List[Defect]]:
    defects: List[Defect] = []
    provenance: List[ProvenanceEntry] = []

    # ── Detect unit system ────────────────────────────────────────────────
    in_metres = _detect_metres(raw.width, raw.height)
    scale = 1000.0 if in_metres else 1.0

    if in_metres:
        provenance.append(ProvenanceEntry(
            field="[all dimensions]",
            original="metres (inferred: panel width/height < 100)",
            normalized="millimetres (×1000 applied to all coordinates)",
            reason="R1: source dimensions appear to be in metres; "
                   "converted to mm. No real precast panel is < 100 mm wide.",
        ))

    # ── Panel dimensions ──────────────────────────────────────────────────
    width, wp, wd = _coerce_dim(raw.width,     "width",     assigned_id, scale, in_metres)
    height, hp, hd = _coerce_dim(raw.height,   "height",    assigned_id, scale, in_metres)
    thickness, tp, td = _coerce_dim(raw.thickness, "thickness", assigned_id, scale, in_metres)

    for prov in (wp, hp, tp):
        if prov:
            provenance.append(prov)
    for defect in (wd, hd, td):
        if defect:
            defects.append(defect)

    # ── Openings ──────────────────────────────────────────────────────────
    norm_openings: List[NormalizedOpening] = []
    for o in raw.openings:
        no, o_provs, o_defs = _normalize_opening(o, assigned_id, scale, in_metres)
        provenance.extend(o_provs)
        defects.extend(o_defs)
        norm_openings.append(no)

    # ── Embeds ────────────────────────────────────────────────────────────
    norm_embeds: List[NormalizedEmbed] = []
    for e in raw.embeds:
        ne, e_provs, e_defs = _normalize_embed(e, assigned_id, scale, in_metres)
        provenance.extend(e_provs)
        defects.extend(e_defs)
        norm_embeds.append(ne)

    # ── Initial status (R5: missing required fields → rejected) ───────────
    # validate.py will downgrade ok→degraded if it finds other violations.
    missing = [
        f for f in ("width", "height", "thickness", "concrete_grade")
        if getattr(raw, f) is None
    ]
    status = "rejected" if missing else "ok"

    # ── Fabrication dims (R8: nearest 5 mm rounding) ──────────────────────
    fabrication = _make_fabrication(width, height, thickness, norm_openings)

    return NormalizedPanel(
        id=assigned_id,
        original_id=raw.id,
        name=raw.name,
        width=width,
        height=height,
        thickness=thickness,
        concrete_grade=raw.concrete_grade,
        openings=norm_openings,
        embeds=norm_embeds,
        status=status,
        provenance=provenance,
        fabrication=fabrication,
    ), defects


# ── Dimension coercion ────────────────────────────────────────────────────────

def _detect_metres(width, height) -> bool:
    """
    Heuristic: if panel width OR height is < METRE_THRESHOLD assume metres.
    Handles string values (e.g. WP-107 height="2600") gracefully.
    """
    for val in (width, height):
        if val is None:
            continue
        try:
            if float(val) < METRE_THRESHOLD:
                return True
        except (TypeError, ValueError):
            pass
    return False


def _coerce_dim(
    value,
    field: str,
    panel_id: str,
    scale: float,
    in_metres: bool,
) -> Tuple[Optional[float], Optional[ProvenanceEntry], Optional[Defect]]:
    """
    Convert a raw dimension value to float mm.
    Returns (float_mm_or_None, provenance_or_None, defect_or_None).

    Possible transformations:
      • str  → float  (R1 warning recorded)
      • float × scale  (metre-conversion provenance recorded)
    """
    if value is None:
        return None, None, None

    original = value
    type_defect: Optional[Defect] = None

    # ── Type coercion ──────────────────────────────────────────────────────
    if isinstance(value, (int, float)):
        float_val = float(value)
    elif isinstance(value, str):
        try:
            float_val = float(value)
            type_defect = Defect(
                panel_id=panel_id,
                entity_id=panel_id,
                rule="R1",
                severity="warning",
                message=(
                    f"Field '{field}' was a string '{original}'; coerced to "
                    f"float {float_val}. (R1: dimensions must be numeric)"
                ),
                details={
                    "field": field,
                    "original_type": "str",
                    "original_value": original,
                    "coerced_value": float_val,
                },
            )
        except ValueError:
            return None, None, Defect(
                panel_id=panel_id,
                entity_id=panel_id,
                rule="R1",
                severity="error",
                message=(
                    f"Field '{field}' value '{original}' cannot be converted "
                    f"to a number."
                ),
                details={"field": field, "original_value": original},
            )
    else:
        return None, None, Defect(
            panel_id=panel_id,
            entity_id=panel_id,
            rule="R1",
            severity="error",
            message=(
                f"Field '{field}' has unsupported type "
                f"'{type(value).__name__}' (value={value!r})."
            ),
            details={"field": field, "original_type": type(value).__name__},
        )

    # ── Unit conversion ────────────────────────────────────────────────────
    final_val = float_val * scale

    # ── Provenance ─────────────────────────────────────────────────────────
    prov: Optional[ProvenanceEntry] = None
    if final_val != float(original if not isinstance(original, str) else float_val) \
            or isinstance(original, str):
        parts = []
        if isinstance(original, str):
            parts.append("Coerced string to float.")
        if in_metres and scale != 1.0:
            parts.append("Unit conversion: metres → mm (×1000).")
        reason = " ".join(parts) if parts else "No change."
        prov = ProvenanceEntry(
            field=field,
            original=original,
            normalized=final_val,
            reason=reason,
        )

    return final_val, prov, type_defect


# ── Opening / embed normalisation ─────────────────────────────────────────────

def _normalize_opening(
    o: RawOpening,
    panel_id: str,
    scale: float,
    in_metres: bool,
) -> Tuple[NormalizedOpening, List[ProvenanceEntry], List[Defect]]:
    provs: List[ProvenanceEntry] = []
    defs: List[Defect] = []

    ox, px, dx = _coerce_dim(o.x, f"{o.id}.x", panel_id, scale, in_metres)
    oy, py, dy = _coerce_dim(o.y, f"{o.id}.y", panel_id, scale, in_metres)
    ow, pw, dw = _coerce_dim(o.w, f"{o.id}.w", panel_id, scale, in_metres)
    oh, ph, dh = _coerce_dim(o.h, f"{o.id}.h", panel_id, scale, in_metres)

    for p in (px, py, pw, ph):
        if p:
            provs.append(p)
    for d in (dx, dy, dw, dh):
        if d:
            defs.append(d)

    return NormalizedOpening(
        id=o.id,
        type=o.type,
        x=ox if ox is not None else 0.0,
        y=oy if oy is not None else 0.0,
        w=ow if ow is not None else 0.0,
        h=oh if oh is not None else 0.0,
    ), provs, defs


def _normalize_embed(
    e: RawEmbed,
    panel_id: str,
    scale: float,
    in_metres: bool,
) -> Tuple[NormalizedEmbed, List[ProvenanceEntry], List[Defect]]:
    provs: List[ProvenanceEntry] = []
    defs: List[Defect] = []

    ex, px, dx = _coerce_dim(e.x, f"{e.id}.x", panel_id, scale, in_metres)
    ey, py, dy = _coerce_dim(e.y, f"{e.id}.y", panel_id, scale, in_metres)

    for p in (px, py):
        if p:
            provs.append(p)
    for d in (dx, dy):
        if d:
            defs.append(d)

    return NormalizedEmbed(
        id=e.id,
        type=e.type,
        x=ex if ex is not None else 0.0,
        y=ey if ey is not None else 0.0,
    ), provs, defs


# ── Fabrication dims ──────────────────────────────────────────────────────────

def _make_fabrication(
    width: Optional[float],
    height: Optional[float],
    thickness: Optional[float],
    openings: List[NormalizedOpening],
) -> dict:
    """
    Build the R8-rounded fabrication section.
    Source values are unchanged in the panel itself (R9 traceability).
    """
    fab: dict = {}
    if width is not None:
        fab["width"] = round_to_5(width)
    if height is not None:
        fab["height"] = round_to_5(height)
    if thickness is not None:
        fab["thickness"] = round_to_5(thickness)
    fab["openings"] = [
        {
            "id": o.id,
            "x": round_to_5(o.x),
            "y": round_to_5(o.y),
            "w": round_to_5(o.w),
            "h": round_to_5(o.h),
        }
        for o in openings
    ]
    return fab
