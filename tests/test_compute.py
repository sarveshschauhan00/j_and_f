"""
Tests for compute.py — gross area, net area (including overlap), volume,
weight, and transport verdict (R10).

Covers the boundary cases required by the brief:
  • bounds (WP-109 mega-panel non-transportable)
  • net area with overlapping openings (union, not sum)
  • invalid opening excluded from net area
  • exactly 3 600 mm height → transportable
  • exactly 12 000 kg weight → transportable
"""
import pytest

from models import NormalizedOpening, NormalizedPanel, ProjectMeta
from compute import compute_panel, compute_all


PROJECT = ProjectMeta(
    code="TEST",
    name="Test Project",
    units="mm",
    concrete_density_kg_m3=2500,
    allowed_concrete_grades=["C30/37", "C35/45", "C40/50"],
)


def make_panel(**kwargs) -> NormalizedPanel:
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
        fabrication={},
    )
    defaults.update(kwargs)
    return NormalizedPanel(**defaults)


# ── Gross area ────────────────────────────────────────────────────────────────

class TestGrossArea:
    def test_wp101(self):
        # 3200 × 2800 = 8 960 000 mm² = 8.96 m²
        panel = make_panel(width=3200.0, height=2800.0, thickness=200.0)
        q = compute_panel(panel, PROJECT)
        assert abs(q.gross_area_m2 - 8.96) < 1e-6

    def test_unit_square(self):
        # 1000 × 1000 mm = 1.0 m²
        panel = make_panel(width=1000.0, height=1000.0, thickness=100.0)
        q = compute_panel(panel, PROJECT)
        assert abs(q.gross_area_m2 - 1.0) < 1e-9


# ── Net area ──────────────────────────────────────────────────────────────────

class TestNetArea:
    def test_no_openings_net_equals_gross(self):
        panel = make_panel()
        q = compute_panel(panel, PROJECT)
        assert abs(q.net_area_m2 - q.gross_area_m2) < 1e-9

    def test_single_opening(self):
        # WP-101: 3200×2800 panel, 1200×1000 opening
        panel = make_panel(
            width=3200.0, height=2800.0,
            openings=[NormalizedOpening("O1", "window", 1000, 900, 1200, 1000)],
        )
        q = compute_panel(panel, PROJECT)
        opening_m2 = 1200 * 1000 * 1e-6   # 1.2 m²
        assert abs(q.net_area_m2 - (8.96 - 1.2)) < 1e-6

    def test_overlapping_openings_use_union_not_sum(self):
        # O1=(600,800,1500,1600) area=720000; O2=(1200,900,2100,1800) area=810000
        # Overlap=(1200,900,1500,1600)=210000; union=1 320 000 mm²
        panel = make_panel(
            width=3400.0, height=2700.0, thickness=200.0,
            openings=[
                NormalizedOpening("O1", "window", 600, 800, 900, 800),
                NormalizedOpening("O2", "window", 1200, 900, 900, 900),
            ],
        )
        q = compute_panel(panel, PROJECT)
        union_m2 = 1_320_000 * 1e-6   # 1.32 m²
        gross_m2  = 3400 * 2700 * 1e-6
        expected_net = gross_m2 - union_m2
        assert abs(q.net_area_m2 - expected_net) < 1e-6

        # Verify it is NOT sum (which would be 1.53 m²)
        sum_m2 = (720_000 + 810_000) * 1e-6
        assert abs(q.net_area_m2 - (gross_m2 - sum_m2)) > 1e-6

    def test_invalid_opening_excluded(self):
        # geometry_valid=False → excluded from net area deduction
        panel = make_panel(openings=[
            NormalizedOpening("O1", "window", 500, 500, 1000, 1000, geometry_valid=False),
        ])
        q = compute_panel(panel, PROJECT)
        assert abs(q.net_area_m2 - q.gross_area_m2) < 1e-9


# ── Volume and weight ─────────────────────────────────────────────────────────

