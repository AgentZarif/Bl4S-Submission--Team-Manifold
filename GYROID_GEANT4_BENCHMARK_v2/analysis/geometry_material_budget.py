#!/usr/bin/env python3
"""Beam-weighted straight-ray material-path analysis for the four gyroid STLs.

This is a geometry-only diagnostic. It uses the same sampled incident rays for all
four meshes, retains zero-material paths, and does not use Geant4 truth as a
classifier feature. It does not model scattering inside the target.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
from typing import Any

import numpy as np

INTERSECTION_DEDUP_TOLERANCE_MM = 1.0e-6

GEOMETRIES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}
TRACKER_Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
SOURCE_Z_MM = -100.0
TARGET_ENTRY_Z_MM = -8.0
TARGET_EXIT_Z_MM = 8.0
TARGET_HALF_WIDTH_MM = 8.0
TRACKER_HALF_X_MM = 10.0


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
    divergence_x_mrad: float | None = None,
    divergence_y_mrad: float | None = None,
    tracker_half_y_mm: float | None = None,
) -> dict[str, Any]:
    """Reproduce the project's primary-generator phase space and tracker cuts."""
    if n_rays <= 0:
        raise ValueError("n_rays must be positive")
    if profile not in {"elsa_gaussian", "uniform_disk"}:
        raise ValueError("profile must be elsa_gaussian or uniform_disk")
    if profile == "elsa_gaussian" and (sigma_x_mm <= 0 or sigma_y_mm <= 0):
        raise ValueError("Gaussian beam sigmas must be positive")

    if divergence_x_mrad is None:
        divergence_x_mrad = 0.5 if profile == "elsa_gaussian" else 1.0
    if divergence_y_mrad is None:
        divergence_y_mrad = 0.2 if profile == "elsa_gaussian" else 1.0
    if divergence_x_mrad < 0 or divergence_y_mrad < 0:
        raise ValueError("Beam divergences cannot be negative")
    if tracker_half_y_mm is None:
        tracker_half_y_mm = 5.0 if profile == "elsa_gaussian" else 10.0
    if tracker_half_y_mm <= 0:
        raise ValueError("tracker_half_y_mm must be positive")

    rng = np.random.default_rng(seed)
    if profile == "elsa_gaussian":
        x_source = rng.normal(0.0, sigma_x_mm, n_rays)
        y_source = rng.normal(0.0, sigma_y_mm, n_rays)
    else:
        radius = 10.0 * np.sqrt(rng.random(n_rays))
        phi = 2.0 * np.pi * rng.random(n_rays)
        x_source = radius * np.cos(phi)
        y_source = radius * np.sin(phi)

    tx = rng.normal(0.0, divergence_x_mrad * 1.0e-3, n_rays)
    ty = rng.normal(0.0, divergence_y_mrad * 1.0e-3, n_rays)
    dz_entry = TARGET_ENTRY_Z_MM - SOURCE_Z_MM
    x_entry = x_source + tx * dz_entry
    y_entry = y_source + ty * dz_entry

    plane_dz = TRACKER_Z_MM - SOURCE_Z_MM
    plane_x = x_source[:, None] + tx[:, None] * plane_dz[None, :]
    plane_y = y_source[:, None] + ty[:, None] * plane_dz[None, :]
    nominal_acceptance = (
        np.all(np.abs(plane_x) <= TRACKER_HALF_X_MM, axis=1)
        & np.all(np.abs(plane_y) <= tracker_half_y_mm, axis=1)
    )
    return {
        "x_entry_mm": x_entry,
        "y_entry_mm": y_entry,
        "tx": tx,
        "ty": ty,
        "nominal_tracker_acceptance": nominal_acceptance,
        "configuration": {
            "n_rays": int(n_rays),
            "seed": int(seed),
            "profile": profile,
            "source_z_mm": SOURCE_Z_MM,
            "target_entry_z_mm": TARGET_ENTRY_Z_MM,
            "target_exit_z_mm": TARGET_EXIT_Z_MM,
            "sigma_x_mm": float(sigma_x_mm) if profile == "elsa_gaussian" else None,
            "sigma_y_mm": float(sigma_y_mm) if profile == "elsa_gaussian" else None,
            "uniform_disk_radius_mm": 10.0 if profile == "uniform_disk" else None,
            "divergence_x_mrad_rms": float(divergence_x_mrad),
            "divergence_y_mrad_rms": float(divergence_y_mrad),
            "tracker_active_size_x_mm": 2.0 * TRACKER_HALF_X_MM,
            "tracker_active_size_y_mm": 2.0 * tracker_half_y_mm,
            "tracker_plane_z_mm": TRACKER_Z_MM.tolist(),
            "acceptance_definition": (
                "Unscattered straight-line trajectory lies inside the active area "
                "at all six tracker planes; not a full Geant4 detector-efficiency model."
            ),
        },
    }


