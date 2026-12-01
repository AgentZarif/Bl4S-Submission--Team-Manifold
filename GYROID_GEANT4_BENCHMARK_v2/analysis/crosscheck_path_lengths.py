#!/usr/bin/env python3
"""Independent STL ray-intersection cross-check of Geant4 primary path lengths.

The ray is reconstructed from the three upstream tracker hits, before the target.
Its straight-line path through the binary STL is compared event-by-event with the
Geant4 primary-track step-length sum saved in target_path_mm. Zero-material paths
are retained. The comparison is a geometry check, not a replacement for Geant4:
multiple scattering inside the target makes the actual Geant4 path curved.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import vtk

PLANE_Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
GEOMETRIES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}
RUNS = [
    ("opt4", "network4"), ("opt4", "network8"),
    ("opt4", "sheet4"), ("opt4", "sheet8"),
    ("opt3", "network4"), ("opt3", "sheet4"),
]


def fit_slope(z: np.ndarray, values: np.ndarray) -> float:
    z0 = z - z.mean()
    return float(np.dot(z0, values - values.mean()) / np.dot(z0, z0))


def read_events(path: Path) -> dict[int, dict[int, dict[str, float]]]:
    events: dict[int, dict[int, dict[str, float]]] = defaultdict(dict)
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"event", "plane", "x_mm", "y_mm", "target_path_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: required columns missing: {sorted(required)}")
        for row in reader:
            event = int(row["event"])
            plane = int(row["plane"])
            events[event][plane] = {
                "x": float(row["x_mm"]),
                "y": float(row["y_mm"]),
                "path": float(row["target_path_mm"]),
            }
    return events


def build_locator(stl_path: Path):
    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(stl_path))
    reader.Update()
    if reader.GetOutput().GetNumberOfCells() <= 0:
        raise ValueError(f"No STL facets read from {stl_path}")

    # Source STL spans z=[0,16] mm; Geant4 target is centred at z=0.
    transform = vtk.vtkTransform()
    transform.Translate(0.0, 0.0, -8.0)
    transform_filter = vtk.vtkTransformFilter()
    transform_filter.SetTransform(transform)
    transform_filter.SetInputData(reader.GetOutput())
    transform_filter.Update()

    locator = vtk.vtkOBBTree()
    locator.SetDataSet(transform_filter.GetOutput())
    locator.BuildLocator()
    return locator, transform_filter.GetOutput().GetNumberOfCells()


def independent_straight_ray_path(locator, x_at_z_minus8: float,
                                  y_at_z_minus8: float,
                                  tx: float, ty: float) -> tuple[float, int]:
    """Sum inside intervals from ordered STL surface intersections."""
    z0, z1 = -8.001, 8.001
    p0 = (x_at_z_minus8 + tx * (z0 + 8.0),
          y_at_z_minus8 + ty * (z0 + 8.0), z0)
    p1 = (x_at_z_minus8 + tx * (z1 + 8.0),
          y_at_z_minus8 + ty * (z1 + 8.0), z1)
    points = vtk.vtkPoints()
    cell_ids = vtk.vtkIdList()
    locator.IntersectWithLine(p0, p1, points, cell_ids)

    raw = np.asarray(
        [points.GetPoint(i) for i in range(points.GetNumberOfPoints())],
        dtype=float,
    ).reshape((-1, 3))
    if len(raw) == 0:
        return 0.0, 0

    # z is monotone along the incoming ray. Merge coincident intersections
    # that may be returned twice when a ray lands on a shared triangle edge.
    raw = raw[np.argsort(raw[:, 2])]
    unique = []
    for point in raw:
        if not unique or np.linalg.norm(point - unique[-1]) > 1.0e-5:
            unique.append(point)

    if len(unique) % 2:
        return float("nan"), len(unique)

    path = 0.0
    for i in range(0, len(unique), 2):
        path += float(np.linalg.norm(unique[i + 1] - unique[i]))
    return path, len(unique)


def evaluate_path_agreement(g4: np.ndarray, ray: np.ndarray,
                            odd_intersection_count: int,
                            inconsistent_path_count: int,
                            max_zero_mismatch_fraction: float,
                            min_overall_correlation: float,
                            min_nonzero_correlation: float,
                            max_absolute_mean_bias_mm: float) -> dict:
    """Evaluate geometry/path agreement without treating curved and straight paths as identical."""
    absolute_difference = np.abs(g4 - ray)
    zero_g4 = g4 <= 1.0e-9
    zero_ray = ray <= 1.0e-9
    zero_mismatch = zero_g4 != zero_ray
    both_material = (~zero_g4) & (~zero_ray)

    corr_all = float(np.corrcoef(g4, ray)[0, 1]) if np.std(g4) and np.std(ray) else None
    corr_material = (
        float(np.corrcoef(g4[both_material], ray[both_material])[0, 1])
        if np.sum(both_material) >= 2 and np.std(g4[both_material]) and np.std(ray[both_material])
        else None
    )
    mean_bias = float(np.mean(g4 - ray))
    mismatch_fraction = float(np.mean(zero_mismatch))
    q95 = float(np.quantile(absolute_difference, 0.95))

    gates = {
        "no_odd_surface_intersection_counts": odd_intersection_count == 0,
        "no_downstream_path_value_inconsistencies": inconsistent_path_count == 0,
        "zero_material_path_mismatch_within_limit": mismatch_fraction <= max_zero_mismatch_fraction,
        "overall_path_correlation_within_limit": corr_all is not None and corr_all >= min_overall_correlation,
        "nonzero_path_correlation_within_limit": corr_material is not None and corr_material >= min_nonzero_correlation,
        "mean_signed_path_bias_within_limit": abs(mean_bias) <= max_absolute_mean_bias_mm,
    }
    return {
        "pearson_correlation_all_tracks": corr_all,
        "pearson_correlation_both_nonzero_paths": corr_material,
        "mean_signed_difference_geant4_minus_ray_mm": mean_bias,
        "mean_absolute_difference_mm": float(np.mean(absolute_difference)),
        "rmse_mm": float(np.sqrt(np.mean((g4 - ray) ** 2))),
        "absolute_difference_q50_mm": float(np.quantile(absolute_difference, 0.50)),
        "absolute_difference_q90_mm": float(np.quantile(absolute_difference, 0.90)),
        "absolute_difference_q95_mm": q95,
        "absolute_difference_q99_mm": float(np.quantile(absolute_difference, 0.99)),
        "absolute_difference_max_mm": float(np.max(absolute_difference)),
        "zero_path_mismatch_fraction": mismatch_fraction,
        "gate_checks": gates,
        "pass": all(gates.values()),
    }


def summarize_case(run: str, geometry: str, csv_path: Path,
                   geometry_dir: Path, max_zero_mismatch_fraction: float,
                   min_overall_correlation: float, min_nonzero_correlation: float,
                   max_absolute_mean_bias_mm: float,
                   eventwise_q95_warning_mm: float) -> dict:
    stl_path = geometry_dir / GEOMETRIES[geometry]
    locator, triangle_count = build_locator(stl_path)
    events = read_events(csv_path)

    g4_paths, ray_paths = [], []
    odd_events, inconsistent_events = [], []
    for event_id, planes in events.items():
        if not all(i in planes for i in (0, 1, 2)):
            continue
        downstream = [planes[i] for i in (3, 4, 5) if i in planes]
        if not downstream:
            continue

        path_values = [row["path"] for row in downstream]
        if max(path_values) - min(path_values) > 1.0e-6:
            inconsistent_events.append(event_id)
        g4_path = path_values[0]
        if not np.isfinite(g4_path) or g4_path < -1.0e-9:
            raise ValueError(f"Invalid Geant4 path in event {event_id}: {g4_path}")
        g4_path = max(0.0, g4_path)

        x = np.array([planes[i]["x"] for i in (0, 1, 2)])
        y = np.array([planes[i]["y"] for i in (0, 1, 2)])
        tx = fit_slope(PLANE_Z_MM[:3], x)
        ty = fit_slope(PLANE_Z_MM[:3], y)
        x_at_target = float(x.mean() - tx * PLANE_Z_MM[:3].mean())
        y_at_target = float(y.mean() - ty * PLANE_Z_MM[:3].mean())

        ray_path, n_intersections = independent_straight_ray_path(
            locator, x_at_target, y_at_target, tx, ty
        )
        if not np.isfinite(ray_path):
            odd_events.append({"event": event_id, "intersections": n_intersections})
            continue

        g4_paths.append(g4_path)
        ray_paths.append(ray_path)

    if not g4_paths:
        raise ValueError(f"No comparable events in {csv_path}")

    g4 = np.asarray(g4_paths, dtype=float)
    ray = np.asarray(ray_paths, dtype=float)
    agreement = evaluate_path_agreement(
        g4, ray, len(odd_events), len(inconsistent_events),
        max_zero_mismatch_fraction, min_overall_correlation,
        min_nonzero_correlation, max_absolute_mean_bias_mm,
    )
    agreement["eventwise_q95_above_warning"] = (
        agreement["absolute_difference_q95_mm"] > eventwise_q95_warning_mm
    )

    return {
        "run": run,
        "geometry": geometry,
        "stl_triangle_count": triangle_count,
        "events_compared": int(len(g4)),
        "geant4_zero_material_path_events": int(np.sum(g4 <= 1.0e-9)),
        "raytrace_zero_material_path_events": int(np.sum(ray <= 1.0e-9)),
        "zero_path_classification_mismatch_events": int(np.sum((g4 <= 1.0e-9) != (ray <= 1.0e-9))),
        "odd_intersection_events": odd_events,
        "path_value_inconsistency_events": inconsistent_events,
        "geant4_mean_path_mm": float(np.mean(g4)),
        "raytrace_mean_path_mm": float(np.mean(ray)),
        "geant4_median_path_mm": float(np.median(g4)),
        "raytrace_median_path_mm": float(np.median(ray)),
        **agreement,
        "interpretation": (
            "The independent calculation uses the straight incoming line fitted from "
            "three upstream measured hits. Geant4 sums the actual primary step length, "
            "including multiple-scattering curvature inside PLA. Therefore eventwise "
            "q95/q99 residuals are reported as tail diagnostics rather than exact-equality "
            "gates. Acceptance instead requires low mean path bias, high overall and "
            "nonzero-path correlation, consistent downstream path records, and agreement "
            "on which tracks have zero material path. This is a geometry/path consistency "
            "check, not a claim that the straight-ray and curved Geant4 paths are identical."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--geometry-dir", type=Path, default=Path("geometry"))
    parser.add_argument("--output", type=Path, default=Path("results/path_crosscheck/path_crosscheck.json"))
    parser.add_argument("--max-zero-path-mismatch-fraction", type=float, default=0.02)
    parser.add_argument("--min-overall-correlation", type=float, default=0.995)
    parser.add_argument("--min-nonzero-correlation", type=float, default=0.99)
    parser.add_argument("--max-absolute-mean-bias-mm", type=float, default=0.05)
    parser.add_argument("--eventwise-q95-warning-mm", type=float, default=0.20)
    args = parser.parse_args()

    results = []
    for run, geometry in RUNS:
        csv_path = args.results_dir / run / geometry / "hits_target.csv"
        if not csv_path.is_file():
            continue
        results.append(summarize_case(
            run, geometry, csv_path, args.geometry_dir,
            args.max_zero_path_mismatch_fraction,
            args.min_overall_correlation,
            args.min_nonzero_correlation,
            args.max_absolute_mean_bias_mm,
            args.eventwise_q95_warning_mm,
        ))

    if not results:
        raise SystemExit("No gyroid target hit CSVs found")

    report = {
        "method": (
            "Independent VTK OBBTree line/triangle intersections through the supplied "
            "binary STL; straight incident line fitted from three upstream tracker hits; "
            "compared event-by-event with Geant4 primary target step length. Zero paths retained."
        ),
        "acceptance_thresholds": {
            "max_zero_path_mismatch_fraction": args.max_zero_path_mismatch_fraction,
            "min_overall_path_correlation": args.min_overall_correlation,
            "min_correlation_conditioned_on_both_nonzero_paths": args.min_nonzero_correlation,
            "max_absolute_mean_signed_path_bias_mm": args.max_absolute_mean_bias_mm,
        },
        "diagnostic_only_thresholds": {
            "eventwise_absolute_difference_q95_warning_mm": args.eventwise_q95_warning_mm,
            "note": "q95/q99 residuals are not pass gates because the independent model uses a straight incoming ray whereas Geant4 integrates a multiply-scattered curved path. They remain reported for review.",
        },
        "all_cases_pass": all(row["pass"] for row in results),
        "results": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_cases_pass"]:
        raise SystemExit("At least one independent ray/path geometry agreement gate failed")


if __name__ == "__main__":
    main()
