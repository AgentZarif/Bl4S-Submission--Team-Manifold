#!/usr/bin/env python3
"""Training-only repeatability audit for Stage-B spatial detector maps.

This script deliberately reads only the training bank. It does not load the
Stage-B validation bank or the sealed final-test seed groups.
Run from the repository root:

python -m pip install -e .
python GYROID_GEANT4_BENCHMARK_v2/reports/diagnose_stageB_training_repeatability.py \
  --train-dir /path/to/stageb-artifact/training \
  --output stageb_training_repeatability.json
"""
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np

from gyroidmcs.detector import summarize_map_repeatability

from evaluate_stageB_fixed_window import (
    FEATURES,
    GEOMETRIES,
    build_templates,
    classify_one,
    correlation,
    feature_view,
    load_seed_group,
)


def summarize(values: list[float]) -> dict[str, Any]:
    array = np.asarray(values, dtype=float)
    if array.size == 0:
        return {"n": 0, "mean": None, "median": None, "sd": None}
    return {
        "n": int(array.size),
        "mean": float(np.mean(array)),
        "median": float(np.median(array)),
        "sd": float(np.std(array, ddof=0)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument(
        "--training-seeds",
        type=int,
        nargs="+",
        default=[202612301, 202612302, 202612303, 202612304, 202612305],
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    seeds = sorted(set(args.training_seeds))
    if len(seeds) < 3:
        parser.error("at least three distinct training seeds are required")
    if not args.train_dir.is_dir():
        parser.error(f"training directory does not exist: {args.train_dir}")

    bank = {seed: load_seed_group(args.train_dir, seed)[0] for seed in seeds}

    repeatability_samples = {}
    coverage: dict[str, dict[str, int]] = {}
    for geometry in GEOMETRIES:
        repeatability_samples[geometry] = []
        coverage[geometry] = {}
        for seed in seeds:
            metrics, mask = feature_view(
                bank[seed]["targets"][geometry],
                bank[seed]["empty"],
                "target_minus_empty",
            )
            coverage[geometry][str(seed)] = int(mask.sum())
            repeatability_samples[geometry].append(
                {
                    feature: np.where(mask, metrics[feature], np.nan)
                    for feature in FEATURES
                }
            )

    # Use the public GyroidMCS API on the actual Stage-B training maps.
    repeatability = summarize_map_repeatability(
        repeatability_samples,
        min_common_cells=8,
    )

    loo_rows = []
    for held_out_seed in seeds:
        training = {seed: bank[seed] for seed in seeds if seed != held_out_seed}
        templates = build_templates(training, "target_minus_empty")
        for actual in GEOMETRIES:
            observed, mask = feature_view(
                bank[held_out_seed]["targets"][actual],
                bank[held_out_seed]["empty"],
                "target_minus_empty",
            )
            prediction = classify_one(observed, mask, templates)
            loo_rows.append(
                {
                    "held_out_seed": held_out_seed,
                    "actual": actual,
                    "predicted": prediction["predicted"],
                    "correct": prediction["predicted"] == actual,
                    "score_margin": prediction["top_minus_runner_up_margin"],
                }
            )

    confusion = {
        actual: {
            predicted: sum(
                row["actual"] == actual and row["predicted"] == predicted
                for row in loo_rows
            )
            for predicted in GEOMETRIES
        }
        for actual in GEOMETRIES
    }
    recalls = {
        geometry: confusion[geometry][geometry] / len(seeds)
        for geometry in GEOMETRIES
    }

    result = {
        "schema": "stageB-training-repeatability-audit-1.0",
        "evidence_layer": "Geant4 detector-hit-derived training data",
        "training_seeds": seeds,
        "validation_data_loaded": False,
        "sealed_final_test_data_loaded": False,
        "map_definition": "Frozen Stage-B target-minus-empty seven-feature spatial maps",
        "repeatability": repeatability,
        "valid_cell_coverage": coverage,
        "leave_one_seed_group_out": {
            "unit": "one complete seed group",
            "predictions": loo_rows,
            "confusion_matrix_actual_rows_predicted_columns": confusion,
            "per_class_recall": recalls,
            "correct": sum(row["correct"] for row in loo_rows),
            "total": len(loo_rows),
        },
        "limitations": [
            "Only five independent training seed groups are available.",
            "Pairwise correlations share seed maps and are not independent samples.",
            "The summaries are descriptive and are not confidence intervals.",
            "This is a development-bank diagnostic, not independent validation.",
            "The result does not identify whether weak repeatability is due to geometry, statistics, alignment, beam modelling, or the chosen observables.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "loo_correct": result["leave_one_seed_group_out"]["correct"],
        "loo_total": result["leave_one_seed_group_out"]["total"],
        "per_class_recall": recalls,
        "mean_repeatability": {
            geometry: repeatability["classes"][geometry]["within_class_mean_across_features"]["mean"]
            for geometry in GEOMETRIES
        },
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