class TestVolumeAndWeight:
    def test_simple_panel_no_openings(self):
        # 1000 × 1000 × 200 mm = 0.2 m³ = 500 kg
        panel = make_panel(width=1000.0, height=1000.0, thickness=200.0)
        q = compute_panel(panel, PROJECT)
        assert abs(q.volume_m3 - 0.2) < 1e-6
        assert abs(q.weight_kg - 500.0) < 1e-3

    def test_wp101_weight(self):
        # net = 8.96 − 1.2 = 7.76 m²; vol = 7.76 × 0.20 = 1.552 m³; wt = 3880 kg
        panel = make_panel(
            width=3200.0, height=2800.0, thickness=200.0,
            openings=[NormalizedOpening("O1", "window", 1000, 900, 1200, 1000)],
        )
        q = compute_panel(panel, PROJECT)
        assert abs(q.weight_kg - 3880.0) < 1e-1

    def test_wp109_weight(self):
        # 12500×3500×250 panel with two openings
        # net = 43.75 − (2.88 + 2.16) = 38.71 m²
        # vol = 38.71 × 0.25 = 9.6775 m³; wt = 24 193.75 kg
        panel = make_panel(
            width=12500.0, height=3500.0, thickness=250.0,
            openings=[
                NormalizedOpening("O1", "door",   2000, 150, 1200, 2400),
                NormalizedOpening("O2", "window", 6000, 1200, 1800, 1200),
            ],
        )
        q = compute_panel(panel, PROJECT)
        assert abs(q.net_area_m2 - 38.71) < 1e-3
        assert abs(q.weight_kg - 24193.75) < 1e-1


# ── Transport verdict (R10) ───────────────────────────────────────────────────

class TestTransportVerdict:
    def test_light_panel_transportable(self):
        panel = make_panel(width=1000.0, height=1000.0, thickness=100.0)
        q = compute_panel(panel, PROJECT)
        assert q.transport_verdict == "transportable"

    def test_too_heavy_non_transportable(self):
        # WP-109: 24 000+ kg
        panel = make_panel(
            width=12500.0, height=3500.0, thickness=250.0,
            openings=[
                NormalizedOpening("O1", "door",   2000, 150, 1200, 2400),
                NormalizedOpening("O2", "window", 6000, 1200, 1800, 1200),
            ],
        )
        q = compute_panel(panel, PROJECT)
        assert q.transport_verdict == "non-transportable"
        assert q.weight_kg > 12_000

    def test_too_tall_non_transportable(self):
        # Height > 3600 mm → non-transportable regardless of weight
        panel = make_panel(width=500.0, height=4000.0, thickness=50.0)
        q = compute_panel(panel, PROJECT)
        assert q.transport_verdict == "non-transportable"

    def test_exactly_3600mm_height_transportable(self):
        # Boundary: exactly 3600 mm is transportable (≤ 3600)
        panel = make_panel(width=1000.0, height=3600.0, thickness=100.0)
        q = compute_panel(panel, PROJECT)
        # weight = 1*3.6*0.1*2500 = 900 kg → well under limit
        assert q.transport_verdict == "transportable"

    def test_exactly_12000kg_transportable(self):
        # Boundary: exactly 12 000 kg is transportable (≤ 12 000)
        # weight = net_vol * 2500 = 12000 → net_vol = 4.8 m³
        # Use 1000×1000mm panel, thickness T mm: vol = 1*1*T/1000 = T/1000 m³
        # T = 4.8 * 1000 = 4800 mm → ok for test
        # net = 1*1 = 1 m² (no openings), vol = 1*4.8 = 4.8 m³, weight = 12000 kg
        panel = make_panel(width=1000.0, height=1000.0, thickness=4800.0)
        q = compute_panel(panel, PROJECT)
        assert abs(q.weight_kg - 12_000.0) < 1e-3
        assert q.transport_verdict == "transportable"

    def test_rejected_panel_not_in_output(self):
        p_ok       = make_panel(id="WP-001", status="ok")
        p_rejected = make_panel(id="WP-002", status="rejected", thickness=None)
        quantities = compute_all([p_ok, p_rejected], PROJECT)
        panel_ids = {q.panel_id for q in quantities}
        assert "WP-001" in panel_ids
        assert "WP-002" not in panel_ids
