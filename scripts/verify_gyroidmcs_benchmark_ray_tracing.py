#!/usr/bin/env python3
"""Exercise GyroidMCS VTK ray tracing on all four real benchmark STLs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from gyroidmcs.geometry.rays import OddIntersectionError, STLRayTracer

GEOMETRIES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}

# Fixed-seed generic off-axis target-relative vertical line probes in millimetres.
# Axis-aligned/symmetry-axis rays can run exactly through triangulation seams;
# those are separately handled by strict odd-intersection diagnostics.
PROBE_SEED = 20261211
PROBE_COUNT = 24


def generate_probe_positions() -> np.ndarray:
    rng = np.random.default_rng(PROBE_SEED)
    return rng.uniform(-6.5, 6.5, size=(PROBE_COUNT, 2))


def verify_ray_tracing(geometry_dir: Path) -> dict:
    results = {}
    for geometry, filename in GEOMETRIES.items():
        mesh = geometry_dir / filename
        tracer = STLRayTracer.from_stl(
            mesh,
            centre_mm=(0.0, 0.0, 8.0),
        )
        rays = []
        for x_mm, y_mm in generate_probe_positions():
            try:
                result = tracer.trace_segment(
                    (float(x_mm), float(y_mm), -8.001),
                    (float(x_mm), float(y_mm), 8.001),
                    locator_tolerance_mm=1.0e-9,
                    dedup_tolerance_mm=1.0e-6,
                )
            except OddIntersectionError as exc:
                raise AssertionError(
                    f"{geometry} ray at ({x_mm:.9f}, {y_mm:.9f}) mm: {exc}"
                ) from exc
            if not np.isfinite(result.total_path_mm) or result.total_path_mm < 0:
                raise AssertionError(
                    f"{geometry} at ({x_mm}, {y_mm}): invalid path length"
                )
            if result.chord_count != len(result.chord_lengths_mm):
                raise AssertionError(f"{geometry}: chord-count mismatch")
            if not np.all(np.isfinite(result.chord_lengths_mm)):
                raise AssertionError(f"{geometry}: non-finite chord length")
            if np.any(result.chord_lengths_mm <= 0):
                raise AssertionError(f"{geometry}: non-positive chord length")

            rays.append(
                {
                    "x_mm": float(x_mm),
                    "y_mm": float(y_mm),
                    "total_path_mm": result.total_path_mm,
                    "chord_count": result.chord_count,
                    "chord_lengths_mm": result.chord_lengths_mm.tolist(),
                }
            )

        results[geometry] = {
            "file": filename,
            "sha256": tracer.source_sha256,
            "probe_count": len(rays),
            "probe_seed": PROBE_SEED,
            "probes": rays,
            "all_paths_finite": True,
            "odd_intersection_policy": "raise",
            "dedup_tolerance_mm": 1.0e-6,
            "locator_tolerance_mm": 1.0e-9,
        }
    return {
        "schema": "gyroidmcs-benchmark-ray-probe-1.0",
        "evidence_layer": "cad",
        "geometry_dir": str(geometry_dir),
        "probe_seed": PROBE_SEED,
        "probe_count_per_geometry": PROBE_COUNT,
        "geometries": results,
        "interpretation_limits": [
            "These are deterministic straight-ray geometry checks, not Geant4 transport.",
            "The six probe rays are software integration fixtures, not a beam-distribution estimate.",
            "Finite paths and chord counts do not establish detector observability.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    result = verify_ray_tracing(args.geometry_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                name: {
                    "probe_count": row["probe_count"],
                    "mean_path_mm": float(
                        np.mean([probe["total_path_mm"] for probe in row["probes"]])
                    ),
                    "total_chords": int(
                        sum(probe["chord_count"] for probe in row["probes"])
                    ),
                    "sha256": row["sha256"],
                }
                for name, row in result["geometries"].items()
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