def build_locator(stl_path: Path, target_offset_x_mm: float = 0.0,
                  target_offset_y_mm: float = 0.0):
    """Load the [0,16] mm STL, centre z, and translate the target in x/y."""
    try:
        import vtk
    except ImportError as exc:
        raise RuntimeError("VTK is required; install it from the project environment.yml") from exc

    reader = vtk.vtkSTLReader()
    reader.SetFileName(str(stl_path))
    reader.Update()
    source = reader.GetOutput()
    if source.GetNumberOfCells() <= 0:
        raise ValueError(f"No STL facets read from {stl_path}")

    transform = vtk.vtkTransform()
    transform.Translate(float(target_offset_x_mm), float(target_offset_y_mm), -8.0)
    transform_filter = vtk.vtkTransformPolyDataFilter()
    transform_filter.SetTransform(transform)
    transform_filter.SetInputData(source)
    transform_filter.Update()
    shifted = transform_filter.GetOutput()

    locator = vtk.vtkOBBTree()
    locator.SetDataSet(shifted)
    locator.BuildLocator()
    return locator, shifted.GetNumberOfCells(), shifted


def straight_ray_path(
    locator: Any,
    x_at_entry_mm: float,
    y_at_entry_mm: float,
    tx: float,
    ty: float,
    points: Any | None = None,
    cell_ids: Any | None = None,
    dedup_tolerance_mm: float = INTERSECTION_DEDUP_TOLERANCE_MM,
) -> tuple[float, int]:
    """Return total in-solid length and number of unique surface intersections.

    VTK reports float-coordinate intersections. The 1 nm default preserves
    distinct near-coincident crossings in the supplied sheet-4 STL; a 10 nm
    merge incorrectly collapsed one entry/exit pair in the archived 20k-ray
    narrow-beam sample. The tolerance remains configurable for regression tests.
    """
    import vtk

    if not np.isfinite(dedup_tolerance_mm) or dedup_tolerance_mm <= 0:
        raise ValueError("dedup_tolerance_mm must be finite and positive")

    if points is None:
        points = vtk.vtkPoints()
    else:
        points.Reset()
    if cell_ids is None:
        cell_ids = vtk.vtkIdList()
    else:
        cell_ids.Reset()

    # Extend slightly outside the target to avoid relying on surface endpoints.
    z0, z1 = TARGET_ENTRY_Z_MM - 0.001, TARGET_EXIT_Z_MM + 0.001
    p0 = (
        x_at_entry_mm + tx * (z0 - TARGET_ENTRY_Z_MM),
        y_at_entry_mm + ty * (z0 - TARGET_ENTRY_Z_MM),
        z0,
    )
    p1 = (
        x_at_entry_mm + tx * (z1 - TARGET_ENTRY_Z_MM),
        y_at_entry_mm + ty * (z1 - TARGET_ENTRY_Z_MM),
        z1,
    )
    locator.IntersectWithLine(p0, p1, points, cell_ids)
    raw = np.asarray(
        [points.GetPoint(i) for i in range(points.GetNumberOfPoints())],
        dtype=float,
    ).reshape((-1, 3))
    if len(raw) == 0:
        return 0.0, 0

    raw = raw[np.argsort(raw[:, 2])]
    unique: list[np.ndarray] = []
    for point in raw:
        if not unique or np.linalg.norm(point - unique[-1]) > dedup_tolerance_mm:
            unique.append(point)
    if len(unique) % 2:
        return float("nan"), len(unique)

    path = 0.0
    for index in range(0, len(unique), 2):
        path += float(np.linalg.norm(unique[index + 1] - unique[index]))
    return path, len(unique)


