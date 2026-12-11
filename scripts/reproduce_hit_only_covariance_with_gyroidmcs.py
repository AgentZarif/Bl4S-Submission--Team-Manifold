#!/usr/bin/env python3
"""Reproduce archived hit-only covariance maps using the GyroidMCS API."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from gyroidmcs.detector.observables import (
    COVARIANCE_METRICS,
    covariance_maps,
    subtract_empty_covariance_maps,
)
from gyroidmcs.detector.reconstruction import reconstruct_hit_only_csv

REPO_ROOT = Path(__file__).resolve().parents[1]
POSTPROCESSING = (
    REPO_ROOT / "GYROID_GEANT4_BENCHMARK_v2" / "postprocessing"
)
sys.path.insert(0, str(POSTPROCESSING))
from summarize_global_hit_scattering import inspect_run_metadata  # noqa: E402

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
SEEDS = (202612211, 202612212, 202612213)

REFERENCE_METRIC_NAMES = {
    "var_dx_exit_mm2": "var_dxexit_mm2",
    "cov_dx_exit_dtheta_x_mm_mrad": "cov_dxexit_dtheta_x_mm_mrad",
    "var_dtheta_x_mrad2": "var_dtheta_x_mrad2",
    "var_dy_exit_mm2": "var_dyexit_mm2",
    "cov_dy_exit_dtheta_y_mm_mrad": "cov_dyexit_dtheta_y_mm_mrad",
    "var_dtheta_y_mrad2": "var_dtheta_y_mrad2",
}


def _average_maps(maps: list[np.ndarray]) -> np.ndarray:
    stack = np.stack(maps, axis=0)
    finite = np.isfinite(stack)
    counts = np.sum(finite, axis=0)
    sums = np.sum(np.where(finite, stack, 0.0), axis=0)
    output = np.full(stack.shape[1:], np.nan, dtype=float)
    valid = counts > 0
    output[valid] = sums[valid] / counts[valid]
    return output


def reproduce(
    hits_root: Path,
    reference_path: Path,
    *,
    min_tracks_per_cell: int = 10,
    absolute_tolerance: float = 1.0e-8,
) -> dict:
    """Regenerate the archived pooled maps and compare them to the prior report."""
    metadata_audit = inspect_run_metadata(hits_root, SEEDS)
    reference = json.loads(reference_path.read_text(encoding="utf-8"))
    if set(reference.get("detector_results", {})) != set(GEOMETRIES):
        raise ValueError("reference report does not contain the four benchmark geometries")

    geometry_results = {}
    file_audit = {}
    maximum_absolute_difference = 0.0
    all_maps_match = True

    for geometry in GEOMETRIES:
        per_metric_maps = {metric: [] for metric in COVARIANCE_METRICS}
        seed_records = []

        for seed in SEEDS:
            target_path = (
                hits_root / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
            )
            empty_path = hits_root / "empty" / f"seed-{seed}" / "hits_empty.csv"

            target_tracks = reconstruct_hit_only_csv(target_path)
            empty_tracks = reconstruct_hit_only_csv(empty_path)
            target_cov = covariance_maps(
                target_tracks,
                min_tracks_per_cell=min_tracks_per_cell,
            )
            empty_cov = covariance_maps(
                empty_tracks,
                min_tracks_per_cell=min_tracks_per_cell,
            )
            difference = subtract_empty_covariance_maps(
                target_cov,
                empty_cov,
                min_tracks_in_each_sample=min_tracks_per_cell,
            )

            for metric in COVARIANCE_METRICS:
                per_metric_maps[metric].append(difference.maps[metric])

            seed_records.append(
                {
                    "seed": int(seed),
                    "target_tracks": int(len(target_tracks.features)),
                    "empty_tracks": int(len(empty_tracks.features)),
                    "valid_cells": int(np.count_nonzero(difference.valid_mask)),
                    "target_sha256": target_tracks.audit["sha256"],
                    "empty_sha256": empty_tracks.audit["sha256"],
                    "target_columns_used": target_tracks.audit["columns_used"],
                    "empty_columns_used": empty_tracks.audit["columns_used"],
                    "truth_and_cad_columns_used": False,
                }
            )
            file_audit[f"{geometry}:{seed}:target"] = target_tracks.audit
            file_audit[f"{geometry}:{seed}:empty"] = empty_tracks.audit

        geometry_metrics = {}
        for metric in COVARIANCE_METRICS:
            pooled = _average_maps(per_metric_maps[metric])
            reference_metric = REFERENCE_METRIC_NAMES[metric]
            ref_values = np.asarray(
                reference["detector_results"][geometry]["metrics"][reference_metric][
                    "pooled_detector_map"
                ],
                dtype=float,
            )
            if ref_values.shape != pooled.shape:
                raise AssertionError(
                    f"{geometry}/{metric}: map shape {pooled.shape} != {ref_values.shape}"
                )

            same_finite = np.isfinite(ref_values) == np.isfinite(pooled)
            if not np.all(same_finite):
                raise AssertionError(f"{geometry}/{metric}: finite-cell mask changed")

            finite = np.isfinite(ref_values) & np.isfinite(pooled)
            differences = np.abs(ref_values[finite] - pooled[finite])
            max_difference = (
                float(np.max(differences)) if differences.size else 0.0
            )
            maximum_absolute_difference = max(
                maximum_absolute_difference, max_difference
            )
            matches = max_difference <= absolute_tolerance
            all_maps_match = all_maps_match and matches

            geometry_metrics[metric] = {
                "valid_cell_count": int(np.count_nonzero(finite)),
                "max_absolute_difference_from_archived_report": max_difference,
                "absolute_tolerance": float(absolute_tolerance),
                "matches_archived_report": bool(matches),
                "pooled_map": [
                    [None if not np.isfinite(value) else float(value) for value in row]
                    for row in pooled
                ],
            }

        geometry_results[geometry] = {
            "seed_group_results": seed_records,
            "metrics": geometry_metrics,
        }

    result = {
        "schema": "gyroidmcs-hit-only-covariance-reproduction-1.0",
        "purpose": (
            "Reproduce archived 3.2 GeV/c hit-only covariance maps with the "
            "GyroidMCS reconstruction/observables API."
        ),
        "evidence_layer": "simulation",
        "simulation_configuration": metadata_audit["configuration"],
        "run_metadata_audit": metadata_audit,
        "analysis_settings": {
            "seed_groups": list(SEEDS),
            "analysis_window_mm": {"x_half_width": 8.0, "y_half_width": 4.0},
            "grid": {"nx": 16, "ny": 8, "cell_width_mm": 1.0},
            "min_tracks_per_cell": int(min_tracks_per_cell),
            "absolute_tolerance_vs_archived_report": float(absolute_tolerance),
            "track_reconstruction_columns": ["event", "plane", "x_mm", "y_mm"],
            "truth_and_cad_columns_used": False,
        },
        "reference_report": {
            "path": str(reference_path),
        },
        "file_audit": file_audit,
        "geometry_results": geometry_results,
        "maximum_absolute_difference": maximum_absolute_difference,
        "all_maps_match_archived_report": bool(all_maps_match),
        "interpretation_limits": [
            "The source is archived Geant4 simulation, not measured beam data.",
            "The test reproduces the previous analysis; it is not a new validation set.",
            "Three seed groups are an exploratory dataset and not an independent final-test sample.",
            "Agreement with an old script establishes implementation consistency, not physical-model validity.",
        ],
    }
    if not all_maps_match:
        raise AssertionError(
            "GyroidMCS covariance maps differ from the archived reference beyond "
            f"{absolute_tolerance:g}; maximum absolute difference "
            f"{maximum_absolute_difference:g}"
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hits-root", type=Path, required=True)
    parser.add_argument("--reference-json", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--min-tracks-per-cell", type=int, default=10)
    parser.add_argument("--absolute-tolerance", type=float, default=1.0e-8)
    args = parser.parse_args()

    report = reproduce(
        args.hits_root,
        args.reference_json,
        min_tracks_per_cell=args.min_tracks_per_cell,
        absolute_tolerance=args.absolute_tolerance,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "all_maps_match_archived_report": report["all_maps_match_archived_report"],
                "maximum_absolute_difference": report["maximum_absolute_difference"],
                "geometry_count": len(report["geometry_results"]),
                "metric_count_per_geometry": len(COVARIANCE_METRICS),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
