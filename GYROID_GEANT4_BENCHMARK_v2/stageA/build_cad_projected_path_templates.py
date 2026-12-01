#!/usr/bin/env python3
"""Build independent CAD-only projected PLA path maps from the supplied STL templates.

The method samples point-in-solid membership on z-directed parallel rays using
vtkSelectEnclosedPoints. Path length is the occupied z-sample count times dz.
This is a CAD projection reference, not a Geant4 transport or detector observation.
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

    # The source meshes have z=[0,16] mm; Geant4 centres the target at z=0.
    transform = vtk.vtkTransform()
    transform.Translate(0.0, 0.0, -8.0)
    transform_filter = vtk.vtkTransformPolyDataFilter()
    transform_filter.SetTransform(transform)
    transform_filter.SetInputData(reader.GetOutput())
    transform_filter.Update()
    return transform_filter.GetOutput(), reader.GetOutput().GetNumberOfCells()


def make_point_polydata(xs: np.ndarray, ys: np.ndarray, zs: np.ndarray):
    # Output order is [iy, ix, iz] after reshaping SelectedPoints below.
    xx, yy, zz = np.meshgrid(xs, ys, zs, indexing="xy")
    coords = np.column_stack((xx.ravel(), yy.ravel(), zz.ravel())).astype(np.float64)

    points = vtk.vtkPoints()
    points.SetData(numpy_to_vtk(coords, deep=True))

    n = len(coords)
    # One VTK vertex cell per sample point. Use vector arrays rather than a
    # Python loop so the point cloud remains cheap for a 28x28x320 grid.
    offsets = np.arange(n + 1, dtype=np.int64)
    connectivity = np.arange(n, dtype=np.int64)
    cells = vtk.vtkCellArray()
    cells.SetData(numpy_to_vtkIdTypeArray(offsets, deep=True),
                  numpy_to_vtkIdTypeArray(connectivity, deep=True))

    poly = vtk.vtkPolyData()
    poly.SetPoints(points)
    poly.SetVerts(cells)
    return poly, coords.shape[0]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def aggregate_map(grid: np.ndarray, factor: int) -> np.ndarray:
    if grid.shape[0] % factor or grid.shape[1] % factor:
        raise ValueError(f"factor {factor} does not divide map shape {grid.shape}")
    n = grid.shape[0] // factor
    return grid.reshape(n, factor, n, factor).mean(axis=(1, 3))


def build_template(path: Path, point_data: vtk.vtkPolyData,
                   n_rays: int, nx: int, ny: int, nz: int,
                   dz_mm: float) -> dict:
    surface, triangle_count = load_surface(path)
    selector = vtk.vtkSelectEnclosedPoints()
    selector.SetInputData(point_data)
    selector.SetSurfaceData(surface)
    selector.SetTolerance(1.0e-6)
    selector.Update()

    selected = selector.GetOutput().GetPointData().GetArray("SelectedPoints")
    inside = vtk_to_numpy(selected).astype(np.uint8, copy=False)
    if inside.size != n_rays * nz:
        raise RuntimeError(
            f"Expected {n_rays*nz} point classifications, received {inside.size}"
        )

    # meshgrid(indexing='xy') has x fastest, then y, then z; ravel therefore
    # yields x,y,z interleaving. Reshape back to the grid and sum over z.
    # Reshape to (ny,nx,nz) because z was the fastest varying input axis only
    # after an explicit transpose below.
    xx, yy, zz = np.meshgrid(
        np.arange(nx, dtype=float), np.arange(ny, dtype=float),
        np.arange(nz, dtype=float), indexing="ij"
    )
    # build_point_polydata uses indexing='xy' for 2D x/y and 1D z:
    # its flattened order is (y,x,z), so the array shape is (ny,nx,nz).
    occupancy = inside.reshape(ny, nx, nz)
    path_map = occupancy.sum(axis=2).astype(float) * dz_mm
    path_map = np.round(path_map, 4)

    return {
        "stl_file": path.name,
        "stl_sha256": sha256(path),
        "triangle_count": int(triangle_count),
        "path_map_mm": path_map.tolist(),
        "summary": {
            "number_of_rays": int(path_map.size),
            "mean_path_mm": float(np.mean(path_map)),
            "median_path_mm": float(np.median(path_map)),
            "std_path_mm": float(np.std(path_map)),
            "minimum_path_mm": float(np.min(path_map)),
            "maximum_path_mm": float(np.max(path_map)),
            "zero_material_path_count": int(np.sum(path_map == 0.0)),
            "zero_material_path_fraction": float(np.mean(path_map == 0.0)),
            "mean_scattering_width_proxy_sqrt_path": float(np.mean(np.sqrt(path_map))),
            "rms_scattering_width_proxy_sqrt_mean_path": float(np.sqrt(np.mean(path_map))),
        },
        "coarse_maps_mm": {
            str(factor * 0.5): aggregate_map(path_map, factor).round(4).tolist()
            for factor in (2, 4, 7)
        },
    }


def pairwise_summary(templates: dict) -> dict:
    output = {}
    for a, b in combinations(GEOMETRIES, 2):
        ma = np.asarray(templates[a]["path_map_mm"], dtype=float)
        mb = np.asarray(templates[b]["path_map_mm"], dtype=float)
        sa, sb = float(np.std(ma)), float(np.std(mb))
        output[f"{a}_vs_{b}"] = {
            "pearson_path_map_correlation": (
                float(np.corrcoef(ma.ravel(), mb.ravel())[0, 1])
                if sa > 0 and sb > 0 else None
            ),
            "mean_path_difference_a_minus_b_mm": float(np.mean(ma - mb)),
            "mean_absolute_path_difference_mm": float(np.mean(np.abs(ma - mb))),
            "path_map_rmse_mm": float(np.sqrt(np.mean((ma - mb) ** 2))),
            "zero_path_pattern_mismatch_fraction": float(
                np.mean((ma == 0.0) != (mb == 0.0))
            ),
            "note": "CAD-only projection comparison. Not a simulated scattering map or detector classifier result.",
        }
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--geometry-dir", type=Path, default=Path("geometry"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--half-width-mm", type=float, default=7.0)
    parser.add_argument("--pixel-mm", type=float, default=0.5)
    parser.add_argument("--z-step-mm", type=float, default=0.05)
    args = parser.parse_args()

    if args.half_width_mm <= 0 or args.pixel_mm <= 0 or args.z_step_mm <= 0:
        raise ValueError("window, pixel and z step must be positive")
    n_float = 2.0 * args.half_width_mm / args.pixel_mm
    n_xy = int(round(n_float))
    if not np.isclose(n_float, n_xy):
        raise ValueError("pixel size must divide the full analysis window exactly")
    nz_float = 16.0 / args.z_step_mm
    nz = int(round(nz_float))
    if not np.isclose(nz_float, nz):
        raise ValueError("z step must divide 16 mm exactly")

    coords = -args.half_width_mm + args.pixel_mm * (np.arange(n_xy) + 0.5)
    z_coords = -8.0 + args.z_step_mm * (np.arange(nz) + 0.5)
    point_data, point_count = make_point_polydata(coords, coords, z_coords)
    n_rays = n_xy * n_xy

    templates = {}
    for name, filename in GEOMETRIES.items():
        path = args.geometry_dir / filename
        templates[name] = build_template(
            path, point_data, n_rays, n_xy, n_xy, nz, args.z_step_mm
        )

    report = {
        "schema_version": "cad-projected-path-1.0",
        "method": (
            "vtkSelectEnclosedPoints point-in-solid sampling on z-directed rays through "
            "the binary STL after a -8 mm z shift. Path length is inside-sample count "
            "times z step. This is an approximate CAD path-integral reference only."
        ),
        "analysis_window_mm": [-args.half_width_mm, args.half_width_mm],
        "pixel_size_mm": args.pixel_mm,
        "z_step_mm": args.z_step_mm,
        "samples_per_ray": nz,
        "total_3d_sample_points_per_geometry": point_count,
        "templates": templates,
        "pairwise_spatial_differences": pairwise_summary(templates),
        "limitations": [
            "Vertical parallel-ray CAD projection; no beam divergence or finite tracker resolution.",
            "No multiple-scattering trajectory curvature, energy loss, detector resolution or event-count noise.",
            "The output is a forward-geometry reference, not a classifier result.",
            "A 14x14 mm central window is not guaranteed to have identical mean material path for all globally similar-volume CAD samples.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "rays_per_template": n_rays,
        "z_samples_per_ray": nz,
        "classes": {
            key: value["summary"] for key, value in templates.items()
        },
    }, indent=2))


if __name__ == "__main__":
    main()
