"""
Ingestion: load and parse the panel dataset JSON file.
Produces raw typed objects with no validation or normalisation.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Tuple, List

from models import ProjectMeta, RawPanel, RawOpening, RawEmbed


def load_dataset(path: "str | Path") -> Tuple[ProjectMeta, List[RawPanel]]:
    """
    Load and parse the JSON dataset.
    Returns (project_meta, raw_panels).
    Raises FileNotFoundError / json.JSONDecodeError on bad input.
    """
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    project = _parse_project(data["project"])
    panels = [_parse_panel(p) for p in data.get("panels", [])]
    return project, panels


# ── Private helpers ───────────────────────────────────────────────────────────

def _parse_project(p: dict) -> ProjectMeta:
    return ProjectMeta(
        code=str(p.get("code", "")),
        name=str(p.get("name", "")),
        units=str(p.get("units", "mm")),
        concrete_density_kg_m3=float(p.get("concrete_density_kg_m3", 2500)),
        allowed_concrete_grades=list(p.get("allowed_concrete_grades", [])),
    )


def _parse_panel(p: dict) -> RawPanel:
    openings = [
        RawOpening(
            id=str(o.get("id", "")),
            type=str(o.get("type", "")),
            x=o.get("x"),
            y=o.get("y"),
            w=o.get("w"),
            h=o.get("h"),
        )
        for o in p.get("openings", [])
    ]
    embeds = [
        RawEmbed(
            id=str(e.get("id", "")),
            type=str(e.get("type", "")),
            x=e.get("x"),
            y=e.get("y"),
        )
        for e in p.get("embeds", [])
    ]
    return RawPanel(
        id=str(p.get("id", "")),
        name=str(p.get("name", "")),
        width=p.get("width"),
        height=p.get("height"),
        thickness=p.get("thickness"),
        concrete_grade=p.get("concrete_grade"),
        openings=openings,
        embeds=embeds,
    )
