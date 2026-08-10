"""
Pipeline orchestrator: ingest → normalize → validate → compute → report.

Usage
─────
  python pipeline.py                              # uses bt_eval_dataset_panels.json
  python pipeline.py path/to/panels.json
  python pipeline.py path/to/panels.json --output-dir my_outputs/
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path
from typing import List

from ingest import load_dataset
from normalize import normalize_all
from validate import validate_all
from compute import compute_all
from report import write_outputs
from models import Defect, NormalizedPanel


def run(input_path: "str | Path", output_dir: "str | Path") -> None:
    """Execute the full pipeline and write outputs."""

    # ── 1. Ingest ─────────────────────────────────────────────────────────
    print(f"[1/5] Ingesting  {input_path} …")
    project, raw_panels = load_dataset(input_path)
    print(f"      Project  : {project.name}")
    print(f"      Panels   : {len(raw_panels)} loaded")

    # ── 2. Normalize ──────────────────────────────────────────────────────
    print("[2/5] Normalizing …")
    norm_panels, r1_defects = normalize_all(raw_panels, project)

    # ── 3. Validate ───────────────────────────────────────────────────────
    print("[3/5] Validating …")
    r2_r9_defects = validate_all(norm_panels, project)

    # ── 4. Merge defects & finalize panel statuses ────────────────────────
    all_defects: List[Defect] = r1_defects + r2_r9_defects
    _finalize_statuses(norm_panels, all_defects)

    # ── 5. Compute ────────────────────────────────────────────────────────
    print("[4/5] Computing quantities …")
    quantities = compute_all(norm_panels, project)

    # ── 6. Report ─────────────────────────────────────────────────────────
    print("[5/5] Writing outputs …")
    write_outputs(all_defects, norm_panels, quantities, output_dir)

    # ── Summary ───────────────────────────────────────────────────────────
    _print_summary(norm_panels, all_defects, quantities)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _finalize_statuses(
    panels: List[NormalizedPanel],
    all_defects: List[Defect],
) -> None:
    """
    Update each panel's status based on the full defect set.

    Rules:
      • "rejected"  — stays rejected (R5 missing fields, set in normalize.py)
      • "degraded"  — any defect with severity "error" or "warning"
      • "ok"        — no defects at all
    """
    panels_with_defects = {d.panel_id for d in all_defects}
    for panel in panels:
        if panel.status == "rejected":
            continue
        if panel.id in panels_with_defects:
            panel.status = "degraded"


def _print_summary(
    panels: List[NormalizedPanel],
    defects: List[Defect],
    quantities,
) -> None:
    ok_count       = sum(1 for p in panels if p.status == "ok")
    degraded_count = sum(1 for p in panels if p.status == "degraded")
    rejected_count = sum(1 for p in panels if p.status == "rejected")
    transport_ok   = sum(1 for q in quantities if q.transport_verdict == "transportable")
    transport_no   = sum(1 for q in quantities if q.transport_verdict == "non-transportable")

    rule_counts: dict = defaultdict(int)
    for d in defects:
        rule_counts[d.rule] += 1

    print()
    print("─" * 55)
    print("  Pipeline summary")
    print("─" * 55)
    print(f"  Panels  : {len(panels)} total | "
          f"{ok_count} ok | {degraded_count} degraded | {rejected_count} rejected")
    print(f"  Defects : {len(defects)} total | "
          f"by rule: {dict(sorted(rule_counts.items()))}")
    print(f"  Computed: {len(quantities)} panels | "
          f"{transport_ok} transportable | {transport_no} non-transportable")
    print("─" * 55)


# ── CLI entry point ───────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="BuildTwin panel validation pipeline (Part 1)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="../bt_eval_dataset_panels.json",
        help="Path to the panel dataset JSON",
    )
    parser.add_argument(
        "--output-dir",
        default="../outputs",
        help="Directory to write the three output files",
    )
    args = parser.parse_args()
    run(args.input, args.output_dir)


if __name__ == "__main__":
    main()
