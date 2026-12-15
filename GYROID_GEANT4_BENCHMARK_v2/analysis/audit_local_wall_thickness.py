#!/usr/bin/env python3
"""Sample local surface-normal thickness in closed STL solids using VTK.

For each area-weighted sampled triangle, cast a ray from just inside the
surface along the inward normal and measure the distance to the first exit.
This is a geometric local-thickness proxy for wall/sheet or strut features.
It is not a certified global minimum-feature-size calculation, a process
simulation, or a measurement of an as-built printed coupon.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


GEOMETRIES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}
THRESHOLDS_MM = (0.20, 0.30, 0.40, 0.50, 0.60, 0.80, 1.00)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_oriented_triangles(path: Path):
    try:
        import vtk
    except ImportError as exc:
        raise RuntimeError("VTK is required; install the Geant4/VTK environment") from exc

    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(path))
    reader.Update()
    source = reader.GetOutput()
    if source.GetNumberOfCells() == 0:
        raise ValueError(f"{path}: no STL triangles were read")

    triangle_filter = vtk.vtkTriangleFilter()
    triangle_filter.SetInputData(source)
    triangle_filter.Update()

    normals_filter = vtk.vtkPolyDataNormals()
    normals_filter.SetInputConnection(triangle_filter.GetOutputPort())
    normals_filter.ConsistencyOn()
    normals_filter.AutoOrientNormalsOn()
    normals_filter.SplittingOff()
    normals_filter.ComputeCellNormalsOn()
    normals_filter.ComputePointNormalsOff()
    normals_filter.Update()

    poly = normals_filter.GetOutput()
    normals = poly.GetCellData().GetNormals()
    if normals is None or normals.GetNumberOfTuples() != poly.GetNumberOfCells():
        raise RuntimeError(f"{path}: VTK did not produce one normal per triangle")
    return vtk, poly, normals


def surface_triangle_geometry(poly, normals):
    """Return triangle vertices, outward normals and areas."""
    count = poly.GetNumberOfCells()
    triangle_vertices = np.empty((count, 3, 3), dtype=float)
    unit_normals = np.empty((count, 3), dtype=float)
    areas = np.empty(count, dtype=float)

    for index in range(count):
        cell = poly.GetCell(index)
        points = cell.GetPoints()
        if points.GetNumberOfPoints() != 3:
            raise ValueError(f"cell {index} is not a triangle after vtkTriangleFilter")
        vertices = np.asarray(
            [points.GetPoint(j) for j in range(3)], dtype=float
        )
        cross = np.cross(vertices[1] - vertices[0], vertices[2] - vertices[0])
        area = 0.5 * float(np.linalg.norm(cross))
        normal = np.asarray(normals.GetTuple(index), dtype=float)
        norm = float(np.linalg.norm(normal))
        if area <= 0.0 or norm <= 0.0 or not np.isfinite([area, norm]).all():
            raise ValueError(f"cell {index} has degenerate geometry or normal")
        triangle_vertices[index] = vertices
        unit_normals[index] = normal / norm
        areas[index] = area

    if not np.isfinite(triangle_vertices).all() or not np.isfinite(areas).all():
        raise ValueError("mesh contains non-finite triangle geometry")
    return triangle_vertices, unit_normals, areas


def wilson_interval(successes: int, trials: int, z: float = 1.959963984540054) -> list[float]:
    """Two-sided Wilson score interval for a sampled Bernoulli surface fraction."""
    if trials <= 0 or successes < 0 or successes > trials:
        raise ValueError("Wilson interval requires 0 <= successes <= trials and trials > 0")
    proportion = successes / trials
    z2 = z * z
    denominator = 1.0 + z2 / trials
    centre = (proportion + z2 / (2.0 * trials)) / denominator
    half_width = (
        z
        * np.sqrt(
            proportion * (1.0 - proportion) / trials
            + z2 / (4.0 * trials * trials)
        )
        / denominator
    )
    return [float(max(0.0, centre - half_width)), float(min(1.0, centre + half_width))]


def sample_local_normal_thickness(
    path: str | Path,
    *,
    max_samples: int = 10_000,
    max_ray_depth_mm: float = 16.0,
    inward_offset_mm: float = 1.0e-4,
    random_seed: int = 20261215,
    locator_tolerance_mm: float = 1.0e-9,
) -> dict[str, Any]:
    """Estimate sampled local thickness along inward surface normals."""
    path = Path(path)
    if isinstance(max_samples, bool) or not isinstance(max_samples, int) or max_samples <= 0:
        raise ValueError("max_samples must be a positive integer")
    for value, name in (
        (max_ray_depth_mm, "max_ray_depth_mm"),
        (inward_offset_mm, "inward_offset_mm"),
        (locator_tolerance_mm, "locator_tolerance_mm"),
    ):
        if not np.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")
    if max_ray_depth_mm <= 2.0 * inward_offset_mm:
        raise ValueError("max_ray_depth_mm must exceed twice the inward offset")

    vtk, poly, normals = load_oriented_triangles(path)
    triangle_vertices, unit_normals, areas = surface_triangle_geometry(poly, normals)
    n_cells = len(areas)
    n_samples = min(max_samples, n_cells)

    rng = np.random.default_rng(random_seed)
    probabilities = areas / float(np.sum(areas))
    selected = rng.choice(n_cells, size=n_samples, replace=True, p=probabilities)
    barycentric = rng.random((n_samples, 2))
    reflected = np.sum(barycentric, axis=1) > 1.0
    barycentric[reflected] = 1.0 - barycentric[reflected]
    u = barycentric[:, 0]
    v = barycentric[:, 1]
    sampled_points = (
        triangle_vertices[selected, 0]
        + u[:, None] * (triangle_vertices[selected, 1] - triangle_vertices[selected, 0])
        + v[:, None] * (triangle_vertices[selected, 2] - triangle_vertices[selected, 0])
    )

    locator = vtk.vtkStaticCellLocator()
    locator.SetDataSet(poly)
    locator.BuildLocator()

    thicknesses: list[float] = []
    no_exit_count = 0
    too_short_count = 0
    right_censored_count = 0
    for sample_index, triangle_index in enumerate(selected):
        surface_point = sampled_points[sample_index]
        outward = unit_normals[triangle_index]
        direction = -outward
        start = surface_point - outward * inward_offset_mm
        end = start + direction * max_ray_depth_mm

        points = vtk.vtkPoints()
        cell_ids = vtk.vtkIdList()
        locator.IntersectWithLine(
            start.tolist(),
            end.tolist(),
            float(locator_tolerance_mm),
            points,
            cell_ids,
        )
        if points.GetNumberOfPoints() == 0:
            no_exit_count += 1
            continue

        distances = []
        for point_index in range(points.GetNumberOfPoints()):
            point = np.asarray(points.GetPoint(point_index), dtype=float)
            distance = float(np.dot(point - start, direction))
            if distance > 0.5 * inward_offset_mm and distance <= max_ray_depth_mm:
                distances.append(distance)
        if not distances:
            no_exit_count += 1
            continue

        local_thickness = inward_offset_mm + min(distances)
        if local_thickness <= 2.0 * inward_offset_mm:
            too_short_count += 1
            continue
        # A hit at the ray endpoint may be a specimen end cap rather than the
        # opposite wall of a local sheet/strut. Preserve it as right-censored
        # instead of treating the full target depth as a local wall thickness.
        if local_thickness >= max_ray_depth_mm - max(1.0e-3, 10.0 * locator_tolerance_mm):
            right_censored_count += 1
            continue
        thicknesses.append(float(local_thickness))

    values = np.asarray(thicknesses, dtype=float)
    valid = len(values)
    if valid:
        percentiles = {
            "p01_mm": float(np.quantile(values, 0.01)),
            "p05_mm": float(np.quantile(values, 0.05)),
            "p10_mm": float(np.quantile(values, 0.10)),
            "median_mm": float(np.median(values)),
            "p90_mm": float(np.quantile(values, 0.90)),
            "p95_mm": float(np.quantile(values, 0.95)),
            "p99_mm": float(np.quantile(values, 0.99)),
            "minimum_sampled_mm": float(np.min(values)),
            "maximum_sampled_mm": float(np.max(values)),
        }
        threshold_counts = {
            f"{threshold:.2f}_mm": int(np.count_nonzero(values < threshold))
            for threshold in THRESHOLDS_MM
        }
        fractions_below = {
            key: count / valid for key, count in threshold_counts.items()
        }
        fractions_below_wilson95 = {
            key: wilson_interval(count, valid)
            for key, count in threshold_counts.items()
        }
    else:
        percentiles = None
        fractions_below = None
        fractions_below_wilson95 = None
        threshold_counts = None

    bounds = poly.GetBounds()
    return {
        "schema": "gyroid-local-normal-thickness-audit-1.0",
        "geometry_file": path.name,
        "geometry_sha256": sha256_file(path),
        "triangle_count": int(n_cells),
        "surface_area_mm2": float(np.sum(areas)),
        "bounds_mm": [
            [float(bounds[0]), float(bounds[1])],
            [float(bounds[2]), float(bounds[3])],
            [float(bounds[4]), float(bounds[5])],
        ],
        "sampling": {
            "method": "area-proportional triangle sampling with uniform barycentric points inside each triangle",
            "random_seed": int(random_seed),
            "requested_samples": int(max_samples),
            "sampled_triangles": int(n_samples),
            "valid_thickness_samples": int(valid),
            "no_exit_intersection_samples": int(no_exit_count),
            "near_zero_or_invalid_samples": int(too_short_count),
            "right_censored_samples_at_ray_depth": int(right_censored_count),
            "inward_offset_mm": float(inward_offset_mm),
            "max_ray_depth_mm": float(max_ray_depth_mm),
            "locator_tolerance_mm": float(locator_tolerance_mm),
        },
        "local_normal_thickness_distribution_mm": percentiles,
        "uncensored_valid_fraction_below_threshold": fractions_below,
        "uncensored_valid_fraction_below_threshold_wilson95": fractions_below_wilson95,
        "uncensored_valid_count_below_threshold": threshold_counts,
        "interpretation_limits": [
            "The result is a sampled local surface-normal thickness proxy, not a certified global minimum feature size.",
            "Normal-ray measurements approximate wall thickness for sheet-like regions and strut diameter for tubular regions.",
            "Concave geometry, branching, high curvature, mesh tessellation and normal orientation can affect the sampled values.",
            "The below-threshold fractions and Wilson intervals condition on valid uncensored normal rays; samples with no exit within the maximum search depth are reported separately and excluded.",
            "No manufacturing process, powder size, melt pool, thermal distortion, support removal, shrinkage or post-processing is simulated.",
            "Supplier-specific minimum feature limits and physical coupon metrology remain necessary before manufacturing.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--geometry-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-samples", type=int, default=10_000)
    parser.add_argument("--max-ray-depth-mm", type=float, default=8.0)
    parser.add_argument("--seed", type=int, default=20261215)
    args = parser.parse_args()

    results = {}
    for geometry, filename in GEOMETRIES.items():
        mesh_path = args.geometry_dir / filename
        results[geometry] = sample_local_normal_thickness(
            mesh_path,
            max_samples=args.max_samples,
            max_ray_depth_mm=args.max_ray_depth_mm,
            random_seed=args.seed,
        )

    output = {
        "schema": "gyroid-local-normal-thickness-audit-collection-1.0",
        "purpose": "preliminary geometry-only manufacturing feature-size screen",
        "sampling_configuration": {
            "max_samples_per_geometry": args.max_samples,
            "max_ray_depth_mm": args.max_ray_depth_mm,
            "random_seed": args.seed,
        },
        "results": results,
        "interpretation_limits": [
            "This audit screens the supplied CAD/STL surface; it is not manufacturing qualification.",
            "No universal LPBF minimum wall thickness is assumed. Compare the results with the selected supplier's process-specific design rules.",
            "The actual as-built dimensions and wall thicknesses must be measured on physical coupons after manufacture.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
