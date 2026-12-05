#!/usr/bin/env python3
"""Training-only, leave-one-seed-group-out comparison of map classifiers.

This is a development diagnostic. It does not read Stage-B validation or
final-test files and does not modify the frozen Stage-B evaluator.
Only the four tracker-hit columns event, plane, x_mm, and y_mm are read.
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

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


def load_tracks(csv_path: Path) -> tuple[np.ndarray, dict[str, int]]:
    """Reconstruct track intercept and scattering using tracker hits only."""
    frame = pd.read_csv(csv_path, usecols=["event", "plane", "x_mm", "y_mm"])
    if frame.duplicated(["event", "plane"]).any():
        raise ValueError(f"{csv_path}: duplicate event/plane")
    x_table = frame.pivot(index="event", columns="plane", values="x_mm").reindex(columns=range(6))
    y_table = frame.pivot(index="event", columns="plane", values="y_mm").reindex(columns=range(6))
    complete = x_table.notna().all(axis=1) & y_table.notna().all(axis=1)
    incomplete = int((~complete).sum())
    x = x_table.loc[complete].to_numpy(dtype=float)
    y = y_table.loc[complete].to_numpy(dtype=float)
    if len(x) == 0:
        return np.empty((0, 4)), {
            "events_with_any_hits": int(frame["event"].nunique()),
            "events_missing_planes": incomplete,
            "complete_six_plane_tracks_in_window": 0,
        }

    def vector_slope(values: np.ndarray, z: np.ndarray) -> np.ndarray:
        z0 = z - z.mean()
        return ((values - values.mean(axis=1, keepdims=True)) @ z0) / (z0 @ z0)

    tx_in = vector_slope(x[:, :3], Z_MM[:3])
    ty_in = vector_slope(y[:, :3], Z_MM[:3])
    x0 = x[:, :3].mean(axis=1) - tx_in * Z_MM[:3].mean()
    y0 = y[:, :3].mean(axis=1) - ty_in * Z_MM[:3].mean()
    tx_out = vector_slope(x[:, 3:], Z_MM[3:])
    ty_out = vector_slope(y[:, 3:], Z_MM[3:])
    inside = (np.abs(x0) <= HALF_X_MM) & (np.abs(y0) <= HALF_Y_MM)
    tracks = np.column_stack((x0[inside], y0[inside],
                              (tx_out[inside] - tx_in[inside]) * 1000.0,
                              (ty_out[inside] - ty_in[inside]) * 1000.0))
    return tracks, {
        "events_with_any_hits": int(frame["event"].nunique()),
        "events_missing_planes": incomplete,
        "complete_six_plane_tracks_in_window": int(len(tracks)),
    }


def build_map(tracks: np.ndarray) -> dict[str, Any]:
    nx = int(2 * HALF_X_MM / BIN_MM)
    ny = int(2 * HALF_Y_MM / BIN_MM)
    counts = np.zeros((nx, ny), dtype=int)
    values = {name: np.full((nx, ny), np.nan) for name in FEATURES}
    if len(tracks):
        ix = np.clip(np.floor((tracks[:, 0] + HALF_X_MM) / BIN_MM).astype(int), 0, nx - 1)
        iy = np.clip(np.floor((tracks[:, 1] + HALF_Y_MM) / BIN_MM).astype(int), 0, ny - 1)
        groups: dict[tuple[int, int], list[int]] = {}
        for k, (i, j) in enumerate(zip(ix, iy)):
            groups.setdefault((int(i), int(j)), []).append(k)
        for (i, j), indices in groups.items():
            sample = tracks[np.asarray(indices, dtype=int)]
            counts[i, j] = len(sample)
            if len(sample) < MIN_CELL_TRACKS:
                continue
            dx, dy = sample[:, 2], sample[:, 3]
            radial = np.hypot(dx, dy)
            median_dx, median_dy = np.median(dx), np.median(dy)
            values[FEATURES[0]][i, j] = median_dx
            values[FEATURES[1]][i, j] = median_dy
            values[FEATURES[2]][i, j] = (np.quantile(dx, .84) - np.quantile(dx, .16)) / 2.0
            values[FEATURES[3]][i, j] = (np.quantile(dy, .84) - np.quantile(dy, .16)) / 2.0
            values[FEATURES[4]][i, j] = 1.4826 * np.median(np.abs(dx - median_dx))
            values[FEATURES[5]][i, j] = 1.4826 * np.median(np.abs(dy - median_dy))
            values[FEATURES[6]][i, j] = np.median(radial)
    return {"counts": counts, "metrics": values, "tracks": int(len(tracks))}


def load_seed_group(root: Path, seed: int) -> tuple[dict[str, Any], dict[str, Any]]:
    empty_tracks, empty_stats = load_tracks(root / "empty" / f"seed-{seed}" / "hits_empty.csv")
    empty_map = build_map(empty_tracks)
    targets: dict[str, Any] = {}
    stats: dict[str, Any] = {"empty": empty_stats}
    for geometry in GEOMETRIES:
        target_tracks, target_stats = load_tracks(
            root / "targets" / geometry / f"seed-{seed}" / "hits_target.csv")
        targets[geometry] = build_map(target_tracks)
        stats[geometry] = target_stats
    return {"empty": empty_map, "targets": targets}, stats


def feature_view(target: dict[str, Any], empty: dict[str, Any],
                 representation: str) -> tuple[dict[str, np.ndarray], np.ndarray]:
    if representation == "target_only":
        return target["metrics"], target["counts"] >= MIN_CELL_TRACKS
    if representation != "target_minus_empty":
        raise ValueError(f"unknown representation: {representation}")
    mask = ((target["counts"] >= MIN_CELL_TRACKS) &
            (empty["counts"] >= MIN_CELL_TRACKS))
    return ({name: target["metrics"][name] - empty["metrics"][name]
             for name in FEATURES}, mask)


def correlation(a: np.ndarray, b: np.ndarray, mask: np.ndarray) -> float | None:
    valid = mask & np.isfinite(a) & np.isfinite(b)
    if int(valid.sum()) < 8:
        return None
    x, y = a[valid], b[valid]
    if np.std(x) < 1.0e-12 or np.std(y) < 1.0e-12:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def fit_templates(training: dict[int, dict[str, Any]], representation: str):
    templates: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]] = {}
    views_by_class: dict[str, list[tuple[dict[str, np.ndarray], np.ndarray]]] = {}
    for geometry in GEOMETRIES:
        views = [feature_view(training[seed]["targets"][geometry],
                              training[seed]["empty"], representation)
                 for seed in sorted(training)]
        views_by_class[geometry] = views
        templates[geometry] = {}
        for feature in FEATURES:
            stack = np.stack([view[0][feature] for view in views])
            masks = np.stack([view[1] & np.isfinite(view[0][feature]) for view in views])
            n = masks.sum(axis=0)
            total = np.nansum(np.where(masks, stack, np.nan), axis=0)
            average = np.divide(total, n, out=np.full(stack.shape[1:], np.nan), where=n > 0)
            templates[geometry][feature] = (average, n > 0)
    return templates, views_by_class


def fit_feature_scales(views_by_class: dict[str, list[tuple[dict[str, np.ndarray], np.ndarray]]]) -> dict[str, float]:
    """Fit one pooled scale per observable, using training maps only."""
    scales: dict[str, float] = {}
    for feature in FEATURES:
        values = []
        for views in views_by_class.values():
            for view, mask in views:
                valid = mask & np.isfinite(view[feature])
                values.extend(view[feature][valid].tolist())
        scale = float(np.std(np.asarray(values, dtype=float))) if values else 0.0
        scales[feature] = max(scale, 1.0e-6)
    return scales


def score_pearson(observed: dict[str, np.ndarray], mask: np.ndarray,
                  templates: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]]) -> dict[str, float]:
    scores = {}
    for candidate in GEOMETRIES:
        values = []
        for feature in FEATURES:
            template, template_mask = templates[candidate][feature]
            value = correlation(observed[feature], template, mask & template_mask)
            if value is not None:
                values.append(value)
        scores[candidate] = float(np.mean(values)) if values else -2.0
    return scores


def score_standardized_distance(
    observed: dict[str, np.ndarray], mask: np.ndarray,
    templates: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]],
    scales: dict[str, float],
) -> dict[str, float]:
    """Return negative mean feature-wise standardized pixel MSE (higher is better)."""
    scores = {}
    for candidate in GEOMETRIES:
        feature_mse = []
        for feature in FEATURES:
            template, template_mask = templates[candidate][feature]
            valid = (mask & template_mask & np.isfinite(observed[feature]) &
                     np.isfinite(template))
            if int(valid.sum()) == 0:
                continue
            residual = (observed[feature][valid] - template[valid]) / scales[feature]
            feature_mse.append(float(np.mean(residual ** 2)))
        scores[candidate] = -float(np.mean(feature_mse)) if feature_mse else -1.0e9
    return scores


def confusion_and_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    matrix = [[0 for _ in GEOMETRIES] for _ in GEOMETRIES]
    for row in rows:
        matrix[GEOMETRIES.index(row["actual"])][GEOMETRIES.index(row["predicted"])] += 1
    recall = {
        geometry: (matrix[i][i] / sum(matrix[i]) if sum(matrix[i]) else 0.0)
        for i, geometry in enumerate(GEOMETRIES)
    }
    by_seed = {}
    for seed in sorted({int(row["seed"]) for row in rows}):
        group = [row for row in rows if int(row["seed"]) == seed]
        by_seed[str(seed)] = {
            "correct": sum(int(row["correct"]) for row in group),
            "total": len(group),
            "accuracy": sum(int(row["correct"]) for row in group) / len(group),
        }
    correct = sum(int(row["correct"]) for row in rows)
    return {
        "correct": correct,
        "total": len(rows),
        "accuracy": correct / len(rows) if rows else 0.0,
        "balanced_accuracy": float(np.mean(list(recall.values()))) if recall else 0.0,
        "confusion_matrix_actual_rows_predicted_columns": matrix,
        "per_class_recall": recall,
        "per_seed_group_accuracy": by_seed,
    }


def run_loso(data: dict[int, dict[str, Any]], representation: str) -> dict[str, Any]:
    pearson_rows: list[dict[str, Any]] = []
    distance_rows: list[dict[str, Any]] = []
    fold_scales = {}
    seeds = sorted(data)
    for held_seed in seeds:
        training = {seed: data[seed] for seed in seeds if seed != held_seed}
        templates, views_by_class = fit_templates(training, representation)
        scales = fit_feature_scales(views_by_class)
        fold_scales[str(held_seed)] = scales
        for actual in GEOMETRIES:
            observed, mask = feature_view(data[held_seed]["targets"][actual],
                                          data[held_seed]["empty"], representation)
            for scores, target_rows in (
                (score_pearson(observed, mask, templates), pearson_rows),
                (score_standardized_distance(observed, mask, templates, scales), distance_rows),
            ):
                ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
                predicted = ranked[0][0]
                target_rows.append({
                    "seed": held_seed,
                    "actual": actual,
                    "predicted": predicted,
                    "correct": predicted == actual,
                    "top_minus_runner_up_score_margin": float(ranked[0][1] - ranked[1][1]),
                    "scores": scores,
                })
    return {
        "representation": representation,
        "folds": len(seeds),
        "maps_per_fold": len(GEOMETRIES),
        "frozen_mean_pearson": {
            **confusion_and_metrics(pearson_rows),
            "fold_predictions": pearson_rows,
        },
        "amplitude_aware_standardized_distance": {
            **confusion_and_metrics(distance_rows),
            "score_margin_minimum": min(r["top_minus_runner_up_score_margin"] for r in distance_rows),
            "score_margin_median": statistics.median(
                r["top_minus_runner_up_score_margin"] for r in distance_rows),
            "score_margin_by_class_median": {
                geometry: statistics.median(
                    r["top_minus_runner_up_score_margin"]
                    for r in distance_rows if r["actual"] == geometry)
                for geometry in GEOMETRIES
            },
            "fold_feature_scales": fold_scales,
            "fold_predictions": distance_rows,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--training-root", type=Path, required=True,
                        help="Directory containing empty/ and targets/ from the training artifact")
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-run-id", type=int, default=None)
    parser.add_argument("--source-artifact-id", type=int, default=None)
    parser.add_argument("--source-artifact-sha256", type=str, default=None)
    args = parser.parse_args()
    if len(args.seeds) < 3 or len(set(args.seeds)) != len(args.seeds):
        raise SystemExit("Provide at least three unique training seed groups")
    data = {}
    stats = {}
    for seed in args.seeds:
        data[seed], stats[str(seed)] = load_seed_group(args.training_root, seed)
    output = {
        "schema": "training-only-amplitude-aware-map-cv-1.0",
        "scope": "development-only leave-one-seed-group-out cross-validation; no validation or final-test files are read",
        "training_seeds": sorted(args.seeds),
        "source_artifact": {
            "workflow_run_id": args.source_run_id,
            "artifact_id": args.source_artifact_id,
            "zip_sha256": args.source_artifact_sha256,
            "partition_used": "training/ only",
        },
        "class_order": list(GEOMETRIES),
        "detector_inputs": ["event", "plane", "x_mm", "y_mm"],
        "excluded_hit_columns": ["target_path_mm", "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV"],
        "map_configuration": {
            "window_mm": {"x": [-HALF_X_MM, HALF_X_MM], "y": [-HALF_Y_MM, HALF_Y_MM]},
            "bin_width_mm": BIN_MM,
            "minimum_tracks_per_cell": MIN_CELL_TRACKS,
            "features": list(FEATURES),
            "target_minus_empty_primary": True,
            "target_only_sensitivity": True,
            "registration": "fixed_origin_no_registration",
        },
        "data_audit": stats,
        "results": {
            "target_minus_empty": run_loso(data, "target_minus_empty"),
            "target_only": run_loso(data, "target_only"),
        },
        "interpretation_limit": (
            "Exploratory model development only. The representation/classifier choice was informed by these same five groups; "
            "these cross-validation scores are not an independent validation result and do not authorize the Stage-B final test."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        rep: {
            name: {k: v for k, v in model.items() if k in (
                "correct", "total", "accuracy", "balanced_accuracy", "per_class_recall",
                "score_margin_minimum", "score_margin_median")}
            for name, model in result.items() if isinstance(model, dict) and "accuracy" in model
        } for rep, result in output["results"].items()
    }, indent=2))


if __name__ == "__main__":
    main()
