#!/usr/bin/env python3
"""Compare hit-only position/angle covariance maps with CAD Fermi-Eyges moments.

The detector reader accesses only event, plane, x_mm and y_mm. It reconstructs
an upstream and downstream line and measures their separation and angle change
at the target exit plane. Target-minus-empty covariance maps are compared with
independent CAD maps of A0/A1/A2 and chord multiplicity.

This is a post-hoc explanatory analysis, not a classifier and not a substitute
for independent-seed validation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from summarize_global_hit_scattering import inspect_run_metadata

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
SEEDS = (202612211, 202612212, 202612213)
PLANE_Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
X_HALF_MM = 8.0
Y_HALF_MM = 4.0
NX = 16
NY = 8
TARGET_EXIT_Z_MM = 8.0
HIT_COLUMNS = ["event", "plane", "x_mm", "y_mm"]

DETECTOR_TO_CAD = {
    "var_dtheta_x_mrad2": ("a0_path_mm", "chord_count"),
    "cov_dxexit_dtheta_x_mm_mrad": ("a1_lever_mm2", "chord_count"),
    "var_dxexit_mm2": ("a2_lever_mm3", "chord_count"),
    "var_dtheta_y_mrad2": ("a0_path_mm", "chord_count"),
    "cov_dyexit_dtheta_y_mm_mrad": ("a1_lever_mm2", "chord_count"),
    "var_dyexit_mm2": ("a2_lever_mm3", "chord_count"),
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _fit_slopes(values: np.ndarray, z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized per-event least-squares slope and intercept for a 3-plane set."""
    z0 = z - float(np.mean(z))
    denominator = float(np.dot(z0, z0))
    if denominator <= 0:
        raise ValueError("Tracker z coordinates must have nonzero variance")
    means = np.mean(values, axis=1)
    slopes = np.sum((values - means[:, None]) * z0[None, :], axis=1) / denominator
    intercepts = means - slopes * float(np.mean(z))
    return slopes, intercepts


