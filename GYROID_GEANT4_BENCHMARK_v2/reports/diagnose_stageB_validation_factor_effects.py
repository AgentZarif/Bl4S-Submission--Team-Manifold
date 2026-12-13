#!/usr/bin/env python3
"""Evaluate a training-selected architecture/pitch contrast on Stage-B validation seeds.

This is a secondary, post-hoc analysis of the archived Stage-B validation bank.
The feature definitions and 2x2 contrasts are fixed in this script: no model is
fitted, no feature is selected from validation, and no sealed final-test data
are read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import t as student_t

from evaluate_stageB_fixed_window import (
    FEATURES,
    GEOMETRIES,
    global_feature_view,
    load_seed_group,
)

FEATURE_INDEX = {name: index for index, name in enumerate(FEATURES)}
ANALYSIS_FEATURES = {
    "central68_x": "central68_halfwidth_x_mrad",
    "central68_y": "central68_halfwidth_y_mrad",
    "mad_x": "mad_scale_x_mrad",
    "mad_y": "mad_scale_y_mrad",
    "median_radial": "median_radial_mrad",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def summarize(values: list[float], confidence: float = 0.95) -> dict[str, Any]:
    array = np.asarray(values, dtype=float)
    mean = float(np.mean(array))
    sd = float(np.std(array, ddof=1)) if array.size > 1 else None
    if array.size > 1:
        se = sd / float(np.sqrt(array.size))
        critical = float(student_t.ppf((1.0 + confidence) / 2.0, df=array.size - 1))
        interval = [mean - critical * se, mean + critical * se]
    else:
        interval = [None, None]
    return {
        "n_independent_seed_groups": int(array.size),
        "mean": mean,
        "sample_standard_deviation": sd,
        "nominal_t_interval_level": confidence,
        "nominal_t_interval": interval,
        "seed_group_values": [float(value) for value in array],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validation-dir", type=Path, required=True)
    parser.add_argument(
        "--validation-seeds",
        type=int,
        nargs="+",
        default=[202612306, 202612307, 202612308],
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    seeds = sorted(set(args.validation_seeds))
    if len(seeds) < 2:
        parser.error("at least two distinct validation seed groups are required")
    if not args.validation_dir.is_dir():
        parser.error(f"validation directory does not exist: {args.validation_dir}")

    records: dict[int, dict[str, float]] = {}
    input_hashes: dict[str, str] = {}
    for seed in seeds:
        group, _ = load_seed_group(args.validation_dir, seed)
        empty = group["empty"]
        records[seed] = {}
        for geometry in GEOMETRIES:
            values = global_feature_view(
                group["targets"][geometry],
                empty,
                "target_minus_empty",
            )
            for alias, feature_name in ANALYSIS_FEATURES.items():
                records[seed][f"{geometry}:{alias}"] = float(
                    values[FEATURE_INDEX[feature_name]]
                )

        files = [
            args.validation_dir / "empty" / f"seed-{seed}" / "hits_empty.csv",
            *[
                args.validation_dir / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
                for geometry in GEOMETRIES
            ],
        ]
        for path in files:
            input_hashes[str(path.relative_to(args.validation_dir))] = sha256_file(path)

    effects: dict[str, Any] = {}
    for alias in ANALYSIS_FEATURES:
        architecture = []
        pitch = []
        interaction = []
        for seed in seeds:
            values = records[seed]
            n4 = values[f"network4:{alias}"]
            n8 = values[f"network8:{alias}"]
            s4 = values[f"sheet4:{alias}"]
            s8 = values[f"sheet8:{alias}"]
            architecture.append(((s4 + s8) - (n4 + n8)) / 2.0)
            pitch.append(((n4 + s4) - (n8 + s8)) / 2.0)
            interaction.append((s4 - s8) - (n4 - n8))

        effects[alias] = {
            "architecture_sheet_minus_network": summarize(architecture),
            "pitch_4mm_minus_8mm": summarize(pitch),
            "architecture_by_pitch_interaction": summarize(interaction),
        }

    result = {
        "schema": "stageB-validation-factor-effects-review-1.0",
        "evidence_layer": "Geant4 detector-hit-derived Stage-B validation data",
        "cohort": "three archived Stage-B validation seed groups",
        "validation_seeds": seeds,
        "training_bank_loaded": False,
        "sealed_final_test_data_loaded": False,
        "model_fitted": False,
        "feature_selection_on_validation": False,
        "input_columns_used": ["event", "plane", "x_mm", "y_mm"],
        "global_representation": "fixed seven-feature whole-window target-minus-empty robust summaries",
        "predefined_feature_subset": ANALYSIS_FEATURES,
        "factor_contrasts": {
            "architecture": "mean(sheet4, sheet8) - mean(network4, network8)",
            "pitch": "mean(network4, sheet4) - mean(network8, sheet8)",
            "interaction": "(sheet4 - sheet8) - (network4 - network8)",
        },
        "per_seed_observations": {
            str(seed): records[seed] for seed in seeds
        },
        "effects": effects,
        "input_sha256": input_hashes,
        "interpretation_limits": [
            "This is a post-hoc secondary analysis of a cohort already used for the Stage-B four-class validation.",
            "The architecture/pitch feature subset was selected using the training bank, not this validation bank, but the analysis was not prospectively preregistered before validation data collection.",
            "Only three independent validation seed groups are available; nominal t intervals are extremely imprecise and rely on strong small-sample assumptions.",
            "These are Geant4 simulation results under assumed beam, detector and idealized PLA settings, not physical measurements.",
            "The failed Stage-B four-class gate remains failed; this analysis does not validate the four-class classifier.",
            "No sealed final-test seed groups are read.",
        ],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    for alias, effect in effects.items():
        item = effect["architecture_sheet_minus_network"]
        print(
            f"{alias}: architecture mean={item['mean']:.6f} mrad, "
            f"95% nominal t interval={item['nominal_t_interval']}"
        )
    print(f"Hashed {len(input_hashes)} validation hit CSV files.")
    print("No model fit; no training bank; no sealed final-test inputs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
