"""
Report stage: serialize all pipeline outputs to JSON files.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from models import Defect, NormalizedPanel, Quantities


def write_outputs(
    defects: List[Defect],
    panels: List[NormalizedPanel],
    quantities: List[Quantities],
    output_dir: "str | Path",
) -> None:
    """Write the three required output files to *output_dir*."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    _write_json(out / "validation_report.json", [d.to_dict() for d in defects])
    _write_json(out / "normalized_panels.json", [p.to_dict() for p in panels])
    _write_json(out / "quantities.json",        [q.to_dict() for q in quantities])

    print(f"\n✓ Outputs written to: {out.resolve()}/")
    print(f"  • validation_report.json  — {len(defects)} defect(s)")
    print(f"  • normalized_panels.json  — {len(panels)} panel(s)")
    print(f"  • quantities.json         — {len(quantities)} computed panel(s)")


def _write_json(path: Path, data) -> None:
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