def summarize_paths(paths_mm: np.ndarray, radiation_length_mm: float) -> dict:
    values = np.asarray(paths_mm, dtype=float)
    if values.ndim != 1 or len(values) == 0:
        raise ValueError("paths_mm must be a non-empty one-dimensional array")
    if not np.all(np.isfinite(values)) or np.any(values < -1.0e-9):
        raise ValueError("Path lengths must be finite and non-negative")
    if radiation_length_mm <= 0:
        raise ValueError("radiation_length_mm must be positive")
    values = np.maximum(values, 0.0)
    zero = values <= 1.0e-9
    material = values[~zero]
    return {
        "n_rays": int(len(values)),
        "zero_path_count": int(np.sum(zero)),
        "zero_path_fraction": float(np.mean(zero)),
        "nonzero_path_count": int(len(material)),
        "mean_path_mm": float(np.mean(values)),
        "median_path_mm": float(np.median(values)),
        "q05_path_mm": float(np.quantile(values, 0.05)),
        "q90_path_mm": float(np.quantile(values, 0.90)),
        "q95_path_mm": float(np.quantile(values, 0.95)),
        "q99_path_mm": float(np.quantile(values, 0.99)),
        "mean_nonzero_path_mm": float(np.mean(material)) if len(material) else 0.0,
        "median_nonzero_path_mm": float(np.median(material)) if len(material) else 0.0,
        "max_path_mm": float(np.max(values)),
        "mean_t_over_x0": float(np.mean(values) / radiation_length_mm),
        "median_t_over_x0": float(np.median(values) / radiation_length_mm),
        "radiation_length_mm_assumed": float(radiation_length_mm),
        "zero_paths_retained": True,
    }


def paired_comparison(a: np.ndarray, b: np.ndarray, label_a: str, label_b: str) -> dict:
    """Paired differences use identical incident rays through both geometries."""
    delta = np.asarray(b, dtype=float) - np.asarray(a, dtype=float)
    if delta.shape != np.asarray(a).shape:
        raise ValueError("Paired path arrays must have the same shape")
    std = float(np.std(delta, ddof=1)) if len(delta) > 1 else 0.0
    corr = None
    if np.std(a) > 0 and np.std(b) > 0:
        corr = float(np.corrcoef(a, b)[0, 1])
    return {
        "comparison": f"{label_b} minus {label_a}",
        "mean_paired_difference_mm": float(np.mean(delta)),
        "median_paired_difference_mm": float(np.median(delta)),
        "sd_paired_difference_mm": std,
        "q95_absolute_paired_difference_mm": float(np.quantile(np.abs(delta), 0.95)),
        "paired_standardized_mean_difference": (
            float(np.mean(delta) / std) if std > 0 else None
        ),
        "raywise_pearson_correlation": corr,
    }


def factorial_effects(paths: dict[str, np.ndarray]) -> dict:
    """2x2 architecture/pitch contrasts, calculated ray-by-ray and then averaged."""
    required = {"network4", "network8", "sheet4", "sheet8"}
    if set(paths) != required:
        raise ValueError(f"paths must contain exactly {sorted(required)}")
    n4, n8, s4, s8 = (np.asarray(paths[k], dtype=float) for k in
                      ("network4", "network8", "sheet4", "sheet8"))
    if len({v.shape for v in (n4, n8, s4, s8)}) != 1:
        raise ValueError("All four path arrays must have identical shapes")
    architecture = 0.5 * ((s4 + s8) - (n4 + n8))
    pitch = 0.5 * ((n8 + s8) - (n4 + s4))
    interaction = (s8 - s4) - (n8 - n4)

    def describe(values: np.ndarray) -> dict:
        return {
            "mean_mm": float(np.mean(values)),
            "sd_across_rays_mm": float(np.std(values, ddof=1)) if len(values) > 1 else 0.0,
            "q05_mm": float(np.quantile(values, 0.05)),
            "q95_mm": float(np.quantile(values, 0.95)),
        }

    return {
        "architecture_effect_sheet_minus_network": describe(architecture),
        "pitch_effect_8mm_minus_4mm": describe(pitch),
        "architecture_pitch_interaction": describe(interaction),
        "note": (
            "Contrasts are computed on identical ray positions and slopes. They are "
            "geometric path-length effects, not independent causal effects on measured "
            "scattering; the interaction uses the conventional difference-in-differences."
        ),
    }


