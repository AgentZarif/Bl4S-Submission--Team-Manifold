#!/usr/bin/env python3
"""Build area-averaged CAD projected material-path templates from the STL files.

Each 0.5-mm pixel is sampled with multiple randomized sub-pixel rays. For each
ray, vtkSelectEnclosedPoints classifies points along the z direction. The path
estimate is the fraction of inside samples times the 16-mm z extent.

This avoids the aliasing caused by using only one ray through each pixel centre.
The output is a CAD forward-geometry reference, not a Geant4 transport or
detector-observable result.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import vtk
from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy

GEOMETRIES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}


def load_surface(path: Path):
    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(path))
    reader.Update()
    if reader.GetOutput().GetNumberOfCells() <= 0:
        raise ValueError(f"No STL facets in {path}")

    transform = vtk.vtkTransform()
    transform.Translate(0.0, 0.0, -8.0)
    transform_filter = vtk.vtkTransformPolyDataFilter()
    transform_filter.SetTransform(transform)
    transform_filter.SetInputData(reader.GetOutput())
    transform_filter.Update()
    return transform_filter.GetOutput(), reader.GetOutput().GetNumberOfCells()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def make_ray_points(half_width_mm: float, pixel_mm: float,
                    subrays_per_pixel: int, z_samples: int, seed: int):
    rng = np.random.default_rng(seed)
    n_bins_float = 2.0 * half_width_mm / pixel_mm
    n_bins = int(round(n_bins_float))
    if not np.isclose(n_bins_float, n_bins):
        raise ValueError("pixel size must divide the analysis window exactly")

    edges = np.linspace(-half_width_mm, half_width_mm, n_bins + 1)
    ray_x, ray_y = [], []
    for iy in range(n_bins):
        for ix in range(n_bins):
            for _ in range(subrays_per_pixel):
                ray_x.append(rng.uniform(edges[ix], edges[ix + 1]))
                ray_y.append(rng.uniform(edges[iy], edges[iy + 1]))

    ray_x = np.asarray(ray_x, dtype=float)
    ray_y = np.asarray(ray_y, dtype=float)
    # Randomized stratification along z avoids repeatedly sampling surfaces at
    # the same axial phase, which can alias periodic STL facets.
    z_phase = rng.random(len(ray_x))
    z_fraction = (
        np.arange(z_samples, dtype=float)[None, :] + z_phase[:, None]
    ) / z_samples
    z = -8.0 + 16.0 * z_fraction

    coords = np.empty((len(ray_x), z_samples, 3), dtype=np.float64)
    coords[:, :, 0] = ray_x[:, None]
    coords[:, :, 1] = ray_y[:, None]
    coords[:, :, 2] = z
    coords = coords.reshape((-1, 3))

    points = vtk.vtkPoints()
    points.SetData(numpy_to_vtk(coords, deep=True))
    n_points = len(coords)
    offsets = np.arange(n_points + 1, dtype=np.int64)
    connectivity = np.arange(n_points, dtype=np.int64)
    cells = vtk.vtkCellArray()
    cells.SetData(
        numpy_to_vtkIdTypeArray(offsets, deep=True),
        numpy_to_vtkIdTypeArray(connectivity, deep=True),
    )
    poly = vtk.vtkPolyData()
    poly.SetPoints(points)
    poly.SetVerts(cells)
    return poly, len(ray_x), n_bins


def build_template(path: Path, point_data: vtk.vtkPolyData,
                   n_rays: int, n_bins: int, subrays_per_pixel: int,
                   z_samples: int, z_step_mm: float,
                   half_width_mm: float, pixel_mm: float) -> dict:
    surface, triangle_count = load_surface(path)
    selector = vtk.vtkSelectEnclosedPoints()
    selector.SetInputData(point_data)
    selector.SetSurfaceData(surface)
    selector.SetTolerance(1.0e-6)
    selector.Update()

    selected = selector.GetOutput().GetPointData().GetArray("SelectedPoints")
    inside = vtk_to_numpy(selected).astype(np.uint8, copy=False)
    if inside.size != n_rays * z_samples:
        raise RuntimeError(
            f"Expected {n_rays*z_samples} point classifications, received {inside.size}"
        )

    ray_occupancy = inside.reshape(n_rays, z_samples)
    ray_paths = ray_occupancy.mean(axis=1) * 16.0
    ray_zero = ray_paths == 0.0
    path_map = ray_paths.reshape(n_bins, n_bins, subrays_per_pixel).mean(axis=2)
    zero_map = ray_zero.reshape(n_bins, n_bins, subrays_per_pixel).mean(axis=2)

    coarse_path = {}
    coarse_zero = {}
    for factor in (2, 4, 7):
        n = n_bins // factor
        if n * factor != n_bins:
            continue
        coarse_path[str(pixel_mm * factor)] = (
            path_map.reshape(n, factor, n, factor).mean(axis=(1, 3)).round(4).tolist()
        )
        coarse_zero[str(pixel_mm * factor)] = (
            zero_map.reshape(n, factor, n, factor).mean(axis=(1, 3)).round(4).tolist()
        )

    return {
        "stl_file": path.name,
        "stl_sha256": sha256(path),
        "triangle_count": int(triangle_count),
        "path_map_mm_area_averaged": path_map.round(4).tolist(),
        "zero_path_fraction_map": zero_map.round(4).tolist(),
        "coarse_path_maps_mm": coarse_path,
        "coarse_zero_path_fraction_maps": coarse_zero,
        "summary": {
            "number_of_base_pixels": int(n_bins * n_bins),
            "rays_per_base_pixel": int(subrays_per_pixel),
            "total_rays": int(n_rays),
            "z_samples_per_ray": int(z_samples),
            "mean_path_mm": float(np.mean(ray_paths)),
            "median_path_mm": float(np.median(ray_paths)),
            "std_path_mm": float(np.std(ray_paths)),
            "minimum_path_mm": float(np.min(ray_paths)),
            "maximum_path_mm": float(np.max(ray_paths)),
            "zero_material_path_ray_count": int(np.sum(ray_zero)),
            "zero_material_path_fraction": float(np.mean(ray_zero)),
            "mean_cell_path_mm": float(np.mean(path_map)),
            "mean_scattering_width_proxy_sqrt_path": float(np.mean(np.sqrt(ray_paths))),
            "rms_scattering_width_proxy_sqrt_mean_path": float(np.sqrt(np.mean(ray_paths))),
        },
    }


def pairwise_summary(templates: dict) -> dict:
    output = {}
    for a, b in combinations(GEOMETRIES, 2):
        ma = np.asarray(templates[a]["path_map_mm_area_averaged"], dtype=float)
        mb = np.asarray(templates[b]["path_map_mm_area_averaged"], dtype=float)
        sa, sb = float(np.std(ma)), float(np.std(mb))
        output[f"{a}_vs_{b}"] = {
            "pearson_area_averaged_path_map_correlation": (
                float(np.corrcoef(ma.ravel(), mb.ravel())[0, 1])
                if sa > 0 and sb > 0 else None
            ),
            "mean_path_difference_a_minus_b_mm": float(np.mean(ma - mb)),
            "mean_absolute_path_difference_mm": float(np.mean(np.abs(ma - mb))),
            "path_map_rmse_mm": float(np.sqrt(np.mean((ma - mb) ** 2))),
            "zero_path_fraction_map_difference_mean": float(np.mean(
                np.asarray(templates[a]["zero_path_fraction_map"], dtype=float)
                - np.asarray(templates[b]["zero_path_fraction_map"], dtype=float)
            )),
            "note": "CAD-only area-averaged projection; not a simulated scattering map or detector classifier result.",
        }
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--geometry-dir", type=Path, default=Path("geometry"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--half-width-mm", type=float, default=7.0)
    parser.add_argument("--pixel-mm", type=float, default=0.5)
    parser.add_argument("--subrays-per-pixel", type=int, default=4)
    parser.add_argument("--z-samples", type=int, default=160)
    parser.add_argument("--seed", type=int, default=90210)
    args = parser.parse_args()

    if args.half_width_mm <= 0 or args.pixel_mm <= 0:
        raise ValueError("window and pixel size must be positive")
    if args.subrays_per_pixel < 1 or args.z_samples < 1:
        raise ValueError("subrays-per-pixel and z-samples must be positive")
    poly, n_rays, n_bins = make_ray_points(
        args.half_width_mm, args.pixel_mm, args.subrays_per_pixel,
        args.z_samples, args.seed,
    )
    z_step = 16.0 / args.z_samples

    templates = {}
    for name, filename in GEOMETRIES.items():
        path = args.geometry_dir / filename
        templates[name] = build_template(
            path, poly, n_rays, n_bins, args.subrays_per_pixel,
            args.z_samples, z_step, args.half_width_mm, args.pixel_mm,
        )

    report = {
        "schema_version": "cad-projected-path-2.0",
        "method": (
            "Area-averaged CAD projection: multiple random sub-pixel parallel rays "
            "per base pixel, with randomized stratified z samples classified by "
            "vtkSelectEnclosedPoints. Each ray path is estimated as inside fraction ×16 mm."
        ),
        "analysis_window_mm": [-args.half_width_mm, args.half_width_mm],
        "base_pixel_size_mm": args.pixel_mm,
        "subrays_per_base_pixel": args.subrays_per_pixel,
        "z_samples_per_ray": args.z_samples,
        "z_sample_step_mm": z_step,
        "random_seed": args.seed,
        "total_rays_per_template": n_rays,
        "templates": templates,
        "pairwise_spatial_differences": pairwise_summary(templates),
        "limitations": [
            "CAD-only projected path integral; no beam divergence or finite tracker resolution.",
            "No multiple-scattering trajectory curvature, energy loss, detector response or event-count noise.",
            "Finite sub-ray and z-sample Monte Carlo approximation; increase both to check convergence.",
            "This is a forward-geometry reference, not an observed scattering map or a classification result.",
            "The 14x14 mm central window need not have equal mean material path across globally similar-volume coupons.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "rays_per_template": n_rays,
        "z_samples_per_ray": args.z_samples,
        "classes": {key: value["summary"] for key, value in templates.items()},
        "pairs": report["pairwise_spatial_differences"],
    }, indent=2))


if __name__ == "__main__":
    main()
