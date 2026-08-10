"""
Data models for the BuildTwin panel validation pipeline.
All models use dataclasses; no external dependencies required.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


# ── Raw (as-parsed from JSON) models ─────────────────────────────────────────

@dataclass
class RawOpening:
    id: str
    type: str
    x: Any   # may be int, float, str, or None in the wild
    y: Any
    w: Any
    h: Any


@dataclass
class RawEmbed:
    id: str
    type: str
    x: Any
    y: Any


@dataclass
class RawPanel:
    id: str
    name: str
    width: Any
    height: Any
    thickness: Any
    concrete_grade: Any
    openings: list = field(default_factory=list)   # list[RawOpening]
    embeds: list = field(default_factory=list)     # list[RawEmbed]


@dataclass
class ProjectMeta:
    code: str
    name: str
    units: str
    concrete_density_kg_m3: float
    allowed_concrete_grades: list  # list[str]


# ── Pipeline models ───────────────────────────────────────────────────────────

@dataclass
class Defect:
    """One validation defect found by any rule R1–R10."""
    panel_id: str
    entity_id: str          # panel_id, opening id, embed id, or composite
    rule: str               # "R1" … "R10"
    severity: str           # "error" | "warning"
    message: str
    details: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "panel_id": self.panel_id,
            "entity_id": self.entity_id,
            "rule": self.rule,
            "severity": self.severity,
            "message": self.message,
            "details": self.details,
        }


@dataclass
class ProvenanceEntry:
    """Records one normalisation change made to the dataset."""
    field: str
    original: Any
    normalized: Any
    reason: str

    def to_dict(self) -> dict:
        return {
            "field": self.field,
            "original": self.original,
            "normalized": self.normalized,
            "reason": self.reason,
        }


@dataclass
class NormalizedOpening:
    id: str
    type: str
    x: float
    y: float
    w: float
    h: float
    geometry_valid: bool = True   # False if opening fails R3 (outside panel)


@dataclass
class NormalizedEmbed:
    id: str
    type: str
    x: float
    y: float


@dataclass
class NormalizedPanel:
    id: str                # may differ from original_id if duplicate renamed
    original_id: str       # as it appeared in the source file
    name: str
    width: Optional[float]
    height: Optional[float]
    thickness: Optional[float]
    concrete_grade: Optional[str]
    openings: list = field(default_factory=list)   # list[NormalizedOpening]
    embeds: list = field(default_factory=list)     # list[NormalizedEmbed]
    status: str = "ok"                             # "ok" | "degraded" | "rejected"
    provenance: list = field(default_factory=list) # list[ProvenanceEntry]
    fabrication: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "original_id": self.original_id,
            "name": self.name,
            "width": self.width,
            "height": self.height,
            "thickness": self.thickness,
            "concrete_grade": self.concrete_grade,
            "openings": [
                {
                    "id": o.id,
                    "type": o.type,
                    "x": o.x,
                    "y": o.y,
                    "w": o.w,
                    "h": o.h,
                    "geometry_valid": o.geometry_valid,
                }
                for o in self.openings
            ],
            "embeds": [
                {"id": e.id, "type": e.type, "x": e.x, "y": e.y}
                for e in self.embeds
            ],
            "status": self.status,
            "provenance": [p.to_dict() for p in self.provenance],
            "fabrication": self.fabrication,
        }


@dataclass
class Quantities:
    panel_id: str
    gross_area_m2: float
    net_area_m2: float
    volume_m3: float
    weight_kg: float
    transport_verdict: str   # "transportable" | "non-transportable"

    def to_dict(self) -> dict:
        return {
            "panel_id": self.panel_id,
            "gross_area_m2": round(self.gross_area_m2, 6),
            "net_area_m2": round(self.net_area_m2, 6),
            "volume_m3": round(self.volume_m3, 6),
            "weight_kg": round(self.weight_kg, 3),
            "transport_verdict": self.transport_verdict,
        }