def spatial_map(
    x_mm: np.ndarray,
    y_mm: np.ndarray,
    paths_mm: np.ndarray,
    selection: np.ndarray,
    bins: int = 16,
    min_cell_rays: int = 20,
) -> dict:
    """Entrance-position map; cells are ordered [y-row][x-column]."""
    if bins <= 0 or min_cell_rays < 1:
        raise ValueError("bins and min_cell_rays must be positive")
    x = np.asarray(x_mm, dtype=float)
    y = np.asarray(y_mm, dtype=float)
    p = np.asarray(paths_mm, dtype=float)
    selected = np.asarray(selection, dtype=bool)
    inside = (
        selected
        & (x >= -TARGET_HALF_WIDTH_MM) & (x < TARGET_HALF_WIDTH_MM)
        & (y >= -TARGET_HALF_WIDTH_MM) & (y < TARGET_HALF_WIDTH_MM)
    )
    ix = np.floor((x + TARGET_HALF_WIDTH_MM) * bins / (2 * TARGET_HALF_WIDTH_MM)).astype(int)
    iy = np.floor((y + TARGET_HALF_WIDTH_MM) * bins / (2 * TARGET_HALF_WIDTH_MM)).astype(int)
    counts = np.zeros((bins, bins), dtype=int)
    means = np.full((bins, bins), np.nan)
    q90 = np.full((bins, bins), np.nan)
    zero_fraction = np.full((bins, bins), np.nan)
    for row in range(bins):
        for col in range(bins):
            mask = inside & (iy == row) & (ix == col)
            values = p[mask]
            counts[row, col] = len(values)
            if len(values) >= min_cell_rays:
                means[row, col] = float(np.mean(values))
                q90[row, col] = float(np.quantile(values, 0.90))
                zero_fraction[row, col] = float(np.mean(values <= 1.0e-9))

    def matrix(values: np.ndarray):
        return [
            [None if not np.isfinite(v) else float(v) for v in row]
            for row in values
        ]

    edges = np.linspace(-TARGET_HALF_WIDTH_MM, TARGET_HALF_WIDTH_MM, bins + 1)
    return {
        "coordinate": "target-relative incident x,y at target entrance z=-8 mm",
        "row_order": "increasing y",
        "column_order": "increasing x",
        "bins_per_axis": bins,
        "bin_edges_mm": edges.tolist(),
        "min_cell_rays_for_statistics": min_cell_rays,
        "selected_rays_inside_sample_entrance_footprint": int(np.sum(inside)),
        "cell_counts": counts.tolist(),
        "mean_path_mm": matrix(means),
        "q90_path_mm": matrix(q90),
        "zero_path_fraction": matrix(zero_fraction),
        "note": (
            "Cells with fewer than min_cell_rays have null summary values. "
            "Zero-length paths are included in cell means and zero fractions."
        ),
    }


def load_mesh_volumes(audit_path: Path) -> dict[str, dict]:
    if not audit_path.is_file():
        return {}
    payload = json.loads(audit_path.read_text(encoding="utf-8"))
    by_file = {row["file"]: row for row in payload.get("results", [])}
    output = {}
    for name, filename in GEOMETRIES.items():
        row = by_file.get(filename)
        if row:
            volume = float(row["signed_volume_mm3"])
            output[name] = {
                "cad_solid_volume_mm3": volume,
                "cad_solid_fraction_of_16mm_cube": float(row["solid_fraction_of_16mm_cube"]),
                "cad_uniform_normal_incidence_mean_path_mm": volume / (16.0 * 16.0),
                "mesh_sha256_from_audit": row.get("sha256"),
            }
    return output