def reconstruct_hit_only_position_angle(path: Path) -> tuple[np.ndarray, dict]:
    """Return [x0,y0,dx_exit,dy_exit,dtheta_x,dtheta_y] from hit columns only."""
    frame = pd.read_csv(path, usecols=HIT_COLUMNS)
    missing = sorted(set(HIT_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"{path}: missing hit columns {missing}")
    if frame.empty:
        raise ValueError(f"{path}: no tracker hits")

    frame = frame[frame["plane"].between(0, 5)]
    duplicate_rows = int(frame.duplicated(["event", "plane"], keep="first").sum())
    frame = frame.drop_duplicates(["event", "plane"], keep="first")

    x = (
        frame.pivot(index="event", columns="plane", values="x_mm")
        .reindex(columns=range(6))
        .to_numpy(dtype=float)
    )
    y = (
        frame.pivot(index="event", columns="plane", values="y_mm")
        .reindex(columns=range(6))
        .to_numpy(dtype=float)
    )
    complete = np.isfinite(x).all(axis=1) & np.isfinite(y).all(axis=1)
    n_events_total = int(len(x))
    x = x[complete]
    y = y[complete]
    if len(x) == 0:
        raise ValueError(f"{path}: no complete six-plane tracks")

    x_up, x_up_intercept = _fit_slopes(x[:, :3], PLANE_Z_MM[:3])
    y_up, y_up_intercept = _fit_slopes(y[:, :3], PLANE_Z_MM[:3])
    x_down, x_down_intercept = _fit_slopes(x[:, 3:], PLANE_Z_MM[3:])
    y_down, y_down_intercept = _fit_slopes(y[:, 3:], PLANE_Z_MM[3:])

    # Locate each incoming track at the target centre for spatial binning.
    x0 = x_up_intercept
    y0 = y_up_intercept

    # Extrapolate both fitted tracks to the target exit plane, z=+8 mm.
    dx_exit = (
        x_down_intercept + x_down * TARGET_EXIT_Z_MM
        - x_up_intercept - x_up * TARGET_EXIT_Z_MM
    )
    dy_exit = (
        y_down_intercept + y_down * TARGET_EXIT_Z_MM
        - y_up_intercept - y_up * TARGET_EXIT_Z_MM
    )
    dtheta_x = (x_down - x_up) * 1000.0
    dtheta_y = (y_down - y_up) * 1000.0

    inside = (
        (np.abs(x0) <= X_HALF_MM)
        & (np.abs(y0) <= Y_HALF_MM)
    )
    features = np.column_stack((
        x0[inside], y0[inside],
        dx_exit[inside], dy_exit[inside],
        dtheta_x[inside], dtheta_y[inside],
    ))
    if len(features) == 0:
        raise ValueError(f"{path}: no complete tracks inside 16x8 mm window")

    return features, {
        "file": str(path),
        "sha256": sha256_file(path),
        "csv_rows": int(len(frame)) + duplicate_rows,
        "events_with_any_hit": n_events_total,
        "complete_six_plane_tracks": int(np.count_nonzero(complete)),
        "tracks_inside_16x8_mm_window": int(len(features)),
        "duplicate_event_plane_rows_ignored": duplicate_rows,
        "columns_read": HIT_COLUMNS,
        "columns_excluded": [
            "target_path_mm", "truth_tx_mrad", "truth_ty_mrad",
            "truth_kinetic_GeV",
        ],
        "target_exit_plane_z_mm": TARGET_EXIT_Z_MM,
        "target_position_frame": "upstream-line intercept at z=0",
    }


def covariance_maps(features: np.ndarray, min_tracks: int = 10) -> tuple[dict, np.ndarray]:
    """Compute cellwise covariance entries for (dx_exit,dtheta) in x and y."""
    if features.ndim != 2 or features.shape[1] != 6:
        raise ValueError("features must have shape (n,6)")
    if min_tracks < 2:
        raise ValueError("min_tracks must be at least 2")
    names = (
        "var_dxexit_mm2",
        "cov_dxexit_dtheta_x_mm_mrad",
        "var_dtheta_x_mrad2",
        "var_dyexit_mm2",
        "cov_dyexit_dtheta_y_mm_mrad",
        "var_dtheta_y_mrad2",
    )
    maps = {name: np.full((NX, NY), np.nan, dtype=float) for name in names}
    counts = np.zeros((NX, NY), dtype=int)
    ix = np.floor(features[:, 0] + X_HALF_MM).astype(int)
    iy = np.floor(features[:, 1] + Y_HALF_MM).astype(int)
    inside = (
        (ix >= 0) & (ix < NX) & (iy >= 0) & (iy < NY)
        & (features[:, 0] >= -X_HALF_MM) & (features[:, 0] < X_HALF_MM)
        & (features[:, 1] >= -Y_HALF_MM) & (features[:, 1] < Y_HALF_MM)
    )
    features = features[inside]
    ix, iy = ix[inside], iy[inside]

    for i in range(NX):
        for j in range(NY):
            local = features[(ix == i) & (iy == j)]
            n = len(local)
            counts[i, j] = n
            if n < min_tracks:
                continue
            dx, dy = local[:, 2], local[:, 3]
            dtx, dty = local[:, 4], local[:, 5]
            maps["var_dxexit_mm2"][i, j] = float(np.var(dx, ddof=1))
            maps["cov_dxexit_dtheta_x_mm_mrad"][i, j] = float(
                np.cov(dx, dtx, ddof=1)[0, 1]
            )
            maps["var_dtheta_x_mrad2"][i, j] = float(np.var(dtx, ddof=1))
            maps["var_dyexit_mm2"][i, j] = float(np.var(dy, ddof=1))
            maps["cov_dyexit_dtheta_y_mm_mrad"][i, j] = float(
                np.cov(dy, dty, ddof=1)[0, 1]
            )
            maps["var_dtheta_y_mrad2"][i, j] = float(np.var(dty, ddof=1))
    return maps, counts


def _average_maps(maps: list[np.ndarray]) -> np.ndarray:
    stack = np.stack(maps, axis=0)
    finite = np.isfinite(stack)
    count = finite.sum(axis=0)
    total = np.where(finite, stack, 0.0).sum(axis=0)
    out = np.full(stack.shape[1:], np.nan, dtype=float)
    valid = count > 0
    out[valid] = total[valid] / count[valid]
    return out


def _rank_average(values: np.ndarray) -> np.ndarray:
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values), dtype=float)
    ordered = values[order]
    start = 0
    while start < len(values):
        end = start + 1
        while end < len(values) and ordered[end] == ordered[start]:
            end += 1
        ranks[order[start:end]] = (start + 1 + end) / 2.0
        start = end
    return ranks


def spatial_correlations(detector_map: np.ndarray, cad_map: np.ndarray) -> dict:
    x = np.asarray(detector_map, dtype=float).ravel()
    y = np.asarray(cad_map, dtype=float).ravel()
    valid = np.isfinite(x) & np.isfinite(y)
    x, y = x[valid], y[valid]
    if len(x) < 8 or np.std(x) <= 1e-12 or np.std(y) <= 1e-12:
        return {"n_cells": int(len(x)), "pearson_r": None, "spearman_rho": None}
    return {
        "n_cells": int(len(x)),
        "pearson_r": float(np.corrcoef(x, y)[0, 1]),
        "spearman_rho": float(np.corrcoef(_rank_average(x), _rank_average(y))[0, 1]),
    }


