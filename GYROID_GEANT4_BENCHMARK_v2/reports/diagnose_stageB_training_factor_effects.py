#!/usr/bin/env python3
"""Training-only architecture/pitch factor diagnostic for Stage-B global observables.

This development diagnostic reads only the Stage-B training bank. It does not
load validation or sealed final-test data. Results are exploratory and are not
an independent performance estimate.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from evaluate_stageB_fixed_window import (
    FEATURES,
    GEOMETRIES,
    global_feature_view,
    load_seed_group,
)

C68_FEATURES = (
    "central68_halfwidth_x_mrad",
    "central68_halfwidth_y_mrad",
)
ROBUST_FEATURES = (
    "central68_halfwidth_x_mrad",
    "central68_halfwidth_y_mrad",
    "mad_scale_x_mrad",
    "mad_scale_y_mrad",
    "median_radial_mrad",
)


def summarize(values: list[float]) -> dict[str, Any]:
    array = np.asarray(values, dtype=float)
    return {
        "n": int(array.size),
        "mean": float(np.mean(array)),
        "sd": float(np.std(array, ddof=1)) if array.size > 1 else None,
        "minimum": float(np.min(array)),
        "maximum": float(np.max(array)),
    }


def grouped_leave_one_seed_out(
    rows: list[dict[str, Any]],
    *,
    label_key: str,
    features: tuple[str, ...],
    seeds: list[int],
) -> dict[str, Any]:
    predictions = []
    labels = sorted({str(row[label_key]) for row in rows})
    for held_seed in seeds:
        training = [row for row in rows if row["seed"] != held_seed]
        testing = [row for row in rows if row["seed"] == held_seed]
        matrix = np.asarray(
            [[row[feature] for feature in features] for row in training],
            dtype=float,
        )
        target = np.asarray([str(row[label_key]) for row in training])
        scale = np.maximum(np.std(matrix, axis=0, ddof=1), 1.0e-6)
        centroids = {
            label: np.mean(matrix[target == label], axis=0)
            for label in labels
        }
        for row in testing:
            observed = np.asarray([row[feature] for feature in features], dtype=float)
            distances = {
                label: float(np.linalg.norm((observed - centroids[label]) / scale))
                for label in labels
            }
            predicted = min(distances, key=distances.get)
            predictions.append(
                {
                    "held_out_seed": held_seed,
                    "geometry": row["geometry"],
                    "actual": str(row[label_key]),
                    "predicted": predicted,
                    "correct": predicted == str(row[label_key]),
                }
            )

    confusion = {
        actual: {
            predicted: sum(
                row["actual"] == actual and row["predicted"] == predicted
                for row in predictions
            )
            for predicted in labels
        }
        for actual in labels
    }
    recall = {
        label: confusion[label][label] / sum(confusion[label].values())
        for label in labels
    }
    return {
        "features": list(features),
        "unit": "complete held-out seed group",
        "correct": sum(row["correct"] for row in predictions),
        "total": len(predictions),
        "confusion_matrix_actual_rows_predicted_columns": confusion,
        "per_class_recall": recall,
        "predictions": predictions,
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

    rows: list[dict[str, Any]] = []
    for seed in seeds:
        group, _ = load_seed_group(args.train_dir, seed)
        empty = group["empty"]
        for geometry in GEOMETRIES:
            values = global_feature_view(
                group["targets"][geometry], empty, "target_minus_empty"
            )
            row = {
                "seed": seed,
                "geometry": geometry,
                "architecture": "network" if geometry.startswith("network") else "sheet",
                "pitch": "4" if geometry.endswith("4") else "8",
            }
            row.update(dict(zip(FEATURES, map(float, values))))
            rows.append(row)

    by_geometry = {}
    for geometry in GEOMETRIES:
        subset = [row for row in rows if row["geometry"] == geometry]
        by_geometry[geometry] = {
            feature: summarize([row[feature] for row in subset])
            for feature in ROBUST_FEATURES
        }

    paired_architecture_differences = {}
    paired_pitch_differences = {}
    for feature in ROBUST_FEATURES:
        arch_values = []
        for seed in seeds:
            seed_rows = [row for row in rows if row["seed"] == seed]
            sheet = [row[feature] for row in seed_rows if row["architecture"] == "sheet"]
            network = [row[feature] for row in seed_rows if row["architecture"] == "network"]
            arch_values.append(float(np.mean(sheet) - np.mean(network)))
        paired_architecture_differences[feature] = summarize(arch_values)

        paired_pitch_differences[feature] = {}
        for architecture in ("network", "sheet"):
            differences = []
            for seed in seeds:
                four = next(
                    row[feature] for row in rows
                    if row["seed"] == seed
                    and row["architecture"] == architecture
                    and row["pitch"] == "4"
                )
                eight = next(
                    row[feature] for row in rows
                    if row["seed"] == seed
                    and row["architecture"] == architecture
                    and row["pitch"] == "8"
                )
                differences.append(float(four - eight))
            paired_pitch_differences[feature][architecture] = summarize(differences)

    architecture_rows = rows
    pitch_rows = {
        architecture: [row for row in rows if row["architecture"] == architecture]
        for architecture in ("network", "sheet")
    }
    factor_checks = {
        "architecture_central68": grouped_leave_one_seed_out(
            architecture_rows,
            label_key="architecture",
            features=C68_FEATURES,
            seeds=seeds,
        ),
        "architecture_robust_spread": grouped_leave_one_seed_out(
            architecture_rows,
            label_key="architecture",
            features=ROBUST_FEATURES,
            seeds=seeds,
        ),
        "pitch_within_architecture": {
            architecture: {
                "central68": grouped_leave_one_seed_out(
                    subset,
                    label_key="pitch",
                    features=C68_FEATURES,
                    seeds=seeds,
                ),
                "robust_spread": grouped_leave_one_seed_out(
                    subset,
                    label_key="pitch",
                    features=ROBUST_FEATURES,
                    seeds=seeds,
                ),
            }
            for architecture, subset in pitch_rows.items()
        },
    }

    result = {
        "schema": "stageB-training-factor-effects-1.0",
        "evidence_layer": "Geant4 detector-hit-derived training data",
        "training_seeds": seeds,
        "validation_data_loaded": False,
        "sealed_final_test_data_loaded": False,
        "global_summary": "Frozen Stage-B target-minus-empty whole-window robust summaries",
        "per_geometry": by_geometry,
        "paired_seed_architecture_differences_sheet_minus_network": paired_architecture_differences,
        "paired_seed_pitch_differences_4mm_minus_8mm": paired_pitch_differences,
        "grouped_leave_one_seed_out_factor_checks": factor_checks,
        "limitations": [
            "Only five independent development seed groups are available.",
            "The feature sets and factor analyses are exploratory, selected after inspecting the development bank.",
            "Leave-one-seed-out results are not independent validation and may be optimistic.",
            "No validation or sealed final-test data are read by this script.",
            "The simulated beam, detector and idealized material model do not establish physical-coupon performance.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(args.output),
        "architecture_central68": {
            "correct": factor_checks["architecture_central68"]["correct"],
            "total": factor_checks["architecture_central68"]["total"],
        },
        "pitch_central68": {
            architecture: {
                "correct": value["central68"]["correct"],
                "total": value["central68"]["total"],
            }
            for architecture, value in factor_checks["pitch_within_architecture"].items()
        },
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