def analyze(
    geometry_dir: Path,
    n_rays: int = 10000,
    seed: int = 202612801,
    profile: str = "elsa_gaussian",
    sigma_x_mm: float = 4.0,
    sigma_y_mm: float = 2.0,
    divergence_x_mrad: float | None = None,
    divergence_y_mrad: float | None = None,
    tracker_half_y_mm: float | None = None,
    radiation_length_mm: float = 315.423,
    bins: int = 16,
    min_cell_rays: int = 20,
    mesh_audit: Path | None = None,
    ray_data_npz: Path | None = None,
    target_offset_x_mm: float = 0.0,
    target_offset_y_mm: float = 0.0,
) -> dict:
    if not np.isfinite(target_offset_x_mm) or not np.isfinite(target_offset_y_mm):
        raise ValueError("Target alignment offsets must be finite")
    beam = generate_beam(
        n_rays, seed, profile, sigma_x_mm, sigma_y_mm,
        divergence_x_mrad, divergence_y_mrad, tracker_half_y_mm,
    )
    config = beam["configuration"]
    accepted = beam["nominal_tracker_acceptance"]
    config["nominal_tracker_accepted_rays"] = int(np.sum(accepted))
    config["nominal_tracker_acceptance_fraction"] = float(np.mean(accepted))
    config["target_alignment_offset_x_mm"] = float(target_offset_x_mm)
    config["target_alignment_offset_y_mm"] = float(target_offset_y_mm)
    x_target_relative = beam["x_entry_mm"] - target_offset_x_mm
    y_target_relative = beam["y_entry_mm"] - target_offset_y_mm
    locators: dict[str, Any] = {}
    mesh_meta: dict[str, dict] = {}
    paths_by_geometry: dict[str, np.ndarray] = {}
    odd_events: dict[str, list[int]] = {}

    for geometry, filename in GEOMETRIES.items():
        stl = geometry_dir / filename
        if not stl.is_file():
            raise FileNotFoundError(stl)
        locator, triangle_count, keepalive = build_locator(
            stl, target_offset_x_mm, target_offset_y_mm
        )
        locators[geometry] = (locator, keepalive)
        mesh_meta[geometry] = {
            "stl_file": filename,
            "triangle_count": int(triangle_count),
            "stl_sha256": sha256_file(stl),
        }
        paths = np.empty(n_rays, dtype=float)
        bad: list[int] = []
        for index in range(n_rays):
            path, intersections = straight_ray_path(
                locator,
                float(beam["x_entry_mm"][index]),
                float(beam["y_entry_mm"][index]),
                float(beam["tx"][index]),
                float(beam["ty"][index]),
            )
            if not np.isfinite(path):
                bad.append(index)
            else:
                paths[index] = path
        if bad:
            odd_events[geometry] = bad[:20]
            raise RuntimeError(
                f"{geometry}: {len(bad)} rays produced an odd number of unique "
                f"surface intersections; first indices={bad[:20]}. Inspect mesh closure "
                "and grazing-ray handling before interpreting the path distribution."
            )
        paths_by_geometry[geometry] = paths

    cad = load_mesh_volumes(mesh_audit) if mesh_audit else {}
    geometry_results = {}
    for geometry, paths in paths_by_geometry.items():
        result = {
            "mesh": mesh_meta[geometry],
            "all_generated_rays": summarize_paths(paths, radiation_length_mm),
            "nominal_tracker_accepted_rays": summarize_paths(paths[accepted], radiation_length_mm)
            if np.any(accepted) else None,
            "nominal_tracker_acceptance_fraction": float(np.mean(accepted)),
            "spatial_map_all_generated": spatial_map(
                x_target_relative, y_target_relative, paths,
                np.ones(n_rays, dtype=bool), bins, min_cell_rays,
            ),
            "spatial_map_nominal_tracker_accepted": spatial_map(
                x_target_relative, y_target_relative, paths,
                accepted, bins, min_cell_rays,
            ),
        }
        if geometry in cad:
            result["cad_global_volume_reference"] = cad[geometry]
        geometry_results[geometry] = result

    pairwise = {}
    for a, b in itertools.combinations(GEOMETRIES, 2):
        pairwise[f"{a}_vs_{b}"] = {
            "all_generated_rays": paired_comparison(
                paths_by_geometry[a], paths_by_geometry[b], a, b
            ),
            "nominal_tracker_accepted_rays": paired_comparison(
                paths_by_geometry[a][accepted], paths_by_geometry[b][accepted], a, b
            ) if np.any(accepted) else None,
        }

    effects = {
        "all_generated_rays": factorial_effects(paths_by_geometry),
        "nominal_tracker_accepted_rays": factorial_effects({
            name: values[accepted] for name, values in paths_by_geometry.items()
        }) if np.any(accepted) else None,
    }
    if cad:
        vol = {name: values["cad_solid_volume_mm3"] for name, values in cad.items()}
        for name in GEOMETRIES:
            other = [vol[x] for x in GEOMETRIES if x != name and x in vol]
            if name in vol and len(other) == 3:
                geometry_results[name]["cad_global_volume_reference"][
                    "relative_volume_difference_vs_other_three_mean"
                ] = float((vol[name] - np.mean(other)) / np.mean(other))

    if ray_data_npz is not None:
        ray_data_npz.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(
            ray_data_npz,
            x_entry_mm=beam["x_entry_mm"],
            y_entry_mm=beam["y_entry_mm"],
            x_target_relative_mm=x_target_relative,
            y_target_relative_mm=y_target_relative,
            tx=beam["tx"],
            ty=beam["ty"],
            nominal_tracker_acceptance=accepted,
            target_offset_x_mm=np.asarray([target_offset_x_mm], dtype=float),
            target_offset_y_mm=np.asarray([target_offset_y_mm], dtype=float),
            **{f"path_{name}_mm": values for name, values in paths_by_geometry.items()},
        )

    return {
        "schema_version": 1,
        "ray_data_npz": str(ray_data_npz) if ray_data_npz is not None else None,
        "analysis": "common-random-number straight-ray CAD material-path comparison",
        "intersection_deduplication_tolerance_mm": float(INTERSECTION_DEDUP_TOLERANCE_MM),
        "beam_configuration": config,
        "material_model": {
            "radiation_length_mm_assumed": float(radiation_length_mm),
            "note": (
                "315.423 mm is the provisional Geant4 PLA C3H4O2 repeat-unit model "
                "from the current project audit. Replace with run_metadata.json for the "
                "approved material and measured as-built density. Path length itself is "
                "a geometry-only quantity."
            ),
        },
        "geometry_results": geometry_results,
        "paired_geometry_comparisons": pairwise,
        "two_factor_architecture_pitch_contrasts": effects,
        "method_limits": [
            "All four STLs are sampled with exactly the same incident ray positions and slopes; a target offset translates all four meshes relative to the fixed beam and tracker.",
            "The ray is straight through the target; multiple scattering and energy loss inside the target are not simulated.",
            "The nominal tracker acceptance uses straight-line intersections with all six active planes; scattering-dependent downstream losses are not represented.",
            "This is an explanatory geometry audit. target_path_mm and these maps must not be used as classifier inputs or presented as directly measurable experimental observables.",
            "The CAD-volume mean-path reference V/(16 mm x 16 mm) applies only to a uniform, normally incident beam over the full square cross-section; it is not the expected mean for the Gaussian ELSA profile.",
            "The STL mesh audit screens facets, bounds, winding and signed volume but is not a formal proof of watertight edge closure.",
            "VTK surface intersections are deduplicated at 1e-6 mm; regression evidence shows the prior 1e-5 mm setting merged two distinct, oppositely oriented near-coincident sheet-4 crossings in one archived ray.",
        ],
        "quality_checks": {
            "all_four_geometries_present": len(geometry_results) == 4,
            "odd_intersection_geometries": odd_events,
            "all_path_values_finite_and_nonnegative": all(
                np.all(np.isfinite(p)) and np.all(p >= -1.0e-9)
                for p in paths_by_geometry.values()
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare beam-weighted straight-ray path lengths through the four gyroid STLs."
    )
    parser.add_argument("--geometry-dir", type=Path, default=Path("geometry"))
    parser.add_argument("--mesh-audit", type=Path, default=Path("reports/mesh_audit_v2.json"))
    parser.add_argument("--output", type=Path, default=Path("results/geometry_material_budget/material_budget.json"))
    parser.add_argument("--rays", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=202612801)
    parser.add_argument("--profile", choices=["elsa_gaussian", "uniform_disk"], default="elsa_gaussian")
    parser.add_argument("--sigma-x-mm", type=float, default=4.0)
    parser.add_argument("--sigma-y-mm", type=float, default=2.0)
    parser.add_argument("--divergence-x-mrad", type=float, default=None)
    parser.add_argument("--divergence-y-mrad", type=float, default=None)
    parser.add_argument("--tracker-half-y-mm", type=float, default=None)
    parser.add_argument("--radiation-length-mm", type=float, default=315.423)
    parser.add_argument("--bins", type=int, default=16)
    parser.add_argument("--min-cell-rays", type=int, default=20)
    parser.add_argument("--target-offset-x-mm", type=float, default=0.0,
                        help="Translate all target meshes relative to the beam in x (mm)")
    parser.add_argument("--target-offset-y-mm", type=float, default=0.0,
                        help="Translate all target meshes relative to the beam in y (mm)")
    parser.add_argument("--ray-data-npz", type=Path, default=None,
                        help="Optional path for compressed per-ray positions, slopes, acceptance and four path arrays")
    args = parser.parse_args()

    report = analyze(
        args.geometry_dir, args.rays, args.seed, args.profile,
        args.sigma_x_mm, args.sigma_y_mm,
        args.divergence_x_mrad, args.divergence_y_mrad,
        args.tracker_half_y_mm, args.radiation_length_mm,
        args.bins, args.min_cell_rays, args.mesh_audit, args.ray_data_npz,
        args.target_offset_x_mm, args.target_offset_y_mm,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "output": str(args.output),
        "geometries": sorted(report["geometry_results"]),
        "generated_rays": args.rays,
        "nominal_tracker_acceptance_fraction": report["beam_configuration"]["nominal_tracker_acceptance_fraction"],
        "quality_checks": report["quality_checks"],
    }, indent=2))


if __name__ == "__main__":
    main()
