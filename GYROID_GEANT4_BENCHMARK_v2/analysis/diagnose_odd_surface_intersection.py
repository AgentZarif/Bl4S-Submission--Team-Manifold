#!/usr/bin/env python3
"""Diagnose and tolerance-scan the previously observed odd CAD-ray intersections."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import vtk

from geometry_material_budget import GEOMETRIES, TARGET_ENTRY_Z_MM, TARGET_EXIT_Z_MM, build_locator, generate_beam

TOLERANCES_MM = (1e-5, 1e-6, 1e-7, 1e-8)


def raw_intersections(locator: Any, x_entry: float, y_entry: float,
                      tx: float, ty: float) -> tuple[list[np.ndarray], list[int]]:
    z0, z1 = TARGET_ENTRY_Z_MM - 0.001, TARGET_EXIT_Z_MM + 0.001
    p0 = (
        x_entry + tx * (z0 - TARGET_ENTRY_Z_MM),
        y_entry + ty * (z0 - TARGET_ENTRY_Z_MM), z0,
    )
    p1 = (
        x_entry + tx * (z1 - TARGET_ENTRY_Z_MM),
        y_entry + ty * (z1 - TARGET_ENTRY_Z_MM), z1,
    )
    points, cell_ids = vtk.vtkPoints(), vtk.vtkIdList()
    locator.IntersectWithLine(p0, p1, points, cell_ids)
    raw = []
    for i in range(points.GetNumberOfPoints()):
        point = np.asarray(points.GetPoint(i), dtype=float)
        cid = int(cell_ids.GetId(i)) if i < cell_ids.GetNumberOfIds() else -1
        raw.append((point, cid))
    raw.sort(key=lambda item: item[0][2])
    return [item[0] for item in raw], [item[1] for item in raw]


def unique_points(raw: list[np.ndarray], tolerance_mm: float) -> list[np.ndarray]:
    unique: list[np.ndarray] = []
    for point in raw:
        if not unique or np.linalg.norm(point - unique[-1]) > tolerance_mm:
            unique.append(point)
    return unique


def detailed_intersections(locator: Any, mesh: Any, x: float, y: float,
                           tx: float, ty: float) -> dict:
    raw, raw_cell_ids = raw_intersections(locator, x, y, tx, ty)
    exact_unique = unique_points(raw, 1e-5)
    ray_direction = np.asarray([tx, ty, 1.0], dtype=float)
    ray_direction /= np.linalg.norm(ray_direction)

    # Group each raw crossing under its 1e-5 mm representative, preserving
    # all original coordinates and triangle IDs so near crossings stay visible.
    groups: list[dict] = []
    for point, cell_id in zip(raw, raw_cell_ids):
        if not groups or np.linalg.norm(point - np.asarray(groups[-1]["representative_xyz_mm"])) > 1e-5:
            groups.append({
                "representative_xyz_mm": point.tolist(),
                "raw_points": [],
                "cell_ids": [],
            })
        groups[-1]["raw_points"].append(point.tolist())
        groups[-1]["cell_ids"].append(cell_id)

    for group in groups:
        normals = []
        for cid in sorted(set(group["cell_ids"])):
            if cid < 0:
                continue
            cell = mesh.GetCell(cid)
            pts = cell.GetPoints()
            if pts.GetNumberOfPoints() < 3:
                continue
            a, b, c = (np.asarray(pts.GetPoint(i), dtype=float) for i in range(3))
            n = np.cross(b - a, c - a)
            n_norm = float(np.linalg.norm(n))
            if n_norm > 0:
                normals.append({
                    "cell_id": cid,
                    "normal_dot_ray_direction": float(np.dot(n / n_norm, ray_direction)),
                })
        group["cell_ids"] = sorted(set(group["cell_ids"]))
        group["face_normal_alignment"] = normals

    return {
        "raw_intersection_count": len(raw),
        "unique_counts_by_tolerance": {
            str(tol): len(unique_points(raw, tol)) for tol in TOLERANCES_MM
        },
        "raw_intersections": [
            {"xyz_mm": p.tolist(), "cell_id": cid}
            for p, cid in zip(raw, raw_cell_ids)
        ],
        "groups_at_original_1e-5_mm_tolerance": groups,
        "minimum_adjacent_raw_point_separation_mm": (
            float(min(np.linalg.norm(raw[i] - raw[i - 1]) for i in range(1, len(raw))))
            if len(raw) > 1 else None
        ),
    }


def feature_edge_counts(polydata: Any) -> dict:
    clean = vtk.vtkCleanPolyData()
    clean.SetInputData(polydata)
    clean.SetTolerance(0.0)
    clean.Update()
    cleaned = clean.GetOutput()

    def count(boundary: bool, non_manifold: bool) -> int:
        edges = vtk.vtkFeatureEdges()
        edges.SetInputData(cleaned)
        edges.BoundaryEdgesOn() if boundary else edges.BoundaryEdgesOff()
        edges.NonManifoldEdgesOn() if non_manifold else edges.NonManifoldEdgesOff()
        edges.FeatureEdgesOff()
        edges.ManifoldEdgesOff()
        edges.Update()
        return int(edges.GetOutput().GetNumberOfCells())

    return {
        "input_points": int(polydata.GetNumberOfPoints()),
        "cleaned_points_exact_merge": int(cleaned.GetNumberOfPoints()),
        "boundary_edge_segments": count(True, False),
        "nonmanifold_edge_segments": count(False, True),
        "interpretation_limit": (
            "Exact-coordinate VTK feature-edge screen only; not proof of watertightness "
            "at all tolerances and not a substitute for Geant4 solid checks."
        ),
    }


def scan_all_geometries(geometry_dir: Path, beam: dict) -> dict:
    results = {}
    n_rays = len(beam["x_entry_mm"])
    for name, filename in GEOMETRIES.items():
        locator, triangle_count, _mesh = build_locator(geometry_dir / filename)
        odd = {str(tol): [] for tol in TOLERANCES_MM}
        collapsed_pairs = {str(tol): 0 for tol in TOLERANCES_MM}
        path_values = {str(tol): [] for tol in TOLERANCES_MM}

        for i in range(n_rays):
            raw, _ = raw_intersections(
                locator,
                float(beam["x_entry_mm"][i]),
                float(beam["y_entry_mm"][i]),
                float(beam["tx"][i]),
                float(beam["ty"][i]),
            )
            for tol in TOLERANCES_MM:
                unique = unique_points(raw, tol)
                key = str(tol)
                collapsed_pairs[key] += len(raw) - len(unique)
                if len(unique) % 2:
                    if len(odd[key]) < 50:
                        odd[key].append(i)
                    continue
                path = sum(
                    float(np.linalg.norm(unique[j + 1] - unique[j]))
                    for j in range(0, len(unique), 2)
                )
                path_values[key].append(path)

        by_tolerance = {}
        for tol in TOLERANCES_MM:
            key = str(tol)
            values = np.asarray(path_values[key], dtype=float)
            by_tolerance[key] = {
                "odd_intersection_count": len(odd[key]) if len(odd[key]) < 50 else "at_least_50",
                "first_odd_ray_indices": odd[key],
                "total_raw_crossings_collapsed_by_tolerance": collapsed_pairs[key],
                "valid_path_count": int(len(values)),
                "mean_path_mm_over_valid_rays": float(np.mean(values)) if len(values) else None,
                "median_path_mm_over_valid_rays": float(np.median(values)) if len(values) else None,
                "q95_path_mm_over_valid_rays": float(np.quantile(values, 0.95)) if len(values) else None,
                "zero_path_fraction_over_valid_rays": float(np.mean(values <= 1e-9)) if len(values) else None,
            }
        results[name] = {
            "triangle_count": int(triangle_count),
            "rays_tested": n_rays,
            "tolerance_results": by_tolerance,
        }
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--geometry-dir", type=Path, default=Path("geometry"))
    parser.add_argument("--output", type=Path, default=Path("results/odd_ray_diagnostic.json"))
    parser.add_argument("--seed", type=int, default=202612850)
    parser.add_argument("--rays", type=int, default=20000)
    parser.add_argument("--ray-index", type=int, default=4798)
    parser.add_argument("--sigma-x-mm", type=float, default=2.5)
    parser.add_argument("--sigma-y-mm", type=float, default=1.5)
    parser.add_argument("--divergence-x-mrad", type=float, default=0.25)
    parser.add_argument("--divergence-y-mrad", type=float, default=0.10)
    args = parser.parse_args()
    if not 0 <= args.ray_index < args.rays:
        raise ValueError("ray-index must lie inside the generated ray sample")

    beam = generate_beam(
        args.rays, args.seed, "elsa_gaussian",
        args.sigma_x_mm, args.sigma_y_mm,
        args.divergence_x_mrad, args.divergence_y_mrad,
    )
    i = args.ray_index
    x, y = float(beam["x_entry_mm"][i]), float(beam["y_entry_mm"][i])
    tx, ty = float(beam["tx"][i]), float(beam["ty"][i])
    geometry = "sheet4"
    locator, triangle_count, mesh = build_locator(args.geometry_dir / GEOMETRIES[geometry])
    exact_ray = detailed_intersections(locator, mesh, x, y, tx, ty)

    edge_screen = feature_edge_counts(mesh)
    full_scan = scan_all_geometries(args.geometry_dir, beam)
    report = {
        "purpose": "diagnostic only; no Geant4 transport and no path values are inferred for the campaign",
        "beam": {
            "profile": "elsa_gaussian",
            "seed": args.seed,
            "rays": args.rays,
            "sigma_x_mm": args.sigma_x_mm,
            "sigma_y_mm": args.sigma_y_mm,
            "divergence_x_mrad": args.divergence_x_mrad,
            "divergence_y_mrad": args.divergence_y_mrad,
        },
        "ray": {
            "index": i,
            "x_entry_mm": x,
            "y_entry_mm": y,
            "tx_mrad": tx * 1000.0,
            "ty_mrad": ty * 1000.0,
        },
        "sheet4_exact_ray": exact_ray,
        "sheet4_edge_connectivity_screen": edge_screen,
        "all_geometry_tolerance_scan": full_scan,
        "deduplication_tolerances_mm": list(TOLERANCES_MM),
        "vtk_version": vtk.vtkVersion.GetVTKVersion(),
        "interpretation_limit": (
            "A smaller tolerance is not accepted merely because it removes odd counts. "
            "Compare all four meshes and path-distribution summaries, and inspect whether "
            "the points being merged are duplicate reports of one crossing or distinct "
            "closely spaced crossings. No production tolerance has been changed."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "ray": report["ray"],
        "sheet4_exact_ray": {
            "raw": exact_ray["raw_intersection_count"],
            "unique_by_tolerance": exact_ray["unique_counts_by_tolerance"],
            "minimum_raw_separation_mm": exact_ray["minimum_adjacent_raw_point_separation_mm"],
        },
        "edge_screen": edge_screen,
        "full_scan": {
            name: {
                tol: values["odd_intersection_count"]
                for tol, values in result["tolerance_results"].items()
            }
            for name, result in full_scan.items()
        },
    }, indent=2))


if __name__ == "__main__":
    main()
