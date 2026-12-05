#!/usr/bin/env python3
"""Locked Stage-C evaluator for fresh validation seed groups.

Fits templates/scales from the five original Stage-B training seed groups
only, then evaluates the new seed bank exactly once. It reads hit coordinates
only via the training classifier's loader. Geant4 truth fields are not read.
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any

import numpy as np

import amplitude_aware_training_cv as candidate

TRAINING_SEEDS = (202612301, 202612302, 202612303, 202612304, 202612305)
VALIDATION_SEEDS = tuple(range(202612319, 202612329))
N_BOOTSTRAP = 10_000
N_PERMUTATIONS = 10_000
BOOTSTRAP_SEED = 202612329
PERMUTATION_SEED = 202612330


def score_validation(
    training: dict[int, dict[str, Any]],
    validation: dict[int, dict[str, Any]],
    representation: str,
) -> dict[str, Any]:
    templates, training_views = candidate.fit_templates(training, representation)
    scales = candidate.fit_feature_scales(training_views)
    rows: list[dict[str, Any]] = []

    for seed in sorted(validation):
        sample = validation[seed]
        for actual in candidate.GEOMETRIES:
            observed, mask = candidate.feature_view(
                sample["targets"][actual], sample["empty"], representation
            )
            scores = candidate.score_standardized_distance(
                observed, mask, templates, scales
            )
            ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
            valid_by_candidate = {}
            for class_name in candidate.GEOMETRIES:
                counts = []
                for feature in candidate.FEATURES:
                    template, template_mask = templates[class_name][feature]
                    valid = (
                        mask & template_mask
                        & np.isfinite(observed[feature])
                        & np.isfinite(template)
                    )
                    counts.append(int(valid.sum()))
                valid_by_candidate[class_name] = counts
            rows.append({
                "seed": int(seed),
                "actual": actual,
                "predicted": ranked[0][0],
                "correct": ranked[0][0] == actual,
                "scores": scores,
                "top_minus_runner_up_score_margin": float(ranked[0][1] - ranked[1][1]),
                "observed_valid_cells": int(mask.sum()),
                "observed_missing_cells": int(mask.size - mask.sum()),
                "template_valid_cells_per_feature_by_candidate": valid_by_candidate,
                "complete_tracks_in_window": int(sample["targets"][actual]["tracks"]),
            })

    summary = summarize(rows)
    summary["fold_feature_scales_from_training_bank_only"] = scales
    summary["fold_predictions"] = rows
    return summary


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    matrix = [[0 for _ in candidate.GEOMETRIES] for _ in candidate.GEOMETRIES]
    for row in rows:
        matrix[candidate.GEOMETRIES.index(row["actual"])][
            candidate.GEOMETRIES.index(row["predicted"])
        ] += 1

    recall = {}
    precision = {}
    for i, geometry in enumerate(candidate.GEOMETRIES):
        actual_total = sum(matrix[i])
        predicted_total = sum(matrix[r][i] for r in range(len(candidate.GEOMETRIES)))
        recall[geometry] = matrix[i][i] / actual_total if actual_total else 0.0
        precision[geometry] = matrix[i][i] / predicted_total if predicted_total else 0.0

    per_seed = {}
    for seed in sorted({int(row["seed"]) for row in rows}):
        group = [row for row in rows if int(row["seed"]) == seed]
        correct = sum(int(row["correct"]) for row in group)
        per_seed[str(seed)] = {
            "correct": correct,
            "total": len(group),
            "accuracy": correct / len(group) if group else 0.0,
        }

    correct = sum(int(row["correct"]) for row in rows)
    total = len(rows)
    accuracy = correct / total if total else 0.0
    balanced_accuracy = float(np.mean(list(recall.values()))) if recall else 0.0
    group_accuracies = np.asarray(
        [per_seed[seed]["accuracy"] for seed in sorted(per_seed)], dtype=float
    )

    bootstrap_rng = np.random.default_rng(BOOTSTRAP_SEED)
    bootstrap_values = np.empty(N_BOOTSTRAP, dtype=float)
    for index in range(N_BOOTSTRAP):
        sampled = bootstrap_rng.choice(
            group_accuracies, size=len(group_accuracies), replace=True
        )
        bootstrap_values[index] = float(np.mean(sampled))
    bootstrap_interval = np.quantile(bootstrap_values, [0.025, 0.975]).tolist()

    predicted_by_seed = {
        seed: [
            next(row["predicted"] for row in rows
                 if str(row["seed"]) == seed and row["actual"] == geometry)
            for geometry in candidate.GEOMETRIES
        ]
        for seed in sorted(per_seed)
    }
    permutation_rng = np.random.default_rng(PERMUTATION_SEED)
    labels = np.asarray(candidate.GEOMETRIES, dtype=object)
    exceed = 0
    for _ in range(N_PERMUTATIONS):
        hits = 0
        for seed in sorted(predicted_by_seed):
            permuted_labels = permutation_rng.permutation(labels)
            hits += sum(
                prediction == true_label
                for prediction, true_label in zip(
                    predicted_by_seed[seed], permuted_labels
                )
            )
        if hits / total >= accuracy:
            exceed += 1
    permutation_p = (exceed + 1) / (N_PERMUTATIONS + 1)

    margins = [float(row["top_minus_runner_up_score_margin"]) for row in rows]
    min_recall = min(recall.values()) if recall else 0.0
    gates = {
        "overall_accuracy": {"threshold": 0.80, "observed": accuracy, "pass": accuracy >= 0.80},
        "balanced_accuracy": {
            "threshold": 0.75,
            "observed": balanced_accuracy,
            "pass": balanced_accuracy >= 0.75,
        },
        "every_class_recall": {
            "threshold": 0.70,
            "observed_minimum": min_recall,
            "per_class": recall,
            "pass": all(value >= 0.70 for value in recall.values()),
        },
        "seed_group_bootstrap_lower_95": {
            "threshold_exclusive": 0.25,
            "observed": float(bootstrap_interval[0]),
            "interval": bootstrap_interval,
            "pass": bootstrap_interval[0] > 0.25,
        },
        "within_seed_label_permutation": {
            "threshold_exclusive": 0.05,
            "observed_p": permutation_p,
            "permutations": N_PERMUTATIONS,
            "rng_seed": PERMUTATION_SEED,
            "pass": permutation_p < 0.05,
        },
    }
    return {
        "correct": correct,
        "total": total,
        "accuracy": accuracy,
        "balanced_accuracy": balanced_accuracy,
        "confusion_matrix_actual_rows_predicted_columns": matrix,
        "class_order": list(candidate.GEOMETRIES),
        "per_class_recall": recall,
        "per_class_precision": precision,
        "per_seed_group_accuracy": per_seed,
        "score_margin": {
            "minimum": min(margins) if margins else None,
            "median": statistics.median(margins) if margins else None,
            "maximum": max(margins) if margins else None,
        },
        "valid_cell_coverage": {
            "minimum_observed": min((row["observed_valid_cells"] for row in rows), default=0),
            "maximum_observed": max((row["observed_valid_cells"] for row in rows), default=0),
            "maximum_missing": max((row["observed_missing_cells"] for row in rows), default=128),
        },
        "complete_tracks_in_window": {
            "minimum": min((row["complete_tracks_in_window"] for row in rows), default=0),
            "maximum": max((row["complete_tracks_in_window"] for row in rows), default=0),
        },
        "bootstrap": {
            "resampling_unit": "complete seed group",
            "resamples": N_BOOTSTRAP,
            "rng_seed": BOOTSTRAP_SEED,
            "accuracy_interval_95_percent": bootstrap_interval,
        },
        "permutation": {
            "null": "Within each seed group, randomly permute its four class labels while keeping the four predictions fixed",
            "permutations": N_PERMUTATIONS,
            "rng_seed": PERMUTATION_SEED,
            "p_value_upper_tail": permutation_p,
        },
        "acceptance_gates": gates,
        "gate_pass": all(item["pass"] for item in gates.values()),
    }


def build_console_summary(output: dict[str, Any]) -> dict[str, Any]:
    primary = output["primary_target_minus_empty"]
    sensitivity = output["sensitivity_target_only"]
    return {
        "primary": {
            "correct": primary["correct"],
            "total": primary["total"],
            "accuracy": primary["accuracy"],
            "balanced_accuracy": primary["balanced_accuracy"],
            "per_class_recall": primary["per_class_recall"],
            "gate_pass": primary["gate_pass"],
            "gates": primary["acceptance_gates"],
        },
        "target_only_sensitivity": {
            "correct": sensitivity["correct"],
            "total": sensitivity["total"],
            "accuracy": sensitivity["accuracy"],
            "per_class_recall": sensitivity["per_class_recall"],
        },
        "fresh_validation_gate_pass": output["fresh_validation_gate_pass"],
        "eligible_for_final_test_review": output["eligible_for_final_test_review"],
        "final_test_automatically_dispatched": output["final_test_automatically_dispatched"],
    }


def load_partition(root: Path, seeds: tuple[int, ...]) -> tuple[dict[int, Any], dict[str, Any]]:
    data: dict[int, Any] = {}
    audit: dict[str, Any] = {}
    for seed in seeds:
        data[seed], audit[str(seed)] = candidate.load_seed_group(root, seed)
    return data, audit


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--training-dir", type=Path, required=True)
    parser.add_argument("--validation-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--training-seeds", type=int, nargs="+", default=list(TRAINING_SEEDS))
    parser.add_argument("--validation-seeds", type=int, nargs="+", default=list(VALIDATION_SEEDS))
    args = parser.parse_args()

    training_seeds = tuple(args.training_seeds)
    validation_seeds = tuple(args.validation_seeds)
    if training_seeds != TRAINING_SEEDS:
        raise SystemExit(f"Training seeds must be exactly {list(TRAINING_SEEDS)}")
    if validation_seeds != VALIDATION_SEEDS:
        raise SystemExit(f"Validation seeds must be exactly {list(VALIDATION_SEEDS)}")
    if set(training_seeds) & set(validation_seeds):
        raise SystemExit("Training and fresh-validation seeds must be disjoint")

    training, training_audit = load_partition(args.training_dir, training_seeds)
    validation, validation_audit = load_partition(args.validation_dir, validation_seeds)

    primary = score_validation(training, validation, "target_minus_empty")
    sensitivity = score_validation(training, validation, "target_only")
    output = {
        "schema": "stageC-amplitude-aware-fresh-validation-1.0",
        "status": "fresh_validation_evaluated_once",
        "training_seeds": list(training_seeds),
        "validation_seeds": list(validation_seeds),
        "training_partition_audit": training_audit,
        "validation_partition_audit": validation_audit,
        "classifier": {
            "name": "amplitude_aware_standardized_pixelwise_distance",
            "primary_representation": "target_minus_empty",
            "sensitivity_representation": "target_only",
            "features": list(candidate.FEATURES),
            "map_window_mm": {"x": [-8, 8], "y": [-4, 4]},
            "bin_width_mm": 1,
            "minimum_tracks_per_cell": 5,
            "registration": "fixed_origin_no_registration",
            "training_fit_only": True,
            "truth_fields_used": False,
        },
        "primary_target_minus_empty": primary,
        "sensitivity_target_only": sensitivity,
        "fresh_validation_gate_pass": bool(primary["gate_pass"]),
        "eligible_for_final_test_review": bool(primary["gate_pass"]),
        "final_test_automatically_dispatched": False,
        "interpretation_limit": (
            "A passing gate supports only simulation-level discrimination of this predefined four-member library "
            "under the frozen scenario; it does not establish physical-coupon or ELSA feasibility."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(build_console_summary(output), indent=2))


if __name__ == "__main__":
    main()
