"""
Tests for validate.py — rules R2, R3, R4, R5, R6, R7, R8/R9.

Each class targets one rule.  Key boundary cases from the real dataset are
replicated so that a reviewer can see exactly which seeded defects we catch.
"""
import pytest
from typing import List

from models import NormalizedPanel, NormalizedOpening, NormalizedEmbed, ProjectMeta
from validate import validate_all


PROJECT = ProjectMeta(
    code="TEST",
    name="Test Project",
    units="mm",
    concrete_density_kg_m3=2500,
    allowed_concrete_grades=["C30/37", "C35/45", "C40/50"],
)


def make_panel(**kwargs) -> NormalizedPanel:
    """Build a clean panel with sensible defaults; override with kwargs."""
    defaults = dict(
        id="WP-TEST",
        original_id="WP-TEST",
        name="Test Panel",
        width=3000.0,
        height=2800.0,
        thickness=200.0,
        concrete_grade="C30/37",
        openings=[],
        embeds=[],
        status="ok",
        provenance=[],
        fabrication={
            "width": 3000.0,
            "height": 2800.0,
            "thickness": 200.0,
            "openings": [],
        },
    )
    defaults.update(kwargs)
    return NormalizedPanel(**defaults)


def defects_for_rule(panels, rule: str) -> List:
    return [d for d in validate_all(panels, PROJECT) if d.rule == rule]


# ── R2: Duplicate IDs ─────────────────────────────────────────────────────────

class TestR2:
    def test_unique_ids_no_defect(self):
        p1 = make_panel(id="WP-001", original_id="WP-001")
        p2 = make_panel(id="WP-002", original_id="WP-002")
        assert defects_for_rule([p1, p2], "R2") == []

    def test_duplicate_flagged_for_both(self):
        p1 = make_panel(id="WP-001",      original_id="WP-001")
        p2 = make_panel(id="WP-001-DUP4", original_id="WP-001")
        r2 = defects_for_rule([p1, p2], "R2")
        assert len(r2) == 2  # both panels get the defect

    def test_detail_contains_original_id(self):
        p1 = make_panel(id="WP-001",      original_id="WP-001")
        p2 = make_panel(id="WP-001-DUP4", original_id="WP-001")
        r2 = defects_for_rule([p1, p2], "R2")
        for d in r2:
            assert d.details["original_id"] == "WP-001"


# ── R3: Opening bounds & overlap ──────────────────────────────────────────────

class TestR3:
    def test_opening_fully_inside_no_defect(self):
        panel = make_panel(openings=[
            NormalizedOpening("O1", "window", 500, 500, 1000, 1000),
        ])
        assert defects_for_rule([panel], "R3") == []

    def test_opening_outside_right_edge(self):
        # WP-102 seeded defect: x=2400, w=800 → right=3200 > width=3000
        panel = make_panel(width=3000.0, openings=[
            NormalizedOpening("O1", "window", 2400, 800, 800, 900),
        ])
        r3 = defects_for_rule([panel], "R3")
        assert any("outside" in d.message for d in r3)

    def test_opening_at_negative_y(self):
        # WP-107 seeded defect: y=-50
        panel = make_panel(openings=[
            NormalizedOpening("O1", "window", 1100, -50, 900, 900),
        ])
        r3 = defects_for_rule([panel], "R3")
        assert len(r3) >= 1

    def test_two_openings_no_overlap(self):
        panel = make_panel(openings=[
            NormalizedOpening("O1", "window", 200, 200, 800, 800),
            NormalizedOpening("O2", "window", 1200, 200, 800, 800),
        ])
        r3_overlap = [d for d in defects_for_rule([panel], "R3") if "overlap" in d.message]
        assert r3_overlap == []

    def test_two_openings_overlap(self):
        # WP-103 seeded defect: O1=(600,800,900,800), O2=(1200,900,900,900)
        panel = make_panel(
            width=3400.0, height=2700.0,
            openings=[
                NormalizedOpening("WP-103-O1", "window", 600, 800, 900, 800),
                NormalizedOpening("WP-103-O2", "window", 1200, 900, 900, 900),
            ],
        )
        r3 = defects_for_rule([panel], "R3")
        assert any("overlap" in d.message.lower() for d in r3)

    def test_touching_edges_not_overlap(self):
        # WP-108: O1 top=2000, O2 bottom=2000 → touching, not overlapping
        panel = make_panel(
            width=3200.0, height=2800.0,
            openings=[
                NormalizedOpening("O1", "window", 100, 1000, 800, 1000),   # top=2000
                NormalizedOpening("O2", "vent",   1180, 2000, 900, 740),   # bottom=2000
            ],
        )
        r3_overlap = [d for d in defects_for_rule([panel], "R3") if "overlap" in d.message]
        assert r3_overlap == []


