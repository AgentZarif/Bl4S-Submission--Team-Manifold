#!/usr/bin/env python3
"""Build detector-only spatial scattering maps for the Stage-A gyroid pilot."""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

PLANE_Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
DEFAULT_BIN_WIDTHS_MM = (0.5, 1.0, 2.0, 3.5)


def fit_slope(z: np.ndarray, values: np.ndarray) -> float:
    z0 = z - z.mean()
    return float(np.dot(z0, values - values.mean()) / np.dot(z0, z0))


def reconstruct_hit_file(path: Path, half_width_mm: float = 7.0) -> tuple[np.ndarray, dict]:
    """Return rows [x0_mm,y0_mm,delta_theta_x_mrad,delta_theta_y_mrad].

    The reconstruction uses only the six hit positions. Truth columns and Geant4
    target_path_mm are intentionally ignored.
    """
    events: dict[int, dict[int, tuple[float, float]]] = defaultdict(dict)
    rows = 0
    duplicates = 0
    invalid_planes = 0
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: required columns missing: {sorted(required)}")
        for row in reader:
            rows += 1
            event = int(row["event"])
            plane = int(row["plane"])
            if not 0 <= plane < 6:
                invalid_planes += 1
                continue
            if plane in events[event]:
                duplicates += 1
                continue
            events[event][plane] = (float(row["x_mm"]), float(row["y_mm"]))

    tracks = []
    complete = 0
    inside = 0
    for planes in events.values():
        if not all(i in planes for i in range(6)):
            continue
        complete += 1
        x = np.array([planes[i][0] for i in range(6)], dtype=float)
        y = np.array([planes[i][1] for i in range(6)], dtype=float)
        tx_up = fit_slope(PLANE_Z_MM[:3], x[:3])
        ty_up = fit_slope(PLANE_Z_MM[:3], y[:3])
        x0 = float(x[:3].mean() - tx_up * PLANE_Z_MM[:3].mean())
        y0 = float(y[:3].mean() - ty_up * PLANE_Z_MM[:3].mean())
        if abs(x0) > half_width_mm or abs(y0) > half_width_mm:
            continue
        inside += 1
        tx_down = fit_slope(PLANE_Z_MM[3:], x[3:])
        ty_down = fit_slope(PLANE_Z_MM[3:], y[3:])
        tracks.append((x0, y0, (tx_down - tx_up) * 1000.0,
                       (ty_down - ty_up) * 1000.0))

    array = np.asarray(tracks, dtype=float).reshape((-1, 4))
    return array, {
        "csv_rows": rows,
        "events_with_any_hit": len(events),
        "complete_six_plane_tracks": complete,
        "tracks_inside_analysis_window": inside,
        "incomplete_events_with_some_hits": len(events) - complete,
        "duplicate_plane_rows": duplicates,
        "out_of_range_plane_rows": invalid_planes,
        "analysis_window_mm": [-half_width_mm, half_width_mm],
        "truth_columns_used": False,
        "geant4_target_path_used": False,
    }


def _central68(values: np.ndarray) -> float | None:
    if len(values) < 3:
        return None
    return float((np.quantile(values, 0.84) - np.quantile(values, 0.16)) / 2.0)


def _mad_scale(values: np.ndarray) -> float | None:
    if len(values) < 2:
        return None
    med = np.median(values)
    return float(1.4826 * np.median(np.abs(values - med)))


