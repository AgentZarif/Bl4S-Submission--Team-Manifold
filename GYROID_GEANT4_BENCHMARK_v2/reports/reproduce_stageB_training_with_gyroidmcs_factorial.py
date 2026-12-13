#!/usr/bin/env python3
"""Run the public GyroidMCS factorial API on Stage-B training hit data only.

The archived Stage-B development artifact has one empty-control run per seed
group, not a pre/post empty pair. For this software/API reproduction only, the
same empty TrackBatch is supplied in both slots. This must not be interpreted
as two independent empty measurements or as an empty-reference drift check.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from gyroidmcs.detector import analyze_architecture_pitch_blocks, reconstruct_hit_only_csv

SEEDS = (202612301, 202612302, 202612303, 202612304, 202612305)
GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.train_dir.is_dir():
        parser.error(f"training directory does not exist: {args.train_dir}")

    blocks: dict[str, Any] = {}
    hashes: dict[str, str] = {}
    for seed in SEEDS:
        seed_label = str(seed)
        empty_path = args.train_dir / "empty" / f"seed-{seed}" / "hits_empty.csv"
        empty = reconstruct_hit_only_csv(empty_path)
        hashes[str(empty_path.relative_to(args.train_dir))] = file_hash(empty_path)

        targets = {}
        for geometry in GEOMETRIES:
            hit_path = (
                args.train_dir / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
            )
            targets[geometry] = reconstruct_hit_only_csv(hit_path)
            hashes[str(hit_path.relative_to(args.train_dir))] = file_hash(hit_path)

        blocks[seed_label] = {
            "empty_pre": empty,
            "empty_post": empty,
            "targets": targets,
        }

    report = analyze_architecture_pitch_blocks(blocks, confidence_level=0.95)
    wrapper = {
        "schema": "stageB-training-gyroidmcs-factorial-reproduction-1.0",
        "evidence_layer": "Geant4 detector-hit-derived Stage-B training data",
        "training_seeds": list(SEEDS),
        "validation_bank_loaded": False,
        "sealed_final_test_data_loaded": False,
        "input_columns_used": ["event", "plane", "x_mm", "y_mm"],
        "truth_or_cad_columns_used": False,
        "source_artifact_sha256": (
            "48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c"
        ),
        "empty_reference_caveat": (
            "The archived Stage-B training cohort has one matched empty run per seed. "
            "That same TrackBatch is passed as both empty_pre and empty_post only to "
            "exercise the new API. It is not two independent empty measurements and "
            "cannot estimate pre/post empty drift."
        ),
        "input_sha256": hashes,
        "factorial_analysis": report,
        "interpretation_limits": [
            "This is API reproduction on a development simulation cohort, not an independent validation.",
            "The five Monte Carlo seed groups are a small sample.",
            "The input has one empty reference per seed, so pre/post empty drift cannot be estimated.",
            "The Stage-B four-class validation gate remains failed.",
            "Simulation results are not physical coupon measurements.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(wrapper, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    for effect in ("architecture", "pitch", "architecture_by_pitch"):
        for axis in ("x", "y"):
            item = report["across_block_contrasts"][effect][axis]
            print(
                f"{effect}/{axis}: mean={item['mean_mrad']:.6f} mrad, "
                f"95% t interval={item['t_interval_mrad']}"
            )
    print(f"Reconstructed {len(hashes)} files; validation and final-test inputs were not loaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