def build_cad_descriptor_maps(npz_path: Path, min_rays: int = 20) -> tuple[dict, dict]:
    required = {"x_target_center_mm", "y_target_center_mm"}
    for geometry in GEOMETRIES:
        required.update({
            f"{geometry}_a0_path_mm",
            f"{geometry}_a1_lever_mm2",
            f"{geometry}_a2_lever_mm3",
            f"{geometry}_chord_count",
            f"{geometry}_normalized_moment_determinant_mm2",
        })
    with np.load(npz_path) as data:
        missing = sorted(required - set(data.files))
        if missing:
            raise ValueError(
                f"{npz_path}: missing {missing}; regenerate the CAD moment artifact "
                "with centre-plane coordinates enabled"
            )
        x = np.asarray(data["x_target_center_mm"], dtype=float)
        y = np.asarray(data["y_target_center_mm"], dtype=float)
        if len(x) == 0 or len(y) != len(x):
            raise ValueError("CAD position arrays are empty or inconsistent")
        ix = np.floor(x + X_HALF_MM).astype(int)
        iy = np.floor(y + Y_HALF_MM).astype(int)
        inside = (
            (x >= -X_HALF_MM) & (x < X_HALF_MM)
            & (y >= -Y_HALF_MM) & (y < Y_HALF_MM)
            & (ix >= 0) & (ix < NX) & (iy >= 0) & (iy < NY)
        )
        fields = (
            "a0_path_mm", "a1_lever_mm2", "a2_lever_mm3",
            "chord_count", "normalized_moment_determinant_mm2",
        )
        result = {}
        audit = {
            "file": str(npz_path),
            "sha256": sha256_file(npz_path),
            "rays": int(len(x)),
            "rays_inside_16x8_mm_window": int(np.count_nonzero(inside)),
            "min_rays_per_cell": int(min_rays),
            "coordinate": "CAD ray extrapolated to target centre z=0",
        }
        for geometry in GEOMETRIES:
            result[geometry] = {}
            for field in fields:
                values = np.asarray(data[f"{geometry}_{field}"], dtype=float)
                if len(values) != len(x):
                    raise ValueError(f"{geometry}_{field}: array length mismatch")
                metric = np.full((NX, NY), np.nan, dtype=float)
                counts = np.zeros((NX, NY), dtype=int)
                for i in range(NX):
                    for j in range(NY):
                        selected = inside & (ix == i) & (iy == j) & np.isfinite(values)
                        n = int(np.count_nonzero(selected))
                        counts[i, j] = n
                        if n >= min_rays:
                            metric[i, j] = float(np.mean(values[selected]))
                result[geometry][field] = metric
                result[geometry][field + "_ray_counts"] = counts
        return result, audit


