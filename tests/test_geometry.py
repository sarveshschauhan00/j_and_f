"""
Tests for geometry.py utility functions.

Covers:
  • rect_bounds
  • rects_overlap (including boundary / touching-edge cases)
  • rect_contains_point (strict interior)
  • opening_within_panel
  • opening_clearances
  • union_area_rectangles (empty, single, disjoint, overlapping, nested)
  • round_to_5 (multiples-of-5, round-up, round-down, boundary)
"""
import pytest

from geometry import (
    rect_bounds,
    rects_overlap,
    rect_contains_point,
    opening_within_panel,
    opening_clearances,
    union_area_rectangles,
    round_to_5,
)


# ── rect_bounds ───────────────────────────────────────────────────────────────

class TestRectBounds:
    def test_basic(self):
        assert rect_bounds(10, 20, 30, 40) == (10, 20, 40, 60)

    def test_zero_origin(self):
        assert rect_bounds(0, 0, 100, 200) == (0, 0, 100, 200)

    def test_zero_size(self):
        assert rect_bounds(5, 5, 0, 0) == (5, 5, 5, 5)


# ── rects_overlap ─────────────────────────────────────────────────────────────

class TestRectsOverlap:
    def test_clear_overlap(self):
        r1 = (0, 0, 100, 100)
        r2 = (50, 50, 150, 150)
        assert rects_overlap(r1, r2)

    def test_no_overlap(self):
        r1 = (0, 0, 100, 100)
        r2 = (200, 200, 300, 300)
        assert not rects_overlap(r1, r2)

    def test_touching_right_edge_no_overlap(self):
        # R3 spec: touching edges do NOT count as overlap
        r1 = (0, 0, 100, 100)
        r2 = (100, 0, 200, 100)
        assert not rects_overlap(r1, r2)

    def test_touching_top_edge_no_overlap(self):
        # WP-108 O1 top = 2000, O2 bottom = 2000 → should NOT overlap
        r1 = (100, 1000, 900, 2000)
        r2 = (1180, 2000, 2080, 2740)
        assert not rects_overlap(r1, r2)

    def test_one_inside_other(self):
        outer = (0, 0, 200, 200)
        inner = (50, 50, 150, 150)
        assert rects_overlap(outer, inner)

    def test_partial_x_only_no_overlap(self):
        r1 = (0, 0, 100, 100)
        r2 = (50, 200, 150, 300)
        assert not rects_overlap(r1, r2)

    def test_wp103_openings_overlap(self):
        # O1=(600,800,900,800), O2=(1200,900,900,900) → should overlap
        o1 = rect_bounds(600, 800, 900, 800)   # (600,800,1500,1600)
        o2 = rect_bounds(1200, 900, 900, 900)  # (1200,900,2100,1800)
        assert rects_overlap(o1, o2)


# ── rect_contains_point ───────────────────────────────────────────────────────

class TestRectContainsPoint:
    def test_strictly_inside(self):
        assert rect_contains_point((0, 0, 100, 100), 50, 50)

    def test_on_left_edge_not_inside(self):
        assert not rect_contains_point((0, 0, 100, 100), 0, 50)

    def test_on_right_edge_not_inside(self):
        assert not rect_contains_point((0, 0, 100, 100), 100, 50)

    def test_on_bottom_edge_not_inside(self):
        assert not rect_contains_point((0, 0, 100, 100), 50, 0)

    def test_on_top_edge_not_inside(self):
        assert not rect_contains_point((0, 0, 100, 100), 50, 100)

    def test_corner_not_inside(self):
        assert not rect_contains_point((0, 0, 100, 100), 0, 0)

    def test_outside(self):
        assert not rect_contains_point((0, 0, 100, 100), 150, 50)

    def test_wp103_embed_inside_opening(self):
        # E1 at (1300, 1200) inside O1=(600,800,1500,1600)
        o1 = rect_bounds(600, 800, 900, 800)
        assert rect_contains_point(o1, 1300, 1200)

    def test_wp103_embed_inside_opening_o2(self):
        # E1 at (1300, 1200) inside O2=(1200,900,2100,1800)
        o2 = rect_bounds(1200, 900, 900, 900)
        assert rect_contains_point(o2, 1300, 1200)


# ── opening_within_panel ──────────────────────────────────────────────────────

