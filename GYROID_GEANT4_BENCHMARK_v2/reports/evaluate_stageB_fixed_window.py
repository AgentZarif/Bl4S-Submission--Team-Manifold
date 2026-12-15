#!/usr/bin/env python3
"""Frozen Stage-B ELSA classifier: train templates on one seed bank, evaluate another.

Only event/plane/x_mm/y_mm tracker-hit columns are read. Geant4 truth values,
target identity and target_path_mm are never used as classifier features.

Expected directory layout in each of --train-dir and --eval-dir:
  empty/seed-SEED/hits_empty.csv
  targets/{network4,network8,sheet4,sheet8}/seed-SEED/hits_target.csv

The fixed analysis is 16 x 8 mm, 1 mm bins, seven spatial observables and a
minimum of five tracks per cell. Training templates are built only from the
explicit training seed groups. Evaluation seed groups must not overlap them.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
FEATURES = (
    "median_delta_theta_x_mrad",
    "median_delta_theta_y_mrad",
    "central68_halfwidth_x_mrad",
    "central68_halfwidth_y_mrad",
    "mad_scale_x_mrad",
    "mad_scale_y_mrad",
    "median_radial_mrad",
)
Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
HALF_X_MM, HALF_Y_MM, BIN_MM = 8.0, 4.0, 1.0
MIN_CELL_TRACKS = 5


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def slope(z: np.ndarray, y: np.ndarray) -> float:
    z0 = z - z.mean()
    return float(np.dot(z0, y - y.mean()) / np.dot(z0, z0))


def load_tracks(csv_path: Path) -> tuple[np.ndarray, dict[str, int]]:
    """Reconstruct intercept and scattering deflection using tracker hits only."""
    if not csv_path.is_file():
        raise FileNotFoundError(csv_path)
    events: dict[int, dict[int, tuple[float, float]]] = defaultdict(dict)
    with csv_path.open(newline="", encoding="utf-8") as stream:
        import csv
        reader = csv.DictReader(stream)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{csv_path}: missing one of {sorted(required)}")
        for row in reader:
            event, plane = int(row["event"]), int(row["plane"])
            if not 0 <= plane < 6:
                continue
            if plane in events[event]:
                raise ValueError(f"{csv_path}: duplicate event/plane {event}/{plane}")
            events[event][plane] = (float(row["x_mm"]), float(row["y_mm"]))

    incomplete = sum(not all(i in hits for i in range(6)) for hits in events.values())
    complete_six_plane_events_before_window = len(events) - incomplete
    tracks: list[tuple[float, float, float, float]] = []
    for hits in events.values():
        if not all(i in hits for i in range(6)):
            continue
        x = np.array([hits[i][0] for i in range(6)], dtype=float)
        y = np.array([hits[i][1] for i in range(6)], dtype=float)
        tx_in = slope(Z_MM[:3], x[:3])
        ty_in = slope(Z_MM[:3], y[:3])
        x0 = float(x[:3].mean() - tx_in * Z_MM[:3].mean())
        y0 = float(y[:3].mean() - ty_in * Z_MM[:3].mean())
        tx_out = slope(Z_MM[3:], x[3:])
        ty_out = slope(Z_MM[3:], y[3:])
        if abs(x0) <= HALF_X_MM and abs(y0) <= HALF_Y_MM:
            tracks.append((x0, y0, (tx_out - tx_in) * 1000.0, (ty_out - ty_in) * 1000.0))
    result = np.asarray(tracks, dtype=float).reshape((-1, 4))
    return result, {
        "events_with_any_hits": len(events),
        "events_missing_planes": incomplete,
        "complete_six_plane_events_before_window": complete_six_plane_events_before_window,
        "complete_six_plane_tracks_in_window": len(result),
    }


def global_summary(tracks: np.ndarray) -> np.ndarray:
    """Return seven position-independent robust scattering summaries."""
    if len(tracks) == 0:
        return np.full(len(FEATURES), np.nan, dtype=float)
    dx, dy = tracks[:, 2], tracks[:, 3]
    radial = np.hypot(dx, dy)
    return np.array([
        np.median(dx),
        np.median(dy),
        (np.quantile(dx, 0.84) - np.quantile(dx, 0.16)) / 2.0,
        (np.quantile(dy, 0.84) - np.quantile(dy, 0.16)) / 2.0,
        1.4826 * np.median(np.abs(dx - np.median(dx))),
        1.4826 * np.median(np.abs(dy - np.median(dy))),
        np.median(radial),
    ], dtype=float)


def build_map(tracks: np.ndarray) -> dict[str, Any]:
    nx, ny = int(2 * HALF_X_MM / BIN_MM), int(2 * HALF_Y_MM / BIN_MM)
    counts = np.zeros((nx, ny), dtype=int)
    values = {name: np.full((nx, ny), np.nan) for name in FEATURES}
    whole_window_summary = global_summary(tracks)
    if len(tracks):
        ix = np.clip(np.floor((tracks[:, 0] + HALF_X_MM) / BIN_MM).astype(int), 0, nx - 1)
        iy = np.clip(np.floor((tracks[:, 1] + HALF_Y_MM) / BIN_MM).astype(int), 0, ny - 1)
        groups: dict[tuple[int, int], list[int]] = defaultdict(list)
        for k, (i, j) in enumerate(zip(ix, iy)):
            groups[(int(i), int(j))].append(k)
        for (i, j), indices in groups.items():
            sample = tracks[np.asarray(indices, dtype=int)]
            counts[i, j] = len(sample)
            if len(sample) < MIN_CELL_TRACKS:
                continue
            dx, dy = sample[:, 2], sample[:, 3]
            radial = np.hypot(dx, dy)
            values[FEATURES[0]][i, j] = np.median(dx)
            values[FEATURES[1]][i, j] = np.median(dy)
            values[FEATURES[2]][i, j] = (np.quantile(dx, 0.84) - np.quantile(dx, 0.16)) / 2.0
            values[FEATURES[3]][i, j] = (np.quantile(dy, 0.84) - np.quantile(dy, 0.16)) / 2.0
            values[FEATURES[4]][i, j] = 1.4826 * np.median(np.abs(dx - np.median(dx)))
            values[FEATURES[5]][i, j] = 1.4826 * np.median(np.abs(dy - np.median(dy)))
            values[FEATURES[6]][i, j] = np.median(radial)
    return {
        "counts": counts,
        "metrics": values,
        "tracks": len(tracks),
        "global_summary": whole_window_summary,
    }


def load_seed_group(root: Path, seed: int) -> tuple[dict[str, Any], dict[str, Any]]:
    empty_path = root / "empty" / f"seed-{seed}" / "hits_empty.csv"
    empty_tracks, empty_stats = load_tracks(empty_path)
    empty_map = build_map(empty_tracks)
    targets: dict[str, Any] = {}
    stats = {"empty": empty_stats}
    for geometry in GEOMETRIES:
        target_path = root / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
        tracks, run_stats = load_tracks(target_path)
        targets[geometry] = build_map(tracks)
        stats[geometry] = run_stats
    return {"empty": empty_map, "targets": targets}, stats


def feature_view(target: dict[str, Any], empty: dict[str, Any], representation: str):
    if representation == "target_only":
        return target["metrics"], target["counts"] >= MIN_CELL_TRACKS
    mask = (target["counts"] >= MIN_CELL_TRACKS) & (empty["counts"] >= MIN_CELL_TRACKS)
    return {name: target["metrics"][name] - empty["metrics"][name] for name in FEATURES}, mask


def build_templates(training: dict[int, dict[str, Any]], representation: str):
    templates: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]] = {}
    for geometry in GEOMETRIES:
        views = [feature_view(training[seed]["targets"][geometry], training[seed]["empty"], representation)
                 for seed in sorted(training)]
        templates[geometry] = {}
        for feature in FEATURES:
            stack = np.stack([view[0][feature] for view in views])
            masks = np.stack([view[1] & np.isfinite(view[0][feature]) for view in views])
            n = masks.sum(axis=0)
            total = np.nansum(np.where(masks, stack, np.nan), axis=0)
            average = np.divide(total, n, out=np.full(stack.shape[1:], np.nan), where=n > 0)
            templates[geometry][feature] = (average, n > 0)
    return templates


def global_feature_view(target: dict[str, Any], empty: dict[str, Any],
                        representation: str) -> np.ndarray:
    target_summary = np.asarray(target["global_summary"], dtype=float)
    if representation == "target_only":
        return target_summary
    return target_summary - np.asarray(empty["global_summary"], dtype=float)


def evaluate_global_summary(training: dict[int, dict[str, Any]],
                            evaluation: dict[int, dict[str, Any]],
                            representation: str) -> dict[str, Any]:
    """Position-independent nearest-centroid baseline; fit only on training seeds."""
    training_values = np.stack([
        global_feature_view(training[seed]["targets"][geometry], training[seed]["empty"], representation)
        for seed in sorted(training)
        for geometry in GEOMETRIES
    ])
    if not np.all(np.isfinite(training_values)):
        raise ValueError("Non-finite global summary encountered in training bank")
    scale = np.maximum(np.std(training_values, axis=0, ddof=1), 1.0e-6)
    templates = {
        geometry: np.mean(np.stack([
            global_feature_view(training[seed]["targets"][geometry], training[seed]["empty"], representation)
            for seed in sorted(training)
        ]), axis=0)
        for geometry in GEOMETRIES
    }

    rows = []
    for seed in sorted(evaluation):
        sample = evaluation[seed]
        for actual in GEOMETRIES:
            observed = global_feature_view(
                sample["targets"][actual], sample["empty"], representation
            )
            if not np.all(np.isfinite(observed)):
                raise ValueError(f"Non-finite global summary for seed {seed}, {actual}")
            distances = {
                candidate: float(np.linalg.norm((observed - templates[candidate]) / scale))
                for candidate in GEOMETRIES
            }
            ranked = sorted(distances.items(), key=lambda item: item[1])
            predicted = ranked[0][0]
            rows.append({
                "seed": seed,
                "actual": actual,
                "predicted": predicted,
                "correct": predicted == actual,
                "nearest_centroid_distances": distances,
                "runner_up_minus_best_distance": float(ranked[1][1] - ranked[0][1]),
            })

    confusion = [[0 for _ in GEOMETRIES] for _ in GEOMETRIES]
    for row in rows:
        confusion[GEOMETRIES.index(row["actual"])][GEOMETRIES.index(row["predicted"])] += 1
    recall = {
        geometry: confusion[i][i] / sum(confusion[i]) if sum(confusion[i]) else 0.0
        for i, geometry in enumerate(GEOMETRIES)
    }
    precision = {}
    for i, geometry in enumerate(GEOMETRIES):
        predicted_total = sum(confusion[r][i] for r in range(len(GEOMETRIES)))
        precision[geometry] = confusion[i][i] / predicted_total if predicted_total else 0.0
    seed_accuracy = {}
    for seed in sorted(evaluation):
        group = [row for row in rows if row["seed"] == seed]
        seed_accuracy[str(seed)] = {
            "correct": sum(int(row["correct"]) for row in group),
            "total": len(group),
            "accuracy": sum(int(row["correct"]) for row in group) / len(group),
        }
    correct = sum(int(row["correct"]) for row in rows)
    return {
        "method": "seven position-independent whole-window scattering summaries; nearest class centroid in training-standardized Euclidean distance",
        "representation": representation,
        "correct": correct,
        "total": len(rows),
        "accuracy": correct / len(rows),
        "balanced_accuracy": float(np.mean(list(recall.values()))),
        "confusion_matrix_actual_rows_predicted_columns": confusion,
        "per_class_recall": recall,
        "per_class_precision": precision,
        "per_seed_group_accuracy": seed_accuracy,
        "fold_predictions": rows,
    }


def correlation(a: np.ndarray, b: np.ndarray, mask: np.ndarray) -> float | None:
    valid = mask & np.isfinite(a) & np.isfinite(b)
    if int(valid.sum()) < 8:
        return None
    x, y = a[valid], b[valid]
    if np.std(x) < 1.0e-12 or np.std(y) < 1.0e-12:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def classify_one(obs: dict[str, np.ndarray], obs_mask: np.ndarray,
                 templates: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]]) -> dict[str, Any]:
    scores: dict[str, float] = {}
    used_features: dict[str, int] = {}
    for candidate in GEOMETRIES:
        correlations = []
        for feature in FEATURES:
            temp, temp_mask = templates[candidate][feature]
            value = correlation(obs[feature], temp, obs_mask & temp_mask)
            if value is not None:
                correlations.append(value)
        used_features[candidate] = len(correlations)
        scores[candidate] = float(np.mean(correlations)) if correlations else -2.0
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    return {
        "predicted": ranked[0][0],
        "scores": scores,
        "top_minus_runner_up_margin": float(ranked[0][1] - ranked[1][1]),
        "features_used_per_candidate": used_features,
    }


def evaluate(training: dict[int, dict[str, Any]], evaluation: dict[int, dict[str, Any]],
             representation: str) -> dict[str, Any]:
    templates = build_templates(training, representation)
    rows = []
    for seed in sorted(evaluation):
        sample = evaluation[seed]
        for actual in GEOMETRIES:
            obs, mask = feature_view(sample["targets"][actual], sample["empty"], representation)
            prediction = classify_one(obs, mask, templates)
            rows.append({
                "seed": seed,
                "actual": actual,
                "predicted": prediction["predicted"],
                "correct": prediction["predicted"] == actual,
                "score_margin": prediction["top_minus_runner_up_margin"],
                "scores": prediction["scores"],
                "features_used_per_candidate": prediction["features_used_per_candidate"],
                "valid_cells": int(mask.sum()),
            })
    confusion = [[0 for _ in GEOMETRIES] for _ in GEOMETRIES]
    for row in rows:
        confusion[GEOMETRIES.index(row["actual"])][GEOMETRIES.index(row["predicted"])] += 1
    recall = {}
    precision = {}
    for i, geometry in enumerate(GEOMETRIES):
        total_actual = sum(confusion[i])
        total_predicted = sum(confusion[r][i] for r in range(4))
        recall[geometry] = confusion[i][i] / total_actual if total_actual else 0.0
        precision[geometry] = confusion[i][i] / total_predicted if total_predicted else 0.0
    seed_scores = {}
    for seed in sorted(evaluation):
        group = [row for row in rows if row["seed"] == seed]
        seed_scores[str(seed)] = {
            "correct": sum(int(row["correct"]) for row in group),
            "total": len(group),
            "accuracy": sum(int(row["correct"]) for row in group) / len(group),
        }
    correct = sum(int(row["correct"]) for row in rows)
    margins = [float(row["score_margin"]) for row in rows]
    margin_by_class = {
        geometry: statistics.median([row["score_margin"] for row in rows if row["actual"] == geometry])
        for geometry in GEOMETRIES
    }
    # Resample complete seed groups, never individual class records.
    group_acc = np.array([seed_scores[str(seed)]["accuracy"] for seed in sorted(evaluation)])
    rng = np.random.default_rng(202612320)
    bootstrap = np.empty(10000, dtype=float)
    for i in range(len(bootstrap)):
        bootstrap[i] = float(np.mean(rng.choice(group_acc, size=len(group_acc), replace=True)))
    ci = np.quantile(bootstrap, [0.025, 0.975]).tolist()
    # Null: permute the four class labels only within each held-out seed group.
    pred_by_seed = {
        seed: [next(row["predicted"] for row in rows if row["seed"] == seed and row["actual"] == g)
               for g in GEOMETRIES]
        for seed in sorted(evaluation)
    }
    perm_rng = np.random.default_rng(202612321)
    n_perm, exceed = 10000, 0
    observed_accuracy = correct / len(rows)
    labels = np.array(GEOMETRIES, dtype=object)
    for _ in range(n_perm):
        hits = 0
        for seed in sorted(evaluation):
            permuted = perm_rng.permutation(labels)
            hits += sum(pred == true for pred, true in zip(pred_by_seed[seed], permuted))
        exceed += int(hits / len(rows) >= observed_accuracy)
    p_value = (exceed + 1) / (n_perm + 1)
    return {
        "representation": representation,
        "correct": correct,
        "total": len(rows),
        "accuracy": observed_accuracy,
        "balanced_accuracy": float(np.mean(list(recall.values()))),
        "confusion_matrix_actual_rows_predicted_columns": confusion,
        "per_class_recall": recall,
        "per_class_precision": precision,
        "per_seed_group_accuracy": seed_scores,
        "score_margin_top_minus_runner_up": {
            "minimum": min(margins),
            "median": statistics.median(margins),
            "maximum": max(margins),
            "per_actual_class_median": margin_by_class,
        },
        "seed_group_bootstrap_95_percent_interval_accuracy": ci,
        "within_seed_label_permutation_test": {
            "permutations": n_perm,
            "p_value_upper_tail": p_value,
            "null_description": "Permute the four class labels within each held-out seed group; keep predicted labels fixed.",
        },
        "fold_predictions": rows,
    }


def build_console_summary(output: dict[str, Any], evaluation_label: str) -> dict[str, Any]:
    """Build the CLI summary from the same schema written to validation_analysis.json."""
    results = output["results"]
    primary = results["position_resolved_maps"]["target_minus_empty"]
    baseline = results["global_summary_baseline"]["target_minus_empty"]
    permutation = primary["within_seed_label_permutation_test"]
    return {
        "evaluation_label": evaluation_label,
        "training_seeds": output["training_seeds"],
        "evaluation_seeds": output["evaluation_seeds"],
        "primary_result": {
            "correct": primary["correct"],
            "total": primary["total"],
            "accuracy": primary["accuracy"],
            "balanced_accuracy": primary["balanced_accuracy"],
            "per_class_recall": primary["per_class_recall"],
            "seed_group_bootstrap_95_percent_interval_accuracy":
                primary["seed_group_bootstrap_95_percent_interval_accuracy"],
            "permutation_p": permutation["p_value_upper_tail"],
            "global_summary_baseline_correct": baseline["correct"],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--eval-dir", type=Path, required=True)
    parser.add_argument("--train-seeds", type=int, nargs="+", required=True)
    parser.add_argument("--eval-seeds", type=int, nargs="+", required=True)
    parser.add_argument("--evaluation-label", choices=("validation", "final_test"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if set(args.train_seeds) & set(args.eval_seeds):
        raise SystemExit("Training and evaluation seed groups must be disjoint")
    if len(set(args.train_seeds)) != len(args.train_seeds) or len(set(args.eval_seeds)) != len(args.eval_seeds):
        raise SystemExit("Duplicate seeds are not allowed")
    if len(args.train_seeds) < 2 or not args.eval_seeds:
        raise SystemExit("Need at least two training seed groups and one evaluation seed group")

    training, evaluation, stats = {}, {}, {"training": {}, "evaluation": {}}
    for seed in args.train_seeds:
        training[seed], stats["training"][str(seed)] = load_seed_group(args.train_dir, seed)
    for seed in args.eval_seeds:
        evaluation[seed], stats["evaluation"][str(seed)] = load_seed_group(args.eval_dir, seed)

    output = {
        "schema": "stageB-fixed-window-hit-only-classifier-1.0",
        "purpose": f"Independent ELSA-style Stage-B {args.evaluation_label} evaluation at 3.2 GeV/c",
        "analysis_protocol": {
            "momentum_GeV_c": 3.2,
            "window_mm": {"x": [-8.0, 8.0], "y": [-4.0, 4.0]},
            "bin_width_mm": 1.0,
            "shape_cells": [16, 8],
            "minimum_cell_tracks": MIN_CELL_TRACKS,
            "target_translation_mm": [0.0, 0.0],
            "registration_method": "fixed_origin_no_registration",
            "decision_thresholds": {
                "overall_accuracy_min": 0.80,
                "balanced_accuracy_min": 0.75,
                "per_class_recall_min": 0.70,
                "seed_group_bootstrap_accuracy_95pct_lower_min_exclusive": 0.25,
                "within_seed_permutation_p_max_exclusive": 0.05,
            },
            "features": list(FEATURES),
            "primary_representation": "target_minus_empty",
            "sensitivity_representation": "target_only",
            "classifier": "mean Pearson correlation across seven spatial maps; highest score wins",
            "control_baseline": "position-independent seven-number global scattering summaries; nearest training-class centroid with training-only feature scaling",
            "forbidden_inputs": ["target identity as feature", "seed identity as feature", "truth_*", "target_path_mm"],
            "holdout_unit": "entire seed group",
        },
        "training_seeds": args.train_seeds,
        "evaluation_seeds": args.eval_seeds,
        "data_audit": stats,
        "results": {
            "position_resolved_maps": {
                "target_minus_empty": evaluate(training, evaluation, "target_minus_empty"),
                "target_only": evaluate(training, evaluation, "target_only"),
            },
            "global_summary_baseline": {
                "target_minus_empty": evaluate_global_summary(training, evaluation, "target_minus_empty"),
                "target_only": evaluate_global_summary(training, evaluation, "target_only"),
            },
        },
        "script_sha256": sha256_file(Path(__file__).resolve()),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(build_console_summary(output, args.evaluation_label), indent=2))


if __name__ == "__main__":
    main()
