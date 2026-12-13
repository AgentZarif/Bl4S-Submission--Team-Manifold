#!/usr/bin/env python3
"""Reproduce the fixed Stage-B validation factor contrasts with GyroidMCS.

This script reads only the three historical Stage-B validation seed groups.
The cohort was already used in the Stage-B classifier validation, so this is
a post-hoc software-reproduction check, not prospective validation. No model
is fitted, no threshold is optimized, and the sealed final-test seeds are
never read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from gyroidmcs.detector import analyze_architecture_pitch_blocks, reconstruct_hit_only_csv

SEEDS = (202612306, 202612307, 202612308)
GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validation-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.validation_dir.is_dir():
        parser.error(f"validation directory does not exist: {args.validation_dir}")

    blocks: dict[str, Any] = {}
    hashes: dict[str, str] = {}
    for seed in SEEDS:
        empty_path = (
            args.validation_dir / "empty" / f"seed-{seed}" / "hits_empty.csv"
        )
        empty = reconstruct_hit_only_csv(empty_path)
        hashes[str(empty_path.relative_to(args.validation_dir))] = file_hash(empty_path)

        targets = {}
        for geometry in GEOMETRIES:
            hit_path = (
                args.validation_dir
                / "targets"
                / geometry
                / f"seed-{seed}"
                / "hits_target.csv"
            )
            targets[geometry] = reconstruct_hit_only_csv(hit_path)
            hashes[str(hit_path.relative_to(args.validation_dir))] = file_hash(hit_path)

        blocks[str(seed)] = {
            "empty_pre": empty,
            "empty_post": empty,
            "targets": targets,
        }

    report = analyze_architecture_pitch_blocks(blocks, confidence_level=0.95)
    wrapper = {
        "schema": "stageB-validation-gyroidmcs-factorial-reproduction-1.0",
        "evidence_layer": "Geant4 detector-hit-derived Stage-B validation data",
        "cohort": "three already-used validation seed groups",
        "validation_seeds": list(SEEDS),
        "training_bank_loaded": False,
        "sealed_final_test_data_loaded": False,
        "model_fitted": False,
        "feature_selection_on_validation": False,
        "input_columns_used": ["event", "plane", "x_mm", "y_mm"],
        "truth_or_cad_columns_used": False,
        "source_artifact_sha256": (
            "48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c"
        ),
        "empty_reference_caveat": (
            "The archived Stage-B validation cohort has one empty-control run per seed. "
            "That same TrackBatch is supplied as both empty_pre and empty_post solely to "
            "reproduce the frozen contrast with the new API. This is not two independent "
            "empty measurements and cannot estimate pre/post empty drift."
        ),
        "input_sha256": hashes,
        "factorial_analysis": report,
        "interpretation_limits": [
            "This is post-hoc software reproduction on a cohort already used in the Stage-B classifier validation.",
            "No model is fitted and no feature is selected or threshold optimized using the validation cohort.",
            "Only three independent seed groups are available.",
            "The same historical empty-reference run is duplicated in the input contract; no drift estimate is possible.",
            "The Stage-B four-class validation gate remains failed (10/12 overall; sheet-4 recall 1/3).",
            "Simulation is not physical coupon measurement.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(wrapper, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    for axis in ("x", "y"):
        value = report["across_block_contrasts"]["architecture"][axis]
        print(
            f"architecture/{axis}: mean={value['mean_mrad']:.6f} mrad, "
            f"95% t interval={value['t_interval_mrad']}"
        )
    for axis in ("x", "y"):
        value = report["across_block_contrasts"]["pitch"][axis]
        print(
            f"pitch/{axis}: mean={value['mean_mrad']:.6f} mrad, "
            f"95% t interval={value['t_interval_mrad']}"
        )
    print("Reconstructed 15 validation hit files.")
    print("No training bank or sealed final-test data was loaded.")
    print("This is a post-hoc reproduction, not prospective validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