class TestOpeningWithinPanel:
    def test_fully_inside(self):
        assert opening_within_panel(3000, 2800, 500, 500, 1000, 1000)

    def test_touching_right_edge_ok(self):
        # Opening whose right edge = panel width is within bounds (inclusive)
        assert opening_within_panel(3000, 2800, 2000, 500, 1000, 1000)

    def test_outside_right(self):
        # WP-102: x=2400, w=800 → right=3200 > 3000
        assert not opening_within_panel(3000, 2600, 2400, 800, 800, 900)

    def test_negative_y(self):
        # WP-107: y=-50
        assert not opening_within_panel(3000, 2600, 1100, -50, 900, 900)

    def test_exactly_at_panel_boundaries(self):
        assert opening_within_panel(1000, 2000, 0, 0, 1000, 2000)


# ── opening_clearances ────────────────────────────────────────────────────────

class TestOpeningClearances:
    def test_exactly_100mm_left(self):
        # WP-108-O1: x=100 → left clearance = exactly 100 mm → compliant
        clears = opening_clearances(3200, 2800, 100, 1000, 800, 1000)
        assert clears["left"] == 100.0

    def test_top_clearance_violation(self):
        # WP-108-O2: y=2000, h=740 → top clearance = 2800-2740 = 60 < 100
        clears = opening_clearances(3200, 2800, 1180, 2000, 900, 740)
        assert clears["top"] == 60.0
        assert clears["top"] < 100.0

    def test_all_clearances_ample(self):
        clears = opening_clearances(3000, 2800, 500, 500, 1000, 1000)
        for v in clears.values():
            assert v >= 100.0


# ── union_area_rectangles ─────────────────────────────────────────────────────

class TestUnionAreaRectangles:
    def test_empty(self):
        assert union_area_rectangles([]) == 0.0

    def test_single(self):
        assert union_area_rectangles([(0, 0, 10, 10)]) == 100.0

    def test_disjoint(self):
        r1 = (0, 0, 10, 10)
        r2 = (20, 20, 30, 30)
        assert union_area_rectangles([r1, r2]) == 200.0

    def test_overlapping(self):
        # Two 10×10 rects sharing a 5×5 corner
        r1 = (0, 0, 10, 10)
        r2 = (5, 5, 15, 15)
        # Union = 100 + 100 − 25 = 175
        assert abs(union_area_rectangles([r1, r2]) - 175.0) < 1e-9

    def test_nested(self):
        outer = (0, 0, 100, 100)
        inner = (25, 25, 75, 75)
        # Union = outer area = 10 000
        assert abs(union_area_rectangles([outer, inner]) - 10_000.0) < 1e-9

    def test_touching_edges_sum(self):
        # Two non-overlapping rects that touch — union = sum
        r1 = (0, 0, 10, 10)
        r2 = (10, 0, 20, 10)
        assert abs(union_area_rectangles([r1, r2]) - 200.0) < 1e-9

    def test_wp103_overlapping_openings_union(self):
        # O1=(600,800,1500,1600), O2=(1200,900,2100,1800)
        # Overlap region: (1200,900,1500,1600) = 300×700 = 210 000
        # Union = 900*800 + 900*900 − 300*700 = 720000 + 810000 − 210000 = 1 320 000
        o1 = rect_bounds(600, 800, 900, 800)
        o2 = rect_bounds(1200, 900, 900, 900)
        area = union_area_rectangles([o1, o2])
        assert abs(area - 1_320_000.0) < 1e-6


# ── round_to_5 ────────────────────────────────────────────────────────────────

class TestRoundTo5:
    def test_already_multiple_of_5(self):
        assert round_to_5(200.0) == 200.0
        assert round_to_5(3200.0) == 3200.0
        assert round_to_5(2795.0) == 2795.0

    def test_round_down(self):
        # 3201 / 5 = 640.2 → floor → 3200
        assert round_to_5(3201.0) == 3200.0

    def test_round_up(self):
        # 3203 / 5 = 640.6 → ceil → 3205
        assert round_to_5(3203.0) == 3205.0

    def test_opening_coord_deviation(self):
        # WP-110 opening coords
        assert round_to_5(997.0) == 995.0   # 997/5=199.4 → 199 → 995
        assert round_to_5(901.0) == 900.0   # 901/5=180.2 → 180 → 900
        assert round_to_5(1207.0) == 1205.0
        assert round_to_5(993.0) == 995.0   # 993/5=198.6 → 199 → 995

    def test_zero(self):
        assert round_to_5(0.0) == 0.0

    def test_negative(self):
        # Edge case: negative values round correctly
        assert round_to_5(-3.0) == -5.0
