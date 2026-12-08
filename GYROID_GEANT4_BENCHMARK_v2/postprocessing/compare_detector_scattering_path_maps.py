#!/usr/bin/env python3
"""Compare hit-only scattering maps with independent CAD ray-path maps.

This is a descriptive post-hoc map correlation, not a classifier. The hit reader
accesses only event, plane, x_mm and y_mm; it never reads target_path_mm or any
truth_* columns. The CAD map is built separately from geometry-only NPZ files.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Iterable

import numpy as np

from summarize_global_hit_scattering import inspect_run_metadata

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
PLANE_Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
X_HALF_MM, Y_HALF_MM = 8.0, 4.0
NX, NY = 16, 8


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fit_slope(z: np.ndarray, values: np.ndarray) -> float:
    z0 = z - np.mean(z)
    denominator = float(np.dot(z0, z0))
    if denominator <= 0:
        raise ValueError("Cannot fit a slope with zero z variance")
    return float(np.dot(z0, values - np.mean(values)) / denominator)


def read_hit_only_tracks(
    path: Path, target_offset_x_mm: float = 0.0, target_offset_y_mm: float = 0.0
) -> tuple[np.ndarray, dict]:
    """Reconstruct [x0,y0,dtheta_x,dtheta_y] from tracker hit columns only."""
    events: dict[int, dict[int, tuple[float, float]]] = defaultdict(dict)
    rows = 0
    duplicates = 0
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: missing required hit columns {sorted(required)}")
        # Intentionally read only these four fields. target_path_mm and truth_*
        # may exist in the CSV but are never accessed.
        for row in reader:
            rows += 1
            event = int(row["event"])
            plane = int(row["plane"])
            if not 0 <= plane < 6:
                continue
            if plane in events[event]:
                duplicates += 1
                continue
            events[event][plane] = (float(row["x_mm"]), float(row["y_mm"]))

    z_up, z_down = PLANE_Z_MM[:3], PLANE_Z_MM[3:]
    tracks = []
    complete = 0
    for planes in events.values():
        if not all(index in planes for index in range(6)):
            continue
        complete += 1
        x = np.array([planes[index][0] for index in range(6)], dtype=float)
        y = np.array([planes[index][1] for index in range(6)], dtype=float)
        tx_up = fit_slope(z_up, x[:3])
        ty_up = fit_slope(z_up, y[:3])
        tx_down = fit_slope(z_down, x[3:])
        ty_down = fit_slope(z_down, y[3:])
        # Upstream line intercept at z=0, matching the existing Stage-A map code.
        x0 = float(np.mean(x[:3]) - tx_up * np.mean(z_up))
        y0 = float(np.mean(y[:3]) - ty_up * np.mean(z_up))
        # Register before the analysis-window cut so translated targets use the
        # same target-relative footprint as the centred CAD maps.
        x0 -= target_offset_x_mm
        y0 -= target_offset_y_mm
        if abs(x0) > X_HALF_MM or abs(y0) > Y_HALF_MM:
            continue
        tracks.append((x0, y0, (tx_down - tx_up) * 1000.0,
                       (ty_down - ty_up) * 1000.0))

    array = np.asarray(tracks, dtype=float).reshape((-1, 4))
    return array, {
        "file": str(path),
        "sha256": sha256_file(path),
        "csv_rows": rows,
        "events_with_any_hit": len(events),
        "complete_six_plane_tracks": complete,
        "tracks_in_16x8mm_analysis_window": int(len(array)),
        "duplicate_plane_rows_ignored": duplicates,
        "reconstruction_columns_used": ["event", "plane", "x_mm", "y_mm"],
        "target_offset_registration_mm": {"x": float(target_offset_x_mm), "y": float(target_offset_y_mm)},
        "truth_or_target_path_columns_read": False,
    }


def _group_cells(tracks: np.ndarray) -> dict[tuple[int, int], np.ndarray]:
    if len(tracks) == 0:
        return {}
    ix = np.floor(tracks[:, 0] + X_HALF_MM).astype(int)
    iy = np.floor(tracks[:, 1] + Y_HALF_MM).astype(int)
    ix = np.clip(ix, 0, NX - 1)
    iy = np.clip(iy, 0, NY - 1)
    groups: dict[tuple[int, int], list[int]] = defaultdict(list)
    for index, (i, j) in enumerate(zip(ix, iy)):
        groups[(int(i), int(j))].append(index)
    return {
        key: tracks[np.asarray(indexes, dtype=int)]
        for key, indexes in groups.items()
    }


def detector_metric_map(
    tracks: np.ndarray, metric: str, min_cell_tracks: int
) -> tuple[np.ndarray, np.ndarray]:
    values = np.full((NX, NY), np.nan, dtype=float)
    counts = np.zeros((NX, NY), dtype=int)
    for (i, j), local in _group_cells(tracks).items():
        counts[i, j] = len(local)
        if len(local) < min_cell_tracks:
            continue
        dx, dy = local[:, 2], local[:, 3]
        radial = np.hypot(dx, dy)
        if metric == "central68_x":
            values[i, j] = (np.quantile(dx, 0.84) - np.quantile(dx, 0.16)) / 2.0
        elif metric == "central68_y":
            values[i, j] = (np.quantile(dy, 0.84) - np.quantile(dy, 0.16)) / 2.0
        elif metric == "median_radial":
            values[i, j] = float(np.median(radial))
        else:
            raise ValueError(f"Unknown detector metric: {metric}")
    return values, counts


def _rank_average(values: np.ndarray) -> np.ndarray:
    """Average ranks for ties (stable and dependency-free)."""
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values), dtype=float)
    sorted_values = values[order]
    start = 0
    while start < len(values):
        end = start + 1
        while end < len(values) and sorted_values[end] == sorted_values[start]:
            end += 1
        average_rank = (start + 1 + end) / 2.0  # one-based rank interval
        ranks[order[start:end]] = average_rank
        start = end
    return ranks


def _correlations(x: np.ndarray, y: np.ndarray) -> dict:
    if len(x) < 8 or np.std(x) <= 1e-12 or np.std(y) <= 1e-12:
        return {"n_cells": int(len(x)), "pearson_r": None, "spearman_rho": None}
    return {
        "n_cells": int(len(x)),
        "pearson_r": float(np.corrcoef(x, y)[0, 1]),
        "spearman_rho": float(np.corrcoef(_rank_average(x), _rank_average(y))[0, 1]),
    }


def build_geometry_path_maps(npz_paths: Iterable[Path], min_cell_rays: int) -> tuple[dict, dict]:
    """Combine ray samples into target-relative CAD mean-path and void-fraction maps."""
    paths = [Path(path) for path in npz_paths]
    if not paths:
        raise ValueError("At least one --geometry-npz file is required")
    all_x0, all_y0 = [], []
    all_paths = {geometry: [] for geometry in GEOMETRIES}
    input_audit = []
    offsets = set()
    for path in paths:
        with np.load(path) as data:
            required = {"x_entry_mm", "y_entry_mm", "tx", "ty"}
            required.update(f"path_{geometry}_mm" for geometry in GEOMETRIES)
            if not required.issubset(data.files):
                raise ValueError(f"{path}: missing NPZ arrays {sorted(required-set(data.files))}")
            if "target_offset_x_mm" in data.files:
                dx = float(np.ravel(data["target_offset_x_mm"])[0])
                dy = float(np.ravel(data["target_offset_y_mm"])[0])
            else:
                dx = dy = 0.0
            offsets.add((dx, dy))
            if "x_target_relative_mm" in data.files:
                x0 = np.asarray(data["x_target_relative_mm"], dtype=float) + data["tx"] * 8.0
                y0 = np.asarray(data["y_target_relative_mm"], dtype=float) + data["ty"] * 8.0
            else:
                x0 = np.asarray(data["x_entry_mm"] + data["tx"] * 8.0 - dx, dtype=float)
                y0 = np.asarray(data["y_entry_mm"] + data["ty"] * 8.0 - dy, dtype=float)
            all_x0.append(x0)
            all_y0.append(y0)
            for geometry in GEOMETRIES:
                all_paths[geometry].append(np.asarray(data[f"path_{geometry}_mm"], dtype=float))
        input_audit.append({"file": str(path), "sha256": sha256_file(path)})

    if len(offsets) != 1:
        raise ValueError(f"Geometry NPZ files contain inconsistent target offsets: {sorted(offsets)}")
    offset_x, offset_y = next(iter(offsets))
    x0 = np.concatenate(all_x0)
    y0 = np.concatenate(all_y0)
    inside = (
        (x0 >= -X_HALF_MM) & (x0 < X_HALF_MM)
        & (y0 >= -Y_HALF_MM) & (y0 < Y_HALF_MM)
    )
    x0, y0 = x0[inside], y0[inside]
    ix = np.floor(x0 + X_HALF_MM).astype(int)
    iy = np.floor(y0 + Y_HALF_MM).astype(int)
    flat = ix * NY + iy
    order = np.argsort(flat, kind="mergesort")
    sorted_flat = flat[order]
    starts = np.r_[0, np.flatnonzero(np.diff(sorted_flat)) + 1] if len(sorted_flat) else np.array([], dtype=int)
    ends = np.r_[starts[1:], len(sorted_flat)] if len(sorted_flat) else np.array([], dtype=int)

    cad_metric_names = (
        "mean_path_mm", "zero_path_fraction", "mean_nonzero_path_mm",
        "median_nonzero_path_mm", "q90_path_mm", "q95_path_mm", "path_std_mm",
    )
    maps = {}
    for geometry in GEOMETRIES:
        sample_all = np.concatenate(all_paths[geometry])[inside][order]
        metric_arrays = {
            metric: np.full((NX, NY), np.nan, dtype=float)
            for metric in cad_metric_names
        }
        counts = np.zeros((NX, NY), dtype=int)
        for start, end in zip(starts, ends):
            i, j = divmod(int(sorted_flat[start]), NY)
            n = int(end - start)
            counts[i, j] = n
            sample = sample_all[start:end]
            if n < min_cell_rays:
                continue
            if not np.all(np.isfinite(sample)) or np.any(sample < -1e-9):
                raise ValueError(f"{geometry}: invalid CAD path values in cell {(i, j)}")
            sample = np.maximum(sample, 0.0)
            nonzero = sample[sample > 1.0e-9]
            metric_arrays["mean_path_mm"][i, j] = float(np.mean(sample))
            metric_arrays["zero_path_fraction"][i, j] = float(np.mean(sample <= 1.0e-9))
            metric_arrays["q90_path_mm"][i, j] = float(np.quantile(sample, 0.90))
            metric_arrays["q95_path_mm"][i, j] = float(np.quantile(sample, 0.95))
            metric_arrays["path_std_mm"][i, j] = float(np.std(sample, ddof=1)) if n > 1 else 0.0
            if len(nonzero):
                metric_arrays["mean_nonzero_path_mm"][i, j] = float(np.mean(nonzero))
                metric_arrays["median_nonzero_path_mm"][i, j] = float(np.median(nonzero))
        maps[geometry] = {**metric_arrays, "ray_counts": counts}

    audit = {
        "npz_inputs": input_audit,
        "total_common_rays": int(sum(len(v) for v in all_paths["network4"])),
        "rays_inside_comparison_window": int(len(x0)),
        "target_offset_mm": {"x": float(offset_x), "y": float(offset_y)},
        "coordinate": "target-relative entrance ray extrapolated to z=0",
        "bins": {"x": NX, "y": NY, "width_mm": 1.0, "x_range_mm": [-8, 8], "y_range_mm": [-4, 4]},
        "min_rays_per_geometry_cell": int(min_cell_rays),
    }
    return maps, audit


def compare_maps(
    hits_root: Path,
    seeds: list[int],
    geometry_maps: dict,
    min_cell_tracks: int,
    min_seeds_per_cell: int,
    target_offset_x_mm: float = 0.0,
    target_offset_y_mm: float = 0.0,
) -> dict:
    metadata_audit = inspect_run_metadata(hits_root, tuple(seeds))
    configuration = metadata_audit["configuration"]
    metrics = ("central68_x", "central68_y", "median_radial")
    cad_metrics = (
        "mean_path_mm", "zero_path_fraction", "mean_nonzero_path_mm",
        "median_nonzero_path_mm", "q90_path_mm", "q95_path_mm", "path_std_mm",
    )
    results = {}
    input_audit = {}

    for geometry in GEOMETRIES:
        # Cache the detector-only maps once per seed/geometry/metric. The previous
        # implementation reread and rehashed each CSV for every CAD descriptor.
        detector_cache = {metric: {"differences": [], "valid_masks": []}
                          for metric in metrics}
        geometry_counts = geometry_maps[geometry]["ray_counts"]

        for seed in seeds:
            target_path = hits_root / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
            empty_path = hits_root / "empty" / f"seed-{seed}" / "hits_empty.csv"
            target_tracks, target_audit = read_hit_only_tracks(
                target_path, target_offset_x_mm, target_offset_y_mm
            )
            empty_tracks, empty_audit = read_hit_only_tracks(
                empty_path, target_offset_x_mm, target_offset_y_mm
            )
            input_audit[f"{geometry}:{seed}:target"] = target_audit
            input_audit[f"{geometry}:{seed}:empty"] = empty_audit

            for metric in metrics:
                target_map, target_counts = detector_metric_map(
                    target_tracks, metric, min_cell_tracks
                )
                empty_map, empty_counts = detector_metric_map(
                    empty_tracks, metric, min_cell_tracks
                )
                difference = target_map - empty_map
                valid = (
                    np.isfinite(target_map) & np.isfinite(empty_map)
                    & (target_counts >= min_cell_tracks)
                    & (empty_counts >= min_cell_tracks)
                )
                detector_cache[metric]["differences"].append(difference)
                detector_cache[metric]["valid_masks"].append(valid)

        results[geometry] = {}
        for cad_metric in cad_metrics:
            geometry_map = geometry_maps[geometry][cad_metric]
            results[geometry][cad_metric] = {}

            for metric in metrics:
                seed_differences = detector_cache[metric]["differences"]
                seed_valid_masks = detector_cache[metric]["valid_masks"]
                seed_results = []

                for seed, difference, valid in zip(seeds, seed_differences, seed_valid_masks):
                    mask = valid & np.isfinite(geometry_map)
                    seed_results.append({
                        "seed": int(seed),
                        **_correlations(difference[mask], geometry_map[mask]),
                    })

                stacked = np.stack(seed_differences)
                valid_stack = np.stack(seed_valid_masks)
                n_seed_valid = np.sum(valid_stack, axis=0)
                pooled_detector = np.divide(
                    np.nansum(np.where(valid_stack, stacked, np.nan), axis=0),
                    n_seed_valid,
                    out=np.full((NX, NY), np.nan),
                    where=n_seed_valid > 0,
                )
                pooled_mask = (
                    np.isfinite(pooled_detector)
                    & np.isfinite(geometry_map)
                    & (n_seed_valid >= min_seeds_per_cell)
                    & (geometry_counts >= 1)
                )
                results[geometry][cad_metric][metric] = {
                    "per_seed_target_minus_empty_correlations": seed_results,
                    "pooled_seed_average_target_minus_empty": _correlations(
                        pooled_detector[pooled_mask], geometry_map[pooled_mask]
                    ),
                    "pooled_cells_requiring_at_least_n_seeds": int(min_seeds_per_cell),
                }

    return {
        "schema_version": "detector-cad-path-map-correlation-2.1",
        "purpose": (
            f"Exploratory detector/CAD map comparison for {float(configuration['momentum_GeV_c']):g} "
            f"GeV/c {configuration['beam_profile']} Geant4 EM Option {configuration['em_option']}; "
            "not a classifier."
        ),
        "simulation_configuration": configuration,
        "run_metadata_audit": metadata_audit,
        "hit_reconstruction": {
            "source_columns_used": ["event", "plane", "x_mm", "y_mm"],
            "explicitly_excluded": ["target_path_mm", "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV"],
            "tracker_z_mm": PLANE_Z_MM.tolist(),
            "track_direction_change": "downstream fitted slope minus upstream fitted slope, in mrad",
            "map_coordinate": "upstream fitted line intercept at z=0, shifted into target-relative coordinates",
            "target_offset_mm": {"x": float(target_offset_x_mm), "y": float(target_offset_y_mm)},
            "map_grid": {"x_bins": NX, "y_bins": NY, "bin_width_mm": 1.0, "x_range_mm": [-8, 8], "y_range_mm": [-4, 4]},
            "detector_minimum_tracks_per_cell": int(min_cell_tracks),
            "hit_csv_files_loaded_once_per_geometry_seed": True,
        },
        "geometry_map": geometry_maps["__audit__"],
        "min_seed_maps_per_pooled_cell": int(min_seeds_per_cell),
        "input_seed_groups": [int(seed) for seed in seeds],
        "hit_csv_audit": input_audit,
        "results": results,
        "interpretation_limits": [
            "Hit data are Geant4 simulation, not real beamline measurements.",
            "CAD path-distribution descriptors are generated independently and used only after hit-only reconstruction; no path/truth values enter detector observables.",
            "Spatial cells are not independent observations. Correlations are descriptive; no naive cell-wise p-values or causal claims are made.",
            "The result applies only to the simulated beam profile, alignment, energy, tracker and sample model that produced the inputs.",
            "The Stage-B independent four-class validation failure is unchanged; this is not classifier validation or classification accuracy.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hits-root", type=Path, required=True,
                        help="Extracted 3.2 GeV pilot directory containing targets/ and empty/")
    parser.add_argument("--geometry-npz", type=Path, action="append", required=True,
                        help="Geometry ray_data.npz for the beam/offset scenario; repeat to combine samples with the same settings")
    parser.add_argument("--seeds", type=int, nargs="+",
                        default=[202612211, 202612212, 202612213])
    parser.add_argument("--min-cell-tracks", type=int, default=5)
    parser.add_argument("--min-cell-rays", type=int, default=20)
    parser.add_argument("--min-seeds-per-cell", type=int, default=2)
    parser.add_argument("--target-offset-x-mm", type=float, default=None)
    parser.add_argument("--target-offset-y-mm", type=float, default=None)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.min_seeds_per_cell < 1 or args.min_seeds_per_cell > len(args.seeds):
        raise ValueError("min-seeds-per-cell must be between 1 and the number of seeds")
    geometry_maps, geometry_audit = build_geometry_path_maps(
        args.geometry_npz, args.min_cell_rays
    )
    geometry_maps["__audit__"] = geometry_audit
    offset = geometry_audit["target_offset_mm"]
    dx = offset["x"] if args.target_offset_x_mm is None else args.target_offset_x_mm
    dy = offset["y"] if args.target_offset_y_mm is None else args.target_offset_y_mm
    if not (np.isclose(dx, offset["x"]) and np.isclose(dy, offset["y"])):
        raise ValueError("Detector target offsets must match the CAD NPZ target offsets")
    report = compare_maps(
        args.hits_root, args.seeds, geometry_maps,
        args.min_cell_tracks, args.min_seeds_per_cell, dx, dy,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        geometry: {
            metric: {
                cad_metric: report["results"][geometry][cad_metric][metric]["pooled_seed_average_target_minus_empty"]
                for cad_metric in ("mean_path_mm", "zero_path_fraction", "mean_nonzero_path_mm", "median_nonzero_path_mm", "q90_path_mm", "q95_path_mm", "path_std_mm")
            }
            for metric in ("central68_x", "central68_y", "median_radial")
        }
        for geometry in GEOMETRIES
    }, indent=2))


if __name__ == "__main__":
    main()
