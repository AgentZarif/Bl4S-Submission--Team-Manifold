#!/usr/bin/env python3
"""Summarize Stage-A seed-level spatial-map reproducibility."""
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
METRICS = (
    "median_dx_mrad_target_minus_empty",
    "median_dy_mrad_target_minus_empty",
    "central68_halfwidth_x_mrad_target_minus_empty",
    "central68_halfwidth_y_mrad_target_minus_empty",
    "mad_scale_x_mrad_target_minus_empty",
    "mad_scale_y_mrad_target_minus_empty",
    "median_radial_mrad_target_minus_empty",
)


def _grid(mapping: dict, metric: str) -> np.ndarray:
    values = mapping["target_minus_empty_descriptive"][metric]
    return np.asarray(
        [[np.nan if value is None else float(value) for value in row] for row in values],
        dtype=float,
    )


def _counts(mapping: dict) -> tuple[np.ndarray, np.ndarray]:
    target = np.asarray(mapping["target"]["counts"], dtype=int)
    empty = np.asarray(mapping["empty"]["counts"], dtype=int)
    return target, empty


def map_correlation(a: dict, b: dict, metric: str,
                    min_cell_tracks: int = 5) -> dict:
    """Pearson map correlation on cells adequately sampled in both seed pairs."""
    ga, gb = _grid(a, metric), _grid(b, metric)
    ta, ea = _counts(a)
    tb, eb = _counts(b)
    mask = (
        np.isfinite(ga) & np.isfinite(gb)
        & (ta >= min_cell_tracks) & (ea >= min_cell_tracks)
        & (tb >= min_cell_tracks) & (eb >= min_cell_tracks)
    )
    n = int(np.sum(mask))
    if n < 8:
        return {"correlation": None, "cells_used": n, "reason": "fewer than 8 adequately sampled cells"}
    xa, xb = ga[mask], gb[mask]
    if np.std(xa) == 0 or np.std(xb) == 0:
        return {"correlation": None, "cells_used": n, "reason": "zero spatial-map variance"}
    return {
        "correlation": float(np.corrcoef(xa, xb)[0, 1]),
        "cells_used": n,
        "reason": None,
    }


def load_pair(path: Path) -> dict:
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema_version") != "stageA-spatial-maps-1.0":
        raise ValueError(f"Unexpected Stage-A map schema in {path}")
    return report


def summarize(results_dir: Path, seeds: tuple[int, ...],
              min_cell_tracks: int = 5) -> dict:
    pairs: dict[tuple[str, int], dict] = {}
    expected = []
    for geometry in GEOMETRIES:
        for seed in seeds:
            path = results_dir / "maps" / geometry / f"seed-{seed}" / "spatial_maps.json"
            if not path.is_file():
                raise FileNotFoundError(f"Missing Stage-A map JSON: {path}")
            report = load_pair(path)
            if report["geometry"] != geometry or int(report["seed"]) != seed:
                raise ValueError(f"Geometry/seed metadata mismatch in {path}")
            pairs[(geometry, seed)] = report
            expected.append(str(path))

    widths = sorted(float(key) for key in next(iter(pairs.values()))["spatial_maps"])
    results = {}
    for width in widths:
        width_key = str(width)
        metric_results = {}
        for metric in METRICS:
            within = []
            between = []
            for geometry in GEOMETRIES:
                for sa, sb in combinations(seeds, 2):
                    a = pairs[(geometry, sa)]["spatial_maps"][width_key]
                    b = pairs[(geometry, sb)]["spatial_maps"][width_key]
                    item = map_correlation(a, b, metric, min_cell_tracks)
                    within.append({
                        "geometry": geometry, "seed_a": sa, "seed_b": sb, **item
                    })

            for ga, gb in combinations(GEOMETRIES, 2):
                for sa in seeds:
                    for sb in seeds:
                        a = pairs[(ga, sa)]["spatial_maps"][width_key]
                        b = pairs[(gb, sb)]["spatial_maps"][width_key]
                        item = map_correlation(a, b, metric, min_cell_tracks)
                        between.append({
                            "geometry_a": ga, "geometry_b": gb,
                            "seed_a": sa, "seed_b": sb, **item
                        })

            within_values = [x["correlation"] for x in within if x["correlation"] is not None]
            between_values = [x["correlation"] for x in between if x["correlation"] is not None]
            metric_results[metric] = {
                "within_class_seed_pair_correlations": within,
                "between_class_seed_pair_correlations": between,
                "within_class_median_correlation": (
                    float(np.median(within_values)) if within_values else None
                ),
                "between_class_median_correlation": (
                    float(np.median(between_values)) if between_values else None
                ),
                "median_within_minus_between": (
                    float(np.median(within_values) - np.median(between_values))
                    if within_values and between_values else None
                ),
                "n_within_pairs_with_correlation": len(within_values),
                "n_between_pairs_with_correlation": len(between_values),
            }
        results[width_key] = metric_results

    counts = {}
    for geometry in GEOMETRIES:
        counts[geometry] = {}
        for seed in seeds:
            report = pairs[(geometry, seed)]
            counts[geometry][str(seed)] = {
                "target": report["target_track_audit"],
                "empty": report["empty_track_audit"],
                "bin_stats": {
                    width: {
                        "target": report["spatial_maps"][width]["target"]["track_count_per_cell"],
                        "empty": report["spatial_maps"][width]["empty"]["track_count_per_cell"],
                    }
                    for width in report["spatial_maps"]
                },
            }

    return {
        "schema_version": "stageA-seed-map-summary-1.0",
        "purpose": (
            "Pilot-level seed reproducibility diagnostic. It compares same-class "
            "seed maps with different-class maps. It is not a classifier, hypothesis "
            "test, or final generalization estimate."
        ),
        "seeds": list(seeds),
        "geometries": list(GEOMETRIES),
        "min_cell_tracks_for_map_correlation": min_cell_tracks,
        "input_map_files": expected,
        "track_counts_and_occupancy": counts,
        "map_reproducibility_by_bin_width": results,
        "interpretation_warning": (
            "With only three seeds per class, pairwise map correlations are descriptive. "
            "The 5-fold event classifier from the smoke run is not an independent-seed "
            "test. Do not claim reliable architecture discrimination from this pilot."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=Path("results/stageA"))
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--min-cell-tracks", type=int, default=5)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = summarize(args.results_dir, tuple(args.seeds), args.min_cell_tracks)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "seeds": report["seeds"],
        "geometries": report["geometries"],
        "map_scales_mm": list(report["map_reproducibility_by_bin_width"]),
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