def compare_covariance_maps(
    hits_root: Path,
    cad_npz: Path,
    seeds: tuple[int, ...] = SEEDS,
    min_tracks_per_cell: int = 10,
    min_rays_per_cell: int = 20,
) -> dict:
    metadata = inspect_run_metadata(hits_root, seeds)
    configuration = metadata["configuration"]
    cad_maps, cad_audit = build_cad_descriptor_maps(cad_npz, min_rays_per_cell)

    detector_results = {}
    input_audit = {}
    detector_metrics = tuple(DETECTOR_TO_CAD)
    cad_metrics = (
        "a0_path_mm", "a1_lever_mm2", "a2_lever_mm3",
        "chord_count", "normalized_moment_determinant_mm2",
    )

    for geometry in GEOMETRIES:
        per_seed_maps = {metric: [] for metric in detector_metrics}
        per_seed_counts = []
        for seed in seeds:
            target_path = (
                hits_root / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
            )
            empty_path = hits_root / "empty" / f"seed-{seed}" / "hits_empty.csv"
            target_features, target_audit = reconstruct_hit_only_position_angle(target_path)
            empty_features, empty_audit = reconstruct_hit_only_position_angle(empty_path)
            target_maps, target_counts = covariance_maps(
                target_features, min_tracks_per_cell
            )
            empty_maps, empty_counts = covariance_maps(
                empty_features, min_tracks_per_cell
            )
            valid_pair = (
                (target_counts >= min_tracks_per_cell)
                & (empty_counts >= min_tracks_per_cell)
            )
            for metric in detector_metrics:
                difference = target_maps[metric] - empty_maps[metric]
                difference[~valid_pair] = np.nan
                per_seed_maps[metric].append(difference)
            per_seed_counts.append({
                "seed": int(seed),
                "target_tracks": int(len(target_features)),
                "empty_tracks": int(len(empty_features)),
                "cells_valid_in_both": int(np.count_nonzero(valid_pair)),
                "target_cell_counts": target_counts.tolist(),
                "empty_cell_counts": empty_counts.tolist(),
            })
            input_audit[f"{geometry}:{seed}:target"] = target_audit
            input_audit[f"{geometry}:{seed}:empty"] = empty_audit

        geometry_result = {}
        for detector_metric, comparisons in DETECTOR_TO_CAD.items():
            maps = per_seed_maps[detector_metric]
            pooled_detector_map = _average_maps(maps)
            metric_result = {
                "per_seed_group": {},
                "pooled_equal_seed_average": {},
            }
            for seed, detector_map in zip(seeds, maps):
                metric_result["per_seed_group"][str(seed)] = {}
                for cad_metric in comparisons:
                    metric_result["per_seed_group"][str(seed)][cad_metric] = (
                        spatial_correlations(detector_map, cad_maps[geometry][cad_metric])
                    )
            for cad_metric in cad_metrics:
                metric_result["pooled_equal_seed_average"][cad_metric] = (
                    spatial_correlations(
                        pooled_detector_map, cad_maps[geometry][cad_metric]
                    )
                )
            metric_result["pooled_detector_map"] = [
                [None if not np.isfinite(v) else float(v) for v in row]
                for row in pooled_detector_map
            ]
            geometry_result[detector_metric] = metric_result
        detector_results[geometry] = {
            "seed_group_audits": per_seed_counts,
            "metrics": geometry_result,
        }

    return {
        "schema_version": "hit-only-axial-covariance-v1.0",
        "purpose": (
            "Post-hoc explanatory comparison of six-plane hit-only position-angle "
            "covariance maps against independent CAD axial moments and chord counts; "
            "not classifier performance."
        ),
        "simulation_configuration": configuration,
        "run_metadata_audit": metadata,
        "hit_reconstruction": {
            "columns_read": HIT_COLUMNS,
            "explicitly_excluded": [
                "target_path_mm", "truth_tx_mrad", "truth_ty_mrad",
                "truth_kinetic_GeV",
            ],
            "track_coordinates": (
                "Upstream and downstream 3-plane least-squares lines are extrapolated "
                "to z=+8 mm; their position difference and slope difference form "
                "(delta-x_exit, delta-theta). The incoming x0,y0 are upstream-line "
                "intercepts at z=0."
            ),
            "covariance_entries": {
                "angular_variance": "Var(delta-theta)",
                "position_angle_covariance": "Cov(delta-x_exit,delta-theta)",
                "exit_position_variance": "Var(delta-x_exit)",
            },
            "target_minus_empty": (
                "Within-cell sample covariance of target tracks minus the matched "
                "empty-control sample covariance, computed separately per seed."
            ),
        },
        "cad_map_audit": cad_audit,
        "analysis_settings": {
            "analysis_window_mm": {"x": [-8.0, 8.0], "y": [-4.0, 4.0]},
            "grid": {"nx": NX, "ny": NY, "cell_width_mm": 1.0},
            "min_tracks_per_cell_in_each_sample": int(min_tracks_per_cell),
            "min_cad_rays_per_cell": int(min_rays_per_cell),
            "seed_groups": [int(seed) for seed in seeds],
            "aggregation": "equal-weight average across seed-group target-minus-empty maps",
            "correlation_note": (
                "Spatial-cell correlations are descriptive. Cells are spatially "
                "dependent; no independent-cell p-values or causal claims are made."
            ),
        },
        "detector_results": detector_results,
        "input_file_audit": input_audit,
        "interpretation_limits": [
            "Inputs are Geant4 simulated tracker hits, not measured ELSA data.",
            "The CAD moments are explanatory model predictors, never detector classifier inputs.",
            "The Fermi-Eyges moment interpretation is a small-angle approximation; Geant4 EM Option 4 transport and non-Gaussian tails require direct validation.",
            "Three detector seed groups and two CAD ray seeds are exploratory evidence only.",
            "Covariance differences can be affected by finite samples, acceptance, detector resolution, and hit-plane smearing.",
            "This analysis does not change or pass the failed Stage-B classifier gate.",
            "No fresh validation, sealed final-test seed use, or new Geant4 transport is performed.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hits-root", type=Path, required=True)
    parser.add_argument("--cad-moments-npz", type=Path, required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    parser.add_argument("--min-tracks-per-cell", type=int, default=10)
    parser.add_argument("--min-rays-per-cell", type=int, default=20)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = compare_covariance_maps(
        args.hits_root, args.cad_moments_npz, tuple(args.seeds),
        args.min_tracks_per_cell, args.min_rays_per_cell,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        geometry: {
            metric: {
                cad_metric: result["spearman_rho"]
                for cad_metric, result in metric_result["pooled_equal_seed_average"].items()
            }
            for metric, metric_result in record["metrics"].items()
        }
        for geometry, record in report["detector_results"].items()
        for metric in []  # kept empty in compact output; full maps are in JSON
    }, indent=2))


if __name__ == "__main__":
    main()
