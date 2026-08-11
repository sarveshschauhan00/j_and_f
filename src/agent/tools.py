import sys
import os
from pathlib import Path
from typing import List, Optional

# Ensure we can import part 1 modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from ingest import load_dataset
from normalize import normalize_all
from validate import validate_all
from compute import compute_panel
from models import ProjectMeta, NormalizedPanel
from geometry import opening_clearances, rects_overlap, rect_bounds, union_area_rectangles

# Global cache to avoid reloading dataset for every tool call
_PROJECT: Optional[ProjectMeta] = None
_PANELS: Optional[List[NormalizedPanel]] = None

def _load_data():
    global _PROJECT, _PANELS
    if _PROJECT is None or _PANELS is None:
        dataset_path = Path(__file__).parent.parent.parent / "bt_eval_dataset_panels.json"
        project, raw_panels = load_dataset(dataset_path)
        norm_panels, r1_defects = normalize_all(raw_panels, project)
        # We run full validation to get panel status correctly
        validate_all(norm_panels, project)
        _PROJECT = project
        _PANELS = norm_panels
    return _PROJECT, _PANELS

def _get_panel(panel_id: str) -> Optional[NormalizedPanel]:
    _, panels = _load_data()
    for p in panels:
        if p.original_id == panel_id or p.id == panel_id:
            return p
    return None

def validate_panels(panel_ids: List[str]) -> str:
    """Tool: Returns validation defects for specific panels."""
    project, panels = _load_data()
    target_panels = [p for p in panels if p.original_id in panel_ids or p.id in panel_ids]
    if not target_panels:
        return f"Error: Panels {panel_ids} not found."
    
    defects = validate_all(target_panels, project)
    if not defects:
        return "No validation defects found for these panels."
    
    report = []
    for d in defects:
        report.append(f"Panel {d.panel_id} [{d.rule}] ({d.severity}): {d.message}")
    return "\n".join(report)

def quantities(panel_id: str, union_overlapping: bool = True) -> str:
    """Tool: Computes quantities (gross area, net area, volume, weight) for a panel."""
    project, _ = _load_data()
    panel = _get_panel(panel_id)
    if not panel:
        return f"Error: Panel {panel_id} not found."
    
    if panel.status == "rejected":
        return f"Panel {panel_id} was rejected (missing required fields). Cannot compute quantities."

    # Intercept compute behavior based on `union_overlapping` decision
    if not union_overlapping:
        # Custom naive computation (sum of openings)
        W, H, T = panel.width, panel.height, panel.thickness
        gross_mm2 = W * H
        sum_openings_mm2 = sum([o.w * o.h for o in panel.openings if o.geometry_valid])
        net_mm2 = gross_mm2 - sum_openings_mm2
        net_m2 = net_mm2 * 1e-6
        volume_m3 = net_m2 * (T * 1e-3)
        weight_kg = volume_m3 * project.concrete_density_kg_m3
        return (f"Panel {panel_id} (Summing Openings):\n"
                f"Gross Area: {gross_mm2 * 1e-6:.3f} m2\n"
                f"Net Area: {net_m2:.3f} m2\n"
                f"Weight: {weight_kg:.1f} kg")
    
    # Default union area computation
    q = compute_panel(panel, project)
    return (f"Panel {panel_id} (Union Openings):\n"
            f"Gross Area: {q.gross_area_m2:.3f} m2\n"
            f"Net Area: {q.net_area_m2:.3f} m2\n"
            f"Weight: {q.weight_kg:.1f} kg\n"
            f"Transport Verdict: {q.transport_verdict}")

def clearance_check(panel_id: str, min_clearance_mm: float) -> str:
    """Tool: Checks if openings in a panel meet a custom minimum edge clearance."""
    panel = _get_panel(panel_id)
    if not panel:
        return f"Error: Panel {panel_id} not found."
    
    report = []
    W, H = panel.width, panel.height
    for o in panel.openings:
        clears = opening_clearances(W, H, o.x, o.y, o.w, o.h)
        for edge, clearance in clears.items():
            if clearance < min_clearance_mm:
                report.append(f"Opening {o.id} {edge} edge is {clearance:.1f} mm from panel edge (fails minimum {min_clearance_mm} mm).")
    
    if not report:
        return f"All openings in {panel_id} meet the {min_clearance_mm} mm minimum clearance."
    return "\n".join(report)

def get_panel_data(panel_id: str) -> str:
    """Tool: Gets the raw dimensions, name, and openings data for a specific panel."""
    panel = _get_panel(panel_id)
    if not panel:
        return f"Error: Panel {panel_id} not found."
    
    # We return a simplified JSON string representation of the panel data
    data = {
        "id": panel.id,
        "name": panel.name,
        "width": panel.width,
        "height": panel.height,
        "thickness": panel.thickness,
        "concrete_grade": panel.concrete_grade,
        "openings": [{"id": o.id, "type": o.type, "x": o.x, "y": o.y, "w": o.w, "h": o.h} for o in panel.openings],
        "embeds": [{"id": e.id, "type": e.type, "x": e.x, "y": e.y} for e in panel.embeds]
    }
    import json
    return f"Panel Data for {panel_id}:\n{json.dumps(data, indent=2)}"

def list_all_panels() -> str:
    """Tool: Lists all panel IDs and their names from the dataset."""
    _, panels = _load_data()
    lines = []
    for p in panels:
        lines.append(f"{p.id} — {p.name} (status: {p.status})")
    return "All panels in dataset:\n" + "\n".join(lines)

def check_all_clearances(min_clearance_mm: float) -> str:
    """Tool: Checks ALL panels in the dataset against a minimum clearance."""
    _, panels = _load_data()
    violations = []
    for panel in panels:
        if panel.status == "rejected":
            continue
        W, H = panel.width, panel.height
        for o in panel.openings:
            clears = opening_clearances(W, H, o.x, o.y, o.w, o.h)
            for edge, clearance in clears.items():
                if clearance < min_clearance_mm:
                    violations.append(
                        f"Panel {panel.id} (name: {panel.name}), Opening {o.id}: "
                        f"{edge} edge clearance = {clearance:.1f} mm (fails {min_clearance_mm} mm minimum)"
                    )
    if not violations:
        return f"All panels meet the {min_clearance_mm} mm minimum clearance."
    return f"Clearance violations (min {min_clearance_mm} mm):\n" + "\n".join(violations)

def get_allowed_tools() -> dict:
    return {
        "get_panel_data": get_panel_data,
        "list_all_panels": list_all_panels,
        "validate_panels": validate_panels,
        "quantities": quantities,
        "clearance_check": clearance_check,
        "check_all_clearances": check_all_clearances,
    }
