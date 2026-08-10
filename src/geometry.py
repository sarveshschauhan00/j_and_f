"""
Geometric utility functions for panel validation and quantity computation.
All functions operate on axis-aligned rectangles represented as
(left, bottom, right, top) tuples, or as (x, y, w, h) origin+size pairs.
No external dependencies required.
"""
from __future__ import annotations


# ── Rectangle helpers ─────────────────────────────────────────────────────────

def rect_bounds(x: float, y: float, w: float, h: float) -> tuple:
    """Convert (x, y, w, h) origin+size to (left, bottom, right, top) bounds."""
    return (x, y, x + w, y + h)


def rects_overlap(r1: tuple, r2: tuple) -> bool:
    """
    Return True if two rectangles share interior area.
    Touching edges (zero-area intersection) do NOT count as overlap.
    Each rect: (left, bottom, right, top).
    """
    l1, b1, r1_, t1 = r1
    l2, b2, r2_, t2 = r2
    return l1 < r2_ and r1_ > l2 and b1 < t2 and t1 > b2


def rect_contains_point(rect: tuple, px: float, py: float) -> bool:
    """
    Return True if point (px, py) lies strictly inside rect.
    Points on the boundary are NOT considered inside.
    rect: (left, bottom, right, top).
    """
    l, b, r, t = rect
    return l < px < r and b < py < t


# ── Panel-specific geometry ───────────────────────────────────────────────────

def opening_within_panel(
    panel_w: float, panel_h: float,
    ox: float, oy: float, ow: float, oh: float,
) -> bool:
    """Return True if opening lies fully within the panel outline (inclusive of edges)."""
    return ox >= 0 and oy >= 0 and ox + ow <= panel_w and oy + oh <= panel_h


def opening_clearances(
    panel_w: float, panel_h: float,
    ox: float, oy: float, ow: float, oh: float,
) -> dict:
    """
    Return clearances (mm) from each opening edge to the nearest panel edge.
    Keys: 'left', 'right', 'bottom', 'top'.
    A value < 100 triggers R4.
    """
    return {
        "left":   ox,
        "right":  panel_w - (ox + ow),
        "bottom": oy,
        "top":    panel_h - (oy + oh),
    }


# ── Union area (for net-area calculation) ─────────────────────────────────────

def union_area_rectangles(rects: list) -> float:
    """
    Compute the area of the union of axis-aligned rectangles using
    coordinate-compression sweep.  Handles overlapping rects correctly.
    Each rect: (left, bottom, right, top).
    Returns 0.0 for an empty list.
    """
    if not rects:
        return 0.0

    xs = sorted({x for r in rects for x in (r[0], r[2])})
    ys = sorted({y for r in rects for y in (r[1], r[3])})

    total = 0.0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            # Centre of this cell — used to test membership in any rect
            cx = (xs[i] + xs[i + 1]) / 2
            cy = (ys[j] + ys[j + 1]) / 2
            cell_w = xs[i + 1] - xs[i]
            cell_h = ys[j + 1] - ys[j]
            for (l, b, r, t) in rects:
                if l <= cx <= r and b <= cy <= t:
                    total += cell_w * cell_h
                    break
    return total


# ── Fabrication rounding ──────────────────────────────────────────────────────

def round_to_5(value: float) -> float:
    """Round *value* to the nearest 5 mm (R8).  Returns a float."""
    return float(round(value / 5) * 5)