# ── R4: Edge clearance ────────────────────────────────────────────────────────

class TestR4:
    def test_exactly_100mm_left_is_compliant(self):
        # WP-108-O1: x=100 mm → left clearance = 100 mm → COMPLIANT
        panel = make_panel(
            width=3200.0, height=2800.0,
            openings=[NormalizedOpening("O1", "window", 100, 200, 500, 500)],
        )
        r4 = defects_for_rule([panel], "R4")
        assert r4 == []

    def test_99mm_left_violation(self):
        panel = make_panel(openings=[
            NormalizedOpening("O1", "window", 99, 200, 500, 500),
        ])
        r4 = defects_for_rule([panel], "R4")
        assert any(d.details["edge"] == "left" for d in r4)

    def test_top_clearance_60mm_violation(self):
        # WP-108-O2: y=2000, h=740 → top clearance = 60 mm
        panel = make_panel(
            width=3200.0, height=2800.0,
            openings=[NormalizedOpening("O2", "vent", 1180, 2000, 900, 740)],
        )
        r4 = defects_for_rule([panel], "R4")
        top_violations = [d for d in r4 if d.details.get("edge") == "top"]
        assert len(top_violations) >= 1
        assert top_violations[0].details["clearance_mm"] == pytest.approx(60.0)

    def test_all_sides_ample(self):
        panel = make_panel(openings=[
            NormalizedOpening("O1", "window", 200, 200, 2600, 2400),
        ])
        assert defects_for_rule([panel], "R4") == []


# ── R5: Missing required fields ───────────────────────────────────────────────

class TestR5:
    def test_missing_thickness_is_rejected(self):
        panel = make_panel(thickness=None, status="rejected")
        r5 = defects_for_rule([panel], "R5")
        assert len(r5) == 1
        assert "thickness" in r5[0].details["missing_fields"]

    def test_all_fields_present_no_r5(self):
        panel = make_panel()
        assert defects_for_rule([panel], "R5") == []

    def test_rejected_panel_skips_geometric_checks(self):
        # A rejected panel with a bad opening should NOT produce R3/R4 defects
        panel = make_panel(
            thickness=None,
            status="rejected",
            openings=[NormalizedOpening("O1", "w", -999, -999, 1, 1)],
        )
        all_defects = validate_all([panel], PROJECT)
        rules = {d.rule for d in all_defects}
        assert "R3" not in rules
        assert "R4" not in rules


# ── R6: Embed inside opening ──────────────────────────────────────────────────

