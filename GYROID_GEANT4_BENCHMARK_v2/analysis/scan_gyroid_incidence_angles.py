#!/usr/bin/env python3
"""CAD-only incidence-angle design scan for finite gyroid discrimination.

For each chosen rigid sample tilt, identical incident ELSA-like ray ensembles
are traced through all four real STL meshes. A CAD-only pair-separation score
combines empirical Wasserstein distances in total material chord length and
disconnected solid-chord count. One seed selects the tilt; an independent seed
evaluates the frozen choice. This is experimental-design evidence only, not
Geant4 transport, detector performance, or a claim of tomography novelty.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import vtk

from geometry_material_budget import GEOMETRIES, generate_beam, sha256_file

DEDUP_TOL_MM = 1.0e-6


def rotation_matrix(tilt_x_deg: float, tilt_y_deg: float) -> np.ndarray:
    """Sample-to-lab rotation R = Ry(tilt_y) @ Rx(tilt_x)."""
    ax, ay = np.deg2rad([tilt_x_deg, tilt_y_deg])
    cx, sx = np.cos(ax), np.sin(ax)
    cy, sy = np.cos(ay), np.sin(ay)
    rx = np.array([[1.0, 0.0, 0.0],
                   [0.0, cx, -sx],
                   [0.0, sx, cx]])
    ry = np.array([[cy, 0.0, sy],
                   [0.0, 1.0, 0.0],
                   [-sy, 0.0, cy]])
    return ry @ rx


def build_rotated_locator(stl_path: Path, rotation: np.ndarray):
    """Rotate the centred sample about its geometric centre and build a locator."""
    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(stl_path))
    reader.Update()
    source = reader.GetOutput()
    if source.GetNumberOfCells() <= 0:
        raise ValueError(f"No STL cells read from {stl_path}")

    # Input STL z runs from 0 to 16 mm. Apply q = R @ (p - [0,0,8]).
    matrix = vtk.vtkMatrix4x4()
    matrix.Identity()
    for i in range(3):
        for j in range(3):
            matrix.SetElement(i, j, float(rotation[i, j]))
        matrix.SetElement(i, 3, float(-8.0 * rotation[i, 2]))
    transform = vtk.vtkTransform()
    transform.SetMatrix(matrix)
    transform_filter = vtk.vtkTransformFilter()
    transform_filter.SetTransform(transform)
    transform_filter.SetInputData(source)
    transform_filter.Update()
    rotated = transform_filter.GetOutput()

    locator = vtk.vtkOBBTree()
    locator.SetDataSet(rotated)
    locator.BuildLocator()
    return locator, rotated


def trace_ray(locator, x0: float, y0: float, tx: float, ty: float) -> tuple[float, int]:
    """Trace one straight ray through a tilted sample; return path and chord count."""
    direction = np.asarray([tx, ty, 1.0], dtype=float)
    direction /= np.linalg.norm(direction)
    z_start, z_stop = -30.0, 30.0
    p0 = np.asarray([x0 + tx * z_start, y0 + ty * z_start, z_start])
    p1 = np.asarray([x0 + tx * z_stop, y0 + ty * z_stop, z_stop])

    points = vtk.vtkPoints()
    cell_ids = vtk.vtkIdList()
    locator.IntersectWithLine(p0.tolist(), p1.tolist(), points, cell_ids)
    raw = np.asarray(
        [points.GetPoint(i) for i in range(points.GetNumberOfPoints())],
        dtype=float,
    ).reshape((-1, 3))
    if not len(raw):
        return 0.0, 0

    parameter = (raw - p0[None, :]) @ direction
    raw = raw[np.argsort(parameter, kind="mergesort")]
    unique = [raw[0]]
    for point in raw[1:]:
        if np.linalg.norm(point - unique[-1]) > DEDUP_TOL_MM:
            unique.append(point)
    if len(unique) % 2:
        raise RuntimeError(f"Odd surface intersections: {len(unique)}")
    intervals = np.asarray(unique, dtype=float).reshape((-1, 2, 3))
    lengths = np.linalg.norm(intervals[:, 1, :] - intervals[:, 0, :], axis=1)
    return float(np.sum(lengths)), int(len(lengths))


def empirical_wasserstein_1d(a: np.ndarray, b: np.ndarray) -> float:
    """Exact equal-sample empirical 1-Wasserstein distance in one dimension."""
    aa = np.sort(np.asarray(a, dtype=float))
    bb = np.sort(np.asarray(b, dtype=float))
    if aa.shape != bb.shape or aa.ndim != 1 or len(aa) == 0:
        raise ValueError("Wasserstein inputs must be non-empty vectors of equal length")
    return float(np.mean(np.abs(aa - bb)))


def pair_separation(a: dict, b: dict) -> dict:
    """Pooled-SD-normalized W1 separation in path and chord-count distributions."""
    path_w1 = empirical_wasserstein_1d(a["path_mm"], b["path_mm"])
    chord_w1 = empirical_wasserstein_1d(a["chord_count"], b["chord_count"])
    path_scale = float(np.std(np.concatenate([a["path_mm"], b["path_mm"]]), ddof=1))
    chord_scale = float(np.std(np.concatenate([a["chord_count"], b["chord_count"]]), ddof=1))
    d_path = path_w1 / path_scale if path_scale > 1e-12 else 0.0
    d_chord = chord_w1 / chord_scale if chord_scale > 1e-12 else 0.0
    return {
        "path_wasserstein1_mm": path_w1,
        "chord_count_wasserstein1": chord_w1,
        "path_pooled_sd_mm": path_scale,
        "chord_pooled_sd": chord_scale,
        "normalized_path_distance": d_path,
        "normalized_chord_distance": d_chord,
        "combined_distance": float(np.hypot(d_path, d_chord)),
    }


def analyse_orientation(
    geometry_dir: Path,
    tilt_x_deg: float,
    tilt_y_deg: float,
    n_rays: int,
    seed: int,
    sigma_x_mm: float,
    sigma_y_mm: float,
    divergence_x_mrad: float,
    divergence_y_mrad: float,
) -> dict:
    beam = generate_beam(
        n_rays=n_rays,
        seed=seed,
        profile="elsa_gaussian",
        sigma_x_mm=sigma_x_mm,
        sigma_y_mm=sigma_y_mm,
        divergence_x_mrad=divergence_x_mrad,
        divergence_y_mrad=divergence_y_mrad,
    )
    accepted = np.asarray(beam["nominal_tracker_acceptance"], dtype=bool)
    x0_all = np.asarray(beam["x_entry_mm"], dtype=float) + 8.0 * np.asarray(beam["tx"], dtype=float)
    y0_all = np.asarray(beam["y_entry_mm"], dtype=float) + 8.0 * np.asarray(beam["ty"], dtype=float)
    tx_all = np.asarray(beam["tx"], dtype=float)
    ty_all = np.asarray(beam["ty"], dtype=float)
    selected = accepted
    x0, y0 = x0_all[selected], y0_all[selected]
    tx, ty = tx_all[selected], ty_all[selected]
    if len(x0) < 100:
        raise ValueError("Too few tracker-accepted common rays")

    rotation = rotation_matrix(tilt_x_deg, tilt_y_deg)
    geometries = {}
    input_hashes = {}
    for geometry, filename in GEOMETRIES.items():
        stl_path = geometry_dir / filename
        if not stl_path.is_file():
            raise FileNotFoundError(stl_path)
        locator, keepalive = build_rotated_locator(stl_path, rotation)
        path = np.empty(len(x0), dtype=float)
        chords = np.empty(len(x0), dtype=np.int16)
        for index, (xx, yy, sx, sy) in enumerate(zip(x0, y0, tx, ty)):
            path[index], chords[index] = trace_ray(
                locator, float(xx), float(yy), float(sx), float(sy)
            )
        if not np.isfinite(path).all() or np.any(path < 0):
            raise RuntimeError(f"{geometry}: invalid path lengths")
        geometries[geometry] = {
            "path_mm": path,
            "chord_count": chords,
        }
        input_hashes[geometry] = {
            "file": filename,
            "sha256": sha256_file(stl_path),
            "triangles": int(keepalive.GetNumberOfCells()),
        }
        _ = keepalive

    pairwise = {}
    names = list(GEOMETRIES)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            pairwise[f"{left}_vs_{right}"] = pair_separation(
                geometries[left], geometries[right]
            )
    values = [row["combined_distance"] for row in pairwise.values()]
    return {
        "tilt_x_deg": float(tilt_x_deg),
        "tilt_y_deg": float(tilt_y_deg),
        "seed": int(seed),
        "generated_rays": int(n_rays),
        "tracker_accepted_common_rays": int(len(x0)),
        "tracker_acceptance_fraction": float(np.mean(accepted)),
        "stl_inputs": input_hashes,
        "geometry_summaries": {
            name: {
                "mean_path_mm": float(np.mean(data["path_mm"])),
                "sd_path_mm": float(np.std(data["path_mm"], ddof=1)),
                "q05_path_mm": float(np.quantile(data["path_mm"], 0.05)),
                "q95_path_mm": float(np.quantile(data["path_mm"], 0.95)),
                "zero_chord_fraction": float(np.mean(data["chord_count"] == 0)),
                "mean_chord_count": float(np.mean(data["chord_count"])),
                "sd_chord_count": float(np.std(data["chord_count"], ddof=1)),
                "chord_count_histogram": {
                    str(int(k)): int(np.count_nonzero(data["chord_count"] == k))
                    for k in np.unique(data["chord_count"])
                },
            }
            for name, data in geometries.items()
        },
        "pairwise_separation": pairwise,
        "minimum_pairwise_combined_distance": float(min(values)),
        "mean_pairwise_combined_distance": float(np.mean(values)),
        "minimum_pairwise_chord_distance": float(min(
            row["normalized_chord_distance"] for row in pairwise.values()
        )),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--geometry-dir", type=Path, default=Path("geometry"))
    parser.add_argument("--output", type=Path, default=Path("results/orientation/angle_scan.json"))
    parser.add_argument("--rays", type=int, default=5000)
    parser.add_argument("--train-seed", type=int, default=202612801)
    parser.add_argument("--test-seed", type=int, default=202612802)
    parser.add_argument("--tilts", type=float, nargs="*", default=[
        0.0, 25.0, 0.0, 0.0, 0.0, 25.0, -25.0,
    ])
    parser.add_argument("--tilt-pairs", type=float, nargs="*", default=[
        0.0, 0.0, 25.0, 0.0, -25.0, 0.0, 25.0, 25.0, 0.0, -25.0, 25.0, 25.0, -25.0, -25.0,
    ])
    args = parser.parse_args()
    if len(args.tilts) * 2 != len(args.tilt_pairs):
        raise ValueError("--tilts must supply one x tilt for every pair")
    orientations = []
    for idx, (tx, ty) in enumerate(zip(args.tilts, args.tilt_pairs[::2])):
        orientations.append((float(tx), float(ty)))

    # De-duplicate exact orientation pairs while preserving input order.
    orientations = list(dict.fromkeys(orientations))
    seeds = (int(args.train_seed), int(args.test_seed))
    results = {"train": [], "held_out": []}
    for tilt_x, tilt_y in orientations:
        results["train"].append(analyse_orientation(
            args.geometry_dir, tilt_x, tilt_y, args.rays, seeds[0],
            4.0, 2.0, 0.5, 0.2,
        ))
        results["held_out"].append(analyse_orientation(
            args.geometry_dir, tilt_x, tilt_y, args.rays, seeds[1],
            4.0, 2.0, 0.5, 0.2,
        ))

    best = max(
        results["train"],
        key=lambda row: row["minimum_pairwise_combined_distance"],
    )
    selected_key = (best["tilt_x_deg"], best["tilt_y_deg"])
    heldout_selected = next(
        row for row in results["held_out"]
        if (row["tilt_x_deg"], row["tilt_y_deg"]) == selected_key
    )
    heldout_normal = next(
        row for row in results["held_out"]
        if (row["tilt_x_deg"], row["tilt_y_deg"]) == (0.0, 0.0)
    )
    output = {
        "schema_version": 1,
        "analysis": "CAD-only robust incidence-angle screening using common rays and empirical W1 distances",
        "beam": {
            "profile": "provisional ELSA-like Gaussian",
            "sigma_x_mm": 4.0, "sigma_y_mm": 2.0,
            "divergence_x_mrad_rms": 0.5, "divergence_y_mrad_rms": 0.2,
        },
        "angle_selection": {
            "selection_seed": seeds[0],
            "held_out_seed": seeds[1],
            "objective": (
                "maximize the minimum of six pairwise combined distances, where "
                "each geometry pair is compared by pooled-SD-normalized empirical "
                "W1 distance for total material path and number of solid chords"
            ),
            "selected_tilt_x_deg": selected_key[0],
            "selected_tilt_y_deg": selected_key[1],
            "selection_seed_minimum_pairwise_distance":
                best["minimum_pairwise_combined_distance"],
            "held_out_selected_minimum_pairwise_distance":
                heldout_selected["minimum_pairwise_combined_distance"],
            "held_out_normal_incidence_minimum_pairwise_distance":
                heldout_normal["minimum_pairwise_combined_distance"],
            "held_out_selected_vs_normal_ratio": (
                heldout_selected["minimum_pairwise_combined_distance"]
                / heldout_normal["minimum_pairwise_combined_distance"]
                if heldout_normal["minimum_pairwise_combined_distance"] > 0 else None
            ),
            "held_out_selected_chord_minimum_distance":
                heldout_selected["minimum_pairwise_chord_distance"],
            "held_out_normal_chord_minimum_distance":
                heldout_normal["minimum_pairwise_chord_distance"],
        },
        "orientations": results,
        "interpretation_limits": [
            "This is CAD ray-tracing only: no multiple scattering, energy loss, detector response, or beamline measurement is modeled.",
            "The pairwise W1 objective is an experimental-design screening score, not an accuracy or AUC estimate.",
            "An optimum selected on one CAD ray seed is evaluated once on a separate seed; larger independent ensembles and nuisance scans are needed before freezing an experimental angle.",
            "Only a small predefined tilt grid is evaluated; the selected angle is optimal only within this grid.",
            "The beam and tracker scenario is provisional and does not establish ELSA approval or physical coupon acceptance.",
            "No classifier training, Stage-C validation, sealed final-test data, or new Geant4 transport is used.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output["angle_selection"], indent=2))


if __name__ == "__main__":
    main()
