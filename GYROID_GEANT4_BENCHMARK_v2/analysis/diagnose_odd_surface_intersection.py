#!/usr/bin/env python3
"""Diagnose one previously observed odd CAD-ray intersection without Geant4 transport."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import vtk

from geometry_material_budget import (
    GEOMETRIES,
    SOURCE_Z_MM,
    TARGET_ENTRY_Z_MM,
    TARGET_EXIT_Z_MM,
    build_locator,
    generate_beam,
)


def collect_intersections(locator: Any, mesh: Any, x_entry: float, y_entry: float,
                          tx: float, ty: float) -> dict:
    z0 = TARGET_ENTRY_Z_MM - 0.001
    z1 = TARGET_EXIT_Z_MM + 0.001
    p0 = (
        x_entry + tx * (z0 - TARGET_ENTRY_Z_MM),
        y_entry + ty * (z0 - TARGET_ENTRY_Z_MM),
        z0,
    )
    p1 = (
        x_entry + tx * (z1 - TARGET_ENTRY_Z_MM),
        y_entry + ty * (z1 - TARGET_ENTRY_Z_MM),
        z1,
    )
    points = vtk.vtkPoints()
    cell_ids = vtk.vtkIdList()
    locator.IntersectWithLine(p0, p1, points, cell_ids)

    raw = []
    for index in range(points.GetNumberOfPoints()):
        point = np.asarray(points.GetPoint(index), dtype=float)
        cell_id = int(cell_ids.GetId(index)) if index < cell_ids.GetNumberOfIds() else None
        raw.append((point, cell_id))
    raw.sort(key=lambda item: item[0][2])

    groups: list[dict] = []
    for point, cell_id in raw:
        if not groups or np.linalg.norm(point - np.asarray(groups[-1]["xyz_mm"])) > 1e-5:
            groups.append({"xyz_mm": point.tolist(), "cell_ids": []})
        if cell_id is not None:
            groups[-1]["cell_ids"].append(cell_id)

    ray_direction = np.asarray([tx, ty, 1.0], dtype=float)
    ray_direction /= np.linalg.norm(ray_direction)
    for group in groups:
        normals = []
        for cell_id in sorted(set(group["cell_ids"])):
            cell = mesh.GetCell(cell_id)
            cell_points = cell.GetPoints()
            if cell_points.GetNumberOfPoints() < 3:
                continue
            a = np.asarray(cell_points.GetPoint(0), dtype=float)
            b = np.asarray(cell_points.GetPoint(1), dtype=float)
            c = np.asarray(cell_points.GetPoint(2), dtype=float)
            normal = np.cross(b - a, c - a)
            norm = float(np.linalg.norm(normal))
            if norm > 0:
                normal /= norm
                normals.append({
                    "cell_id": cell_id,
                    "normal_dot_ray_direction": float(np.dot(normal, ray_direction)),
                })
        group["cell_ids"] = sorted(set(group["cell_ids"]))
        group["face_normal_alignment"] = normals

    return {
        "segment_start_mm": list(map(float, p0)),
        "segment_end_mm": list(map(float, p1)),
        "raw_intersection_count": len(raw),
        "unique_intersection_count_at_1e-5_mm": len(groups),
        "raw_intersections": [
            {"xyz_mm": point.tolist(), "cell_id": cell_id}
            for point, cell_id in raw
        ],
        "unique_intersections": groups,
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
            "Exact-coordinate VTK feature-edge screen only; this is not a proof of "
            "watertightness at all tolerances or a substitute for Geant4 solid checks."
        ),
    }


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
    geometry = "sheet4"
    locator, triangle_count, mesh = build_locator(
        args.geometry_dir / GEOMETRIES[geometry]
    )
    i = args.ray_index
    x = float(beam["x_entry_mm"][i])
    y = float(beam["y_entry_mm"][i])
    tx = float(beam["tx"][i])
    ty = float(beam["ty"][i])

    exact = collect_intersections(locator, mesh, x, y, tx, ty)
    perturbations = []
    for axis in ("x", "y"):
        for delta in (-1e-4, -1e-5, -1e-6, 1e-6, 1e-5, 1e-4):
            dx = delta if axis == "x" else 0.0
            dy = delta if axis == "y" else 0.0
            result = collect_intersections(locator, mesh, x + dx, y + dy, tx, ty)
            perturbations.append({
                "axis": axis,
                "offset_mm": delta,
                "raw_intersection_count": result["raw_intersection_count"],
                "unique_intersection_count": result["unique_intersection_count_at_1e-5_mm"],
            })

    report = {
        "purpose": "diagnostic only; no Geant4 transport and no path values are inferred",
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
        "geometry": geometry,
        "triangle_count": int(triangle_count),
        "exact_ray": exact,
        "parallel_ray_perturbation_scan": perturbations,
        "edge_connectivity_screen": feature_edge_counts(mesh),
        "vtk_version": vtk.vtkVersion.GetVTKVersion(),
        "interpretation_limit": (
            "A single odd-intersection result is not classified as tangency or mesh "
            "failure by this script. Inspect raw cells, normal alignment, perturbation "
            "behavior and edge counts together before changing the path algorithm."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "ray": report["ray"],
        "raw_intersections": exact["raw_intersection_count"],
        "unique_intersections": exact["unique_intersection_count_at_1e-5_mm"],
        "edge_screen": report["edge_connectivity_screen"],
        "perturbations": perturbations,
    }, indent=2))


if __name__ == "__main__":
    main()