class TestR6:
    def test_embed_inside_opening(self):
        # WP-103-E1 at (1300,1200) inside O1=(600,800,900,800)=(600,800,1500,1600)
        panel = make_panel(
            width=3400.0, height=2700.0,
            openings=[NormalizedOpening("O1", "window", 600, 800, 900, 800)],
            embeds=[NormalizedEmbed("E1", "box", 1300, 1200)],
        )
        r6 = defects_for_rule([panel], "R6")
        assert len(r6) == 1
        assert r6[0].entity_id == "E1"

    def test_embed_inside_both_overlapping_openings(self):
        # WP-103-E1 is inside both O1 and O2
        panel = make_panel(
            width=3400.0, height=2700.0,
            openings=[
                NormalizedOpening("O1", "window", 600, 800, 900, 800),
                NormalizedOpening("O2", "window", 1200, 900, 900, 900),
            ],
            embeds=[NormalizedEmbed("E1", "box", 1300, 1200)],
        )
        r6 = defects_for_rule([panel], "R6")
        assert len(r6) == 2  # one for each opening containing the embed

    def test_embed_on_opening_boundary_is_safe(self):
        # Boundary point is NOT inside (strict interior rule)
        panel = make_panel(
            openings=[NormalizedOpening("O1", "window", 600, 800, 900, 800)],
            embeds=[NormalizedEmbed("E1", "anchor", 600, 900)],  # on left edge
        )
        assert defects_for_rule([panel], "R6") == []

    def test_embed_outside_opening_is_safe(self):
        panel = make_panel(
            openings=[NormalizedOpening("O1", "window", 600, 800, 900, 800)],
            embeds=[NormalizedEmbed("E1", "anchor", 200, 200)],
        )
        assert defects_for_rule([panel], "R6") == []


# ── R7: Concrete grade ────────────────────────────────────────────────────────

class TestR7:
    def test_valid_grade_c3037(self):
        assert defects_for_rule([make_panel(concrete_grade="C30/37")], "R7") == []

    def test_valid_grade_c3545(self):
        assert defects_for_rule([make_panel(concrete_grade="C35/45")], "R7") == []

    def test_invalid_grade_b45(self):
        # WP-110 seeded defect
        panel = make_panel(concrete_grade="B45")
        r7 = defects_for_rule([panel], "R7")
        assert len(r7) == 1
        assert "B45" in r7[0].message

    def test_none_grade_handled_by_r5_not_r7(self):
        # Missing grade → rejected by R5; R7 should NOT fire for None
        panel = make_panel(concrete_grade=None, status="rejected")
        assert defects_for_rule([panel], "R7") == []


# ── R8/R9: Fabrication rounding deviations ───────────────────────────────────

class TestR8R9:
    def test_no_deviation_no_defect(self):
        # WP-101: all dims already multiples of 5
        panel = make_panel(
            width=3200.0, height=2800.0, thickness=200.0,
            fabrication={"width": 3200.0, "height": 2800.0, "thickness": 200.0, "openings": []},
        )
        assert defects_for_rule([panel], "R8") == []

    def test_width_rounding_defect(self):
        # WP-110: width=3201 → fabrication=3200
        panel = make_panel(
            width=3201.0,
            fabrication={"width": 3200.0, "height": 2800.0, "thickness": 200.0, "openings": []},
        )
        r8 = defects_for_rule([panel], "R8")
        w_defects = [d for d in r8 if d.details.get("field") == "width"]
        assert len(w_defects) >= 1
        assert w_defects[0].details["deviation_mm"] == pytest.approx(1.0)

    def test_opening_coord_rounding_defect(self):
        # WP-110: O1.x=997 → fabrication=995
        opening = NormalizedOpening("O1", "window", 997.0, 901.0, 1207.0, 993.0)
        panel = make_panel(
            width=3201.0, height=2795.0, thickness=200.0,
            openings=[opening],
            fabrication={
                "width": 3200.0, "height": 2795.0, "thickness": 200.0,
                "openings": [{"id": "O1", "x": 995.0, "y": 900.0, "w": 1205.0, "h": 995.0}],
            },
        )
        r8 = defects_for_rule([panel], "R8")
        opening_r8 = [d for d in r8 if d.entity_id == "O1"]
        fields_with_deviation = {d.details["field"] for d in opening_r8}
        # x (997→995), y (901→900), w (1207→1205) all deviate; h (993→995) also
        assert "x" in fields_with_deviation
