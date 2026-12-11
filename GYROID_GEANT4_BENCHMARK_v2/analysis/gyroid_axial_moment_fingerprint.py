#!/usr/bin/env python3
"""CAD-only axial scattering-moment and chord-multiplicity fingerprints.

For each incident ray, trace its material intervals through each supplied STL.
Compute the path integral A0 and the first two Fermi-Eyges lever-arm moments A1
and A2 at the target exit plane, plus the number of disconnected material
chords and the material-depth centroid/spread. This is a geometry predictor
only: it does not simulate scattering or inspect detector truth.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import vtk

GEOMETRIES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}
TARGET_ENTRY_Z_MM = -8.0
TARGET_EXIT_Z_MM = 8.0


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def generate_beam(
    n_rays: int,
    seed: int,
    profile: str = "elsa_gaussian",
    sigma_x_mm: float = 4.0,
    sigma_y_mm: float = 2.0,
    divergence_x_mrad: float = 0.5,
    divergence_y_mrad: float = 0.2,
) -> dict:
    """Reproduce the matching ELSA-like Gaussian ray generator."""
    if n_rays <= 0 or sigma_x_mm <= 0 or sigma_y_mm <= 0:
        raise ValueError("Ray count and Gaussian beam widths must be positive")
    rng = np.random.default_rng(seed)
    x_source = rng.normal(0.0, sigma_x_mm, n_rays)
    y_source = rng.normal(0.0, sigma_y_mm, n_rays)
    tx = rng.normal(0.0, divergence_x_mrad * 1.0e-3, n_rays)
    ty = rng.normal(0.0, divergence_y_mrad * 1.0e-3, n_rays)
    dz_entry = TARGET_ENTRY_Z_MM - (-100.0)
    return {
        "x_entry_mm": x_source + tx * dz_entry,
        "y_entry_mm": y_source + ty * dz_entry,
        "tx": tx,
        "ty": ty,
    }


def build_locator(stl_path: Path):
    """Load the supplied [0,16] mm STL and centre it at z in [-8,8] mm."""
    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(stl_path))
    reader.Update()
    source = reader.GetOutput()
    if source.GetNumberOfCells() <= 0:
        raise ValueError(f"No STL facets read from {stl_path}")
    transform = vtk.vtkTransform()
    transform.Translate(0.0, 0.0, -8.0)
    transform_filter = vtk.vtkTransformFilter()
    transform_filter.SetTransform(transform)
    transform_filter.SetInputData(source)
    transform_filter.Update()
    shifted = transform_filter.GetOutput()
    locator = vtk.vtkOBBTree()
    locator.SetDataSet(shifted)
    locator.BuildLocator()
    return locator, shifted

DEDUP_TOL_MM = 1.0e-6
COMPARISON_X = (-8.0, 8.0)
COMPARISON_Y = (-4.0, 4.0)
NX, NY = 16, 8
DETECTOR_REFERENCE_Z_MM = TARGET_EXIT_Z_MM


def interval_moments(
    intervals_z_mm: np.ndarray,
    tx: float,
    ty: float,
    z_reference_mm: float = DETECTOR_REFERENCE_Z_MM,
) -> dict:
    """Integrate ds, (z_ref-z)ds and (z_ref-z)^2 ds over material intervals."""
    intervals = np.asarray(intervals_z_mm, dtype=float).reshape((-1, 2))
    if not np.isfinite(intervals).all() or not np.isfinite([tx, ty, z_reference_mm]).all():
        raise ValueError("Intervals, slopes and reference plane must be finite")
    if len(intervals) and np.any(intervals[:, 1] <= intervals[:, 0]):
        raise ValueError("Every material interval must have positive length")
    if len(intervals) > 1 and np.any(intervals[1:, 0] < intervals[:-1, 1] - 1e-10):
        raise ValueError("Material intervals must be sorted and non-overlapping")

    sec = float(np.sqrt(1.0 + tx * tx + ty * ty))
    dz = intervals[:, 1] - intervals[:, 0] if len(intervals) else np.array([], dtype=float)
    z1_integral = sec * float(np.sum(0.5 * (intervals[:, 1]**2 - intervals[:, 0]**2)))
    z2_integral = sec * float(np.sum((intervals[:, 1]**3 - intervals[:, 0]**3) / 3.0))
    a0 = sec * float(np.sum(dz))
    a1 = z_reference_mm * a0 - z1_integral
    a2 = z_reference_mm**2 * a0 - 2.0 * z_reference_mm * z1_integral + z2_integral

    if a0 > 0:
        centroid = z1_integral / a0
        variance = max(0.0, z2_integral / a0 - centroid**2)
    else:
        centroid = None
        variance = None
    determinant = max(0.0, a0 * a2 - a1 * a1)
    return {
        "a0_path_mm": a0,
        "a1_lever_mm2": a1,
        "a2_lever_mm3": a2,
        "chord_count": int(len(intervals)),
        "material_z_centroid_mm": centroid,
        "material_z_variance_mm2": variance,
        "moment_determinant_mm4": determinant,
        "normalized_moment_determinant_mm2": (
            determinant / (a0 * a0) if a0 > 0 else None
        ),
    }


def trace_intervals(
    locator,
    x_entry_mm: float,
    y_entry_mm: float,
    tx: float,
    ty: float,
    dedup_tolerance_mm: float = DEDUP_TOL_MM,
) -> np.ndarray:
    """Return sorted disjoint material intervals [z_in,z_out] for one ray."""
    points = vtk.vtkPoints()
    cell_ids = vtk.vtkIdList()
    z0 = TARGET_ENTRY_Z_MM - 0.001
    z1 = TARGET_EXIT_Z_MM + 0.001
    p0 = (
        x_entry_mm + tx * (z0 - TARGET_ENTRY_Z_MM),
        y_entry_mm + ty * (z0 - TARGET_ENTRY_Z_MM),
        z0,
    )
    p1 = (
        x_entry_mm + tx * (z1 - TARGET_ENTRY_Z_MM),
        y_entry_mm + ty * (z1 - TARGET_ENTRY_Z_MM),
        z1,
    )
    locator.IntersectWithLine(p0, p1, points, cell_ids)
    raw = np.asarray(
        [points.GetPoint(i) for i in range(points.GetNumberOfPoints())],
        dtype=float,
    ).reshape((-1, 3))
    if not len(raw):
        return np.empty((0, 2), dtype=float)
    raw = raw[np.argsort(raw[:, 2], kind="mergesort")]
    unique = [raw[0]]
    for point in raw[1:]:
        if np.linalg.norm(point - unique[-1]) > dedup_tolerance_mm:
            unique.append(point)
    if len(unique) % 2:
        raise RuntimeError(
            f"Odd number of unique surface intersections ({len(unique)}) "
            "at tolerance " + str(dedup_tolerance_mm)
        )
    points_z = np.asarray(unique, dtype=float)[:, 2]
    intervals = points_z.reshape((-1, 2))
    # VTK may return coincident triangle-edge hits; the 1 nm tolerance above
    # collapses only near-identical coordinates, not finite material chords.
    return intervals


def _map(values: np.ndarray, x: np.ndarray, y: np.ndarray, min_rays: int = 15) -> dict:
    ix = np.floor((x - COMPARISON_X[0]) * NX / (COMPARISON_X[1] - COMPARISON_X[0])).astype(int)
    iy = np.floor((y - COMPARISON_Y[0]) * NY / (COMPARISON_Y[1] - COMPARISON_Y[0])).astype(int)
    inside = (
        (x >= COMPARISON_X[0]) & (x < COMPARISON_X[1])
        & (y >= COMPARISON_Y[0]) & (y < COMPARISON_Y[1])
    )
    counts = np.zeros((NX, NY), dtype=int)
    mean = np.full((NX, NY), np.nan)
    median = np.full((NX, NY), np.nan)
    for i in range(NX):
        for j in range(NY):
            sample = values[inside & (ix == i) & (iy == j)]
            counts[i, j] = len(sample)
            sample = sample[np.isfinite(sample)]
            if len(sample) >= min_rays:
                mean[i, j] = float(np.mean(sample))
                median[i, j] = float(np.median(sample))
    return {
        "mean": [[None if not np.isfinite(v) else float(v) for v in row] for row in mean],
        "median": [[None if not np.isfinite(v) else float(v) for v in row] for row in median],
        "ray_counts": counts.tolist(),
        "minimum_rays_per_cell": min_rays,
        "shape": [NX, NY],
        "x_bounds_mm": list(COMPARISON_X),
        "y_bounds_mm": list(COMPARISON_Y),
        "cell_width_mm": [1.0, 1.0],
    }


def summarize(values: dict[str, np.ndarray]) -> dict:
    output = {}
    for geometry, data in values.items():
        item = {}
        for key, array in data.items():
            a = np.asarray(array, dtype=float)
            finite = a[np.isfinite(a)]
            item[key] = {
                "mean": float(np.mean(finite)) if len(finite) else None,
                "median": float(np.median(finite)) if len(finite) else None,
                "std": float(np.std(finite, ddof=1)) if len(finite) > 1 else 0.0,
                "q05": float(np.quantile(finite, 0.05)) if len(finite) else None,
                "q95": float(np.quantile(finite, 0.95)) if len(finite) else None,
                "n": int(len(finite)),
            }
        output[geometry] = item
    return output


def analyze(
    geometry_dir: Path,
    n_rays: int,
    seeds: list[int],
    sigma_x_mm: float = 4.0,
    sigma_y_mm: float = 2.0,
    divergence_x_mrad: float = 0.5,
    divergence_y_mrad: float = 0.2,
) -> dict:
    arrays: dict[str, dict[str, list[np.ndarray]]] = {
        geometry: {
            "a0_path_mm": [], "a1_lever_mm2": [], "a2_lever_mm3": [],
            "chord_count": [], "material_z_centroid_mm": [],
            "material_z_variance_mm2": [], "moment_determinant_mm4": [],
            "normalized_moment_determinant_mm2": [],
        } for geometry in GEOMETRIES
    }
    all_x, all_y, all_tx, all_ty = [], [], [], []
    input_audit = {}
    seed_summaries = {}

    for seed in seeds:
        beam = generate_beam(
            n_rays=n_rays, seed=seed, profile="elsa_gaussian",
            sigma_x_mm=sigma_x_mm, sigma_y_mm=sigma_y_mm,
            divergence_x_mrad=divergence_x_mrad,
            divergence_y_mrad=divergence_y_mrad,
        )
        x = np.asarray(beam["x_entry_mm"], dtype=float)
        y = np.asarray(beam["y_entry_mm"], dtype=float)
        tx = np.asarray(beam["tx"], dtype=float)
        ty = np.asarray(beam["ty"], dtype=float)
        all_x.append(x)
        all_y.append(y)
        all_tx.append(tx)
        all_ty.append(ty)
        for geometry, filename in GEOMETRIES.items():
            stl = geometry_dir / filename
            locator, keepalive = build_locator(stl)
            local = {key: np.full(n_rays, np.nan, dtype=float) for key in arrays[geometry]}
            odd = []
            for index in range(n_rays):
                try:
                    intervals = trace_intervals(
                        locator, float(x[index]), float(y[index]),
                        float(tx[index]), float(ty[index]),
                    )
                except RuntimeError:
                    odd.append(index)
                    continue
                moments = interval_moments(intervals, float(tx[index]), float(ty[index]))
                for key, value in moments.items():
                    if value is not None:
                        local[key][index] = float(value)
            if odd:
                raise RuntimeError(f"{geometry} seed {seed}: odd intersections at ray indices {odd[:10]}")
            for key in arrays[geometry]:
                arrays[geometry][key].append(local[key])
            seed_summaries.setdefault(str(seed), {})[geometry] = {
                "zero_chord_fraction": float(np.mean(local["chord_count"] == 0)),
                "mean_chord_count": float(np.mean(local["chord_count"])),
                "mean_a0_path_mm": float(np.mean(local["a0_path_mm"])),
                "mean_material_z_variance_mm2": float(np.nanmean(local["material_z_variance_mm2"])),
                "mean_normalized_moment_determinant_mm2": float(
                    np.nanmean(local["normalized_moment_determinant_mm2"])
                ),
                "odd_intersection_rays": len(odd),
            }
            input_audit[f"{geometry}:{seed}"] = {
                "stl": filename,
                "stl_sha256": sha256_file(stl),
                "rays": n_rays,
                "odd_intersection_rays": len(odd),
                "dedup_tolerance_mm": DEDUP_TOL_MM,
            }
            # Keep the dataset alive until after this geometry's rays are traced.
            _ = keepalive

    combined = {
        geometry: {
            key: np.concatenate(chunks)
            for key, chunks in fields.items()
        }
        for geometry, fields in arrays.items()
    }
    x_all, y_all = np.concatenate(all_x), np.concatenate(all_y)
    tx_all, ty_all = np.concatenate(all_tx), np.concatenate(all_ty)

    # Per-ray common-random-number contrasts and spatial maps for each CAD moment.
    summaries = summarize(combined)
    spatial = {}
    for geometry, fields in combined.items():
        spatial[geometry] = {}
        for key, values in fields.items():
            spatial[geometry][key] = _map(values, x_all, y_all)

    contrasts = {}
    names = list(GEOMETRIES)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            contrasts[f"{right}_minus_{left}"] = {}
            for key in combined[left]:
                a, b = combined[left][key], combined[right][key]
                delta = b - a
                finite = delta[np.isfinite(delta)]
                contrasts[f"{right}_minus_{left}"][key] = {
                    "mean_difference": float(np.mean(finite)) if len(finite) else None,
                    "median_difference": float(np.median(finite)) if len(finite) else None,
                    "q05_difference": float(np.quantile(finite, 0.05)) if len(finite) else None,
                    "q95_difference": float(np.quantile(finite, 0.95)) if len(finite) else None,
                    "n_common_rays": int(len(finite)),
                }

    output = {
        "schema_version": 1,
        "analysis": "CAD-only common-ray axial scattering-moment and chord-multiplicity audit",
        "beam": {
            "profile": "ELSA-like Gaussian (provisional scenario)",
            "sigma_x_mm": sigma_x_mm, "sigma_y_mm": sigma_y_mm,
            "divergence_x_mrad_rms": divergence_x_mrad,
            "divergence_y_mrad_rms": divergence_y_mrad,
            "seed_groups": seeds, "rays_per_seed": n_rays,
            "total_rays_per_geometry": int(n_rays * len(seeds)),
        },
        "moment_definition": {
            "a0": "integral over material of ds; geometric path length",
            "a1": "integral (z_exit-z) ds; Fermi-Eyges first lever-arm moment",
            "a2": "integral (z_exit-z)^2 ds; Fermi-Eyges second lever-arm moment",
            "z_exit_mm": DETECTOR_REFERENCE_Z_MM,
            "chord_count": "number of disjoint solid intervals along one incident ray",
            "moment_determinant": "A0*A2-A1^2; equals A0^2 times the path-weighted axial variance",
            "normalization": "all moments are geometric only; material scattering power is not applied",
        },
        "stl_inputs": input_audit,
        "per_seed_summaries": seed_summaries,
        "pooled_summaries": summaries,
        "paired_common_ray_differences": contrasts,
        "spatial_maps_1mm": spatial,
        "limitations": [
            "The CAD moments are explanatory geometric predictors, not detector observables or classifier features.",
            "No Geant4 scattering, energy loss, detector response, or measurement noise is simulated here.",
            "Fermi-Eyges moment identities motivate the descriptors; Geant4 EM Option 4 transport and non-Gaussian tails require direct detector-level validation.",
            "This analysis samples the provisional ELSA-like Gaussian phase space, not confirmed facility settings.",
            "The finite supplied STL models are used; results do not directly describe an infinite periodic gyroid.",
        ],
    }
    return output, combined, x_all, y_all, tx_all, ty_all


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--geometry-dir", type=Path, default=Path("geometry"))
    parser.add_argument("--output", type=Path, default=Path("results/topology/axial_moment_fingerprint.json"))
    parser.add_argument("--npz", type=Path, default=Path("results/topology/axial_moment_fingerprint.npz"))
    parser.add_argument("--rays-per-seed", type=int, default=10000)
    parser.add_argument("--seeds", type=int, nargs="+", default=[202612801, 202612802])
    args = parser.parse_args()
    result, arrays, x, y, tx, ty = analyze(args.geometry_dir, args.rays_per_seed, args.seeds)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    np.savez_compressed(
        args.npz, x_entry_mm=x, y_entry_mm=y,
        x_target_center_mm=x + tx * 8.0,
        y_target_center_mm=y + ty * 8.0,
        tx=tx, ty=ty,
        **{
            f"{geometry}_{key}": values
            for geometry, fields in arrays.items()
            for key, values in fields.items()
        },
    )
    print(json.dumps({
        "output": str(args.output), "npz": str(args.npz),
        "summary": {
            geometry: {
                key: value["mean"]
                for key, value in fields.items()
            }
            for geometry, fields in result["pooled_summaries"].items()
        },
    }, indent=2))


if __name__ == "__main__":
    main()