def build_map(tracks: np.ndarray, half_width_mm: float, bin_width_mm: float) -> dict:
    n_bins_float = (2.0 * half_width_mm) / bin_width_mm
    n_bins = int(round(n_bins_float))
    if not math.isclose(n_bins_float, n_bins, rel_tol=0.0, abs_tol=1e-9):
        raise ValueError("bin_width_mm must divide the full analysis window exactly")
    counts = np.zeros((n_bins, n_bins), dtype=int)
    names = (
        "median_dx_mrad", "median_dy_mrad",
        "central68_halfwidth_x_mrad", "central68_halfwidth_y_mrad",
        "mad_scale_x_mrad", "mad_scale_y_mrad",
        "median_radial_mrad", "mean_square_x_mrad2", "mean_square_y_mrad2",
        "fraction_radial_gt_1mrad", "fraction_radial_gt_2mrad",
        "fraction_radial_gt_4mrad",
    )
    maps = {name: [[None for _ in range(n_bins)] for _ in range(n_bins)] for name in names}
    if len(tracks):
        ix = np.floor((tracks[:, 0] + half_width_mm) / bin_width_mm).astype(int)
        iy = np.floor((tracks[:, 1] + half_width_mm) / bin_width_mm).astype(int)
        ix = np.clip(ix, 0, n_bins - 1)
        iy = np.clip(iy, 0, n_bins - 1)
        groups: dict[tuple[int, int], list[int]] = defaultdict(list)
        for row, (i, j) in enumerate(zip(ix, iy)):
            groups[(int(i), int(j))].append(row)

        for (i, j), indexes in groups.items():
            local = tracks[np.asarray(indexes, dtype=int)]
            dx, dy = local[:, 2], local[:, 3]
            radial = np.hypot(dx, dy)
            counts[i, j] = len(local)
            vals = {
                "median_dx_mrad": float(np.median(dx)),
                "median_dy_mrad": float(np.median(dy)),
                "central68_halfwidth_x_mrad": _central68(dx),
                "central68_halfwidth_y_mrad": _central68(dy),
                "mad_scale_x_mrad": _mad_scale(dx),
                "mad_scale_y_mrad": _mad_scale(dy),
                "median_radial_mrad": float(np.median(radial)),
                "mean_square_x_mrad2": float(np.mean(dx * dx)),
                "mean_square_y_mrad2": float(np.mean(dy * dy)),
                "fraction_radial_gt_1mrad": float(np.mean(radial > 1.0)),
                "fraction_radial_gt_2mrad": float(np.mean(radial > 2.0)),
                "fraction_radial_gt_4mrad": float(np.mean(radial > 4.0)),
            }
            for name, value in vals.items():
                maps[name][i][j] = value

    return {
        "bin_width_mm": bin_width_mm,
        "n_bins_per_axis": n_bins,
        "counts": counts.tolist(),
        "metrics": maps,
        "track_count_total": int(np.sum(counts)),
        "track_count_per_cell": {
            "min": int(np.min(counts)),
            "median": float(np.median(counts)),
            "max": int(np.max(counts)),
            "nonempty_cells": int(np.sum(counts > 0)),
            "cells_at_least_5_tracks": int(np.sum(counts >= 5)),
            "cells_at_least_10_tracks": int(np.sum(counts >= 10)),
            "cells_at_least_25_tracks": int(np.sum(counts >= 25)),
            "cells_at_least_50_tracks": int(np.sum(counts >= 50)),
        },
    }


def subtract_maps(target: dict, empty: dict) -> dict:
    """Descriptive target-minus-empty map differences; not variance deconvolution."""
    output = {}
    target_metrics = target["metrics"]
    empty_metrics = empty["metrics"]
    for name, grid in target_metrics.items():
        empty_grid = empty_metrics[name]
        delta = []
        for i, row in enumerate(grid):
            drow = []
            for j, value in enumerate(row):
                other = empty_grid[i][j]
                drow.append(None if value is None or other is None else float(value - other))
            delta.append(drow)
        output[name + "_target_minus_empty"] = delta
    return output


def analyse_pair(target_path: Path, empty_path: Path, geometry: str, seed: int,
                 output_path: Path, half_width_mm: float = 7.0,
                 bin_widths_mm: tuple[float, ...] = DEFAULT_BIN_WIDTHS_MM) -> dict:
    target_tracks, target_audit = reconstruct_hit_file(target_path, half_width_mm)
    empty_tracks, empty_audit = reconstruct_hit_file(empty_path, half_width_mm)
    maps = {}
    for width in bin_widths_mm:
        target_map = build_map(target_tracks, half_width_mm, width)
        empty_map = build_map(empty_tracks, half_width_mm, width)
        maps[str(width)] = {
            "target": target_map,
            "empty": empty_map,
            "target_minus_empty_descriptive": subtract_maps(target_map, empty_map),
        }
    report = {
        "schema_version": "stageA-spatial-maps-1.0",
        "geometry": geometry,
        "seed": seed,
        "analysis": {
            "beam_momentum_GeV_c": 2.5,
            "analysis_window_mm": [-half_width_mm, half_width_mm],
            "bin_widths_mm": list(bin_widths_mm),
            "primary_observables": ["x0_mm", "y0_mm", "delta_theta_x_mrad", "delta_theta_y_mrad"],
            "forbidden_inputs": ["truth_*", "target_path_mm", "target identity", "random seed"],
            "map_difference_note": "Target-minus-empty metric differences are descriptive only; do not interpret as exact deconvolution of non-Gaussian widths.",
        },
        "target_input": str(target_path),
        "empty_input": str(empty_path),
        "target_track_audit": target_audit,
        "empty_track_audit": empty_audit,
        "spatial_maps": maps,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--empty", type=Path, required=True)
    parser.add_argument("--geometry", required=True, choices=("network4", "network8", "sheet4", "sheet8"))
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--half-width-mm", type=float, default=7.0)
    parser.add_argument("--bin-widths-mm", type=float, nargs="+", default=list(DEFAULT_BIN_WIDTHS_MM))
    args = parser.parse_args()
    report = analyse_pair(args.target, args.empty, args.geometry, args.seed,
                          args.output, args.half_width_mm, tuple(args.bin_widths_mm))
    print(json.dumps({
        "geometry": report["geometry"],
        "seed": report["seed"],
        "target_tracks": report["target_track_audit"]["tracks_inside_analysis_window"],
        "empty_tracks": report["empty_track_audit"]["tracks_inside_analysis_window"],
        "map_files": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
