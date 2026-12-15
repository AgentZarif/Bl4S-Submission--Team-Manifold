#!/usr/bin/env python3
"""Stress-test material-pilot W68 contrasts against larger per-hit position noise.

The original CSV coordinates already contain 3 um independent Gaussian
smearing. This script adds only the extra independent noise needed to reach
a requested total RMS hit-coordinate resolution. It is a reduced-order
transformation of stored hit data, not new Geant4 transport or facility data.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Any, Sequence
import sys

import numpy as np

REPORT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(REPORT_DIR))
from evaluate_material_pilot import estimate

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
MATERIALS = ("alsi10mg", "alumina")
DEFAULT_SEEDS = (202612520, 202612521, 202612522, 202612523, 202612524)
Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
Z_UP_MM = Z_MM[:3]
Z_DOWN_MM = Z_MM[3:]
Z_UP_CENTERED = Z_UP_MM - np.mean(Z_UP_MM)
Z_DOWN_CENTERED = Z_DOWN_MM - np.mean(Z_DOWN_MM)
SXX_UP_MM2 = float(np.sum(Z_UP_CENTERED**2))
SXX_DOWN_MM2 = float(np.sum(Z_DOWN_CENTERED**2))
BASE_HIT_RESOLUTION_UM = 3.0
ANALYSIS_HALF_X_MM = 8.0
ANALYSIS_HALF_Y_MM = 4.0
GAUSSIAN_W68_FACTOR = 0.994457883209753


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_hit_array(path: Path) -> np.ndarray:
    """Read event/plane/x/y rows into an event × 6 planes × 2 axes array."""
    if not path.is_file():
        raise FileNotFoundError(path)
    events: dict[int, np.ndarray] = {}
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: missing one of {sorted(required)}")
        for row in reader:
            event = int(row["event"])
            plane = int(row["plane"])
            if not 0 <= plane < 6:
                continue
            if event not in events:
                events[event] = np.full((6, 2), np.nan, dtype=float)
            if np.isfinite(events[event][plane, 0]):
                raise ValueError(f"{path}: duplicate event/plane {event}/{plane}")
            events[event][plane] = (float(row["x_mm"]), float(row["y_mm"]))
    if not events:
        raise ValueError(f"{path}: no tracker hit rows")
    return np.stack([events[event] for event in sorted(events)], axis=0)


def analytic_delta_theta_noise_sigma_mrad(hit_resolution_um: float) -> float:
    """RMS error of the difference between independent 3-plane slope fits."""
    resolution = float(hit_resolution_um)
    if not math.isfinite(resolution) or resolution <= 0.0:
        raise ValueError("hit_resolution_um must be finite and positive")
    sigma_mm = resolution / 1000.0
    variance_per_slope = sigma_mm**2 / SXX_UP_MM2 + sigma_mm**2 / SXX_DOWN_MM2
    return 1000.0 * math.sqrt(variance_per_slope)


def reconstruct_w68(
    hit_array: np.ndarray,
    *,
    extra_noise_sigma_um: float = 0.0,
    noise_seed: int = 0,
) -> tuple[float, float, int]:
    """Apply optional additional hit noise, exact fixed-window reconstruction and W68."""
    hits = np.asarray(hit_array, dtype=float).copy()
    if hits.ndim != 3 or hits.shape[1:] != (6, 2):
        raise ValueError("hit_array must have shape (events, 6 planes, 2 coordinates)")
    extra = float(extra_noise_sigma_um)
    if not math.isfinite(extra) or extra < 0.0:
        raise ValueError("extra_noise_sigma_um must be finite and non-negative")
    finite = np.isfinite(hits)
    if extra > 0.0:
        rng = np.random.default_rng(int(noise_seed))
        noise = rng.normal(0.0, extra / 1000.0, size=hits.shape)
        hits[finite] += noise[finite]
    complete = np.all(np.isfinite(hits), axis=(1, 2))
    hits = hits[complete]
    if len(hits) == 0:
        return math.nan, math.nan, 0

    slope_up = np.sum(
        Z_UP_CENTERED[None, :, None] * hits[:, :3, :], axis=1
    ) / SXX_UP_MM2
    slope_down = np.sum(
        Z_DOWN_CENTERED[None, :, None] * hits[:, 3:, :], axis=1
    ) / SXX_DOWN_MM2
    intercept = np.mean(hits[:, :3, :], axis=1) - slope_up * np.mean(Z_UP_MM)
    dtheta_mrad = (slope_down - slope_up) * 1000.0
    inside = (
        (np.abs(intercept[:, 0]) <= ANALYSIS_HALF_X_MM)
        & (np.abs(intercept[:, 1]) <= ANALYSIS_HALF_Y_MM)
    )
    selected = dtheta_mrad[inside]
    if len(selected) < 2:
        return math.nan, math.nan, int(len(selected))

    widths = []
    for axis in (0, 1):
        q16, q84 = np.quantile(selected[:, axis], (0.16, 0.84))
        widths.append(float((q84 - q16) / 2.0))
    return widths[0], widths[1], int(len(selected))


def _noise_seed(key: tuple[Any, ...], total_resolution_um: float, replicate: int) -> int:
    token = f"{key}|{total_resolution_um:.1f}|{replicate}|BL4S-resolution-audit".encode()
    return zlib.crc32(token) & 0xFFFFFFFF


def _contrast_values(deltas: dict[str, dict[str, float]]) -> dict[str, float]:
    n4, n8 = deltas["network4"], deltas["network8"]
    s4, s8 = deltas["sheet4"], deltas["sheet8"]
    return {
        "architecture_sheet_minus_network_mrad": 0.5 * (
            (s4["x"] + s8["x"]) - (n4["x"] + n8["x"])
        ),
        "pitch_4mm_minus_8mm_mrad": 0.5 * (
            (n4["x"] + s4["x"]) - (n8["x"] + s8["x"])
        ),
        "architecture_pitch_interaction_mrad": (
            (s4["x"] - s8["x"]) - (n4["x"] - n8["x"])
        ),
    }


def _contrasts_for_axis(
    deltas: dict[str, dict[str, dict[str, float]]], axis: str
) -> dict[str, float]:
    n4, n8 = deltas["network4"], deltas["network8"]
    s4, s8 = deltas["sheet4"], deltas["sheet8"]
    return {
        "architecture_sheet_minus_network_mrad": 0.5 * (
            (s4[axis] + s8[axis]) - (n4[axis] + n8[axis])
        ),
        "pitch_4mm_minus_8mm_mrad": 0.5 * (
            (n4[axis] + s4[axis]) - (n8[axis] + s8[axis])
        ),
        "architecture_pitch_interaction_mrad": (
            (s4[axis] - s8[axis]) - (n4[axis] - n8[axis])
        ),
    }


def load_inputs(results_root: Path, seeds: Sequence[int]):
    empty_arrays = {}
    empty_hashes = {}
    target_arrays = {}
    target_hashes = {}
    for seed in seeds:
        alsi_empty = results_root / "alsi10mg" / "empty" / f"seed-{seed}" / "hits_empty.csv"
        alumina_empty = results_root / "alumina" / "empty" / f"seed-{seed}" / "hits_empty.csv"
        hash_alsi = sha256_file(alsi_empty)
        hash_alumina = sha256_file(alumina_empty)
        if hash_alsi != hash_alumina:
            raise ValueError(f"Empty-reference CSVs differ between material folders for seed {seed}")
        empty_arrays[seed] = read_hit_array(alsi_empty)
        empty_hashes[str(seed)] = hash_alsi
        for material in MATERIALS:
            for geometry in GEOMETRIES:
                path = (
                    results_root / material / "targets" / geometry
                    / f"seed-{seed}" / "hits_target.csv"
                )
                target_arrays[(material, geometry, seed)] = read_hit_array(path)
                target_hashes[f"{material}/{geometry}/{seed}"] = sha256_file(path)
    return empty_arrays, target_arrays, empty_hashes, target_hashes


def run_noise_replicate(
    empty_arrays: dict[int, np.ndarray],
    target_arrays: dict[tuple[str, str, int], np.ndarray],
    seeds: Sequence[int],
    total_resolution_um: float,
    replicate: int,
) -> dict[tuple[str, int, str], dict[str, float]]:
    extra = math.sqrt(max(0.0, total_resolution_um**2 - BASE_HIT_RESOLUTION_UM**2))
    block_contrasts = {}
    for material in MATERIALS:
        for seed in seeds:
            empty_key = ("empty", "shared", seed)
            empty_wx, empty_wy, _ = reconstruct_w68(
                empty_arrays[seed],
                extra_noise_sigma_um=extra,
                noise_seed=_noise_seed(empty_key, total_resolution_um, replicate),
            )
            deltas = {}
            for geometry in GEOMETRIES:
                key = (material, geometry, seed)
                target_wx, target_wy, _ = reconstruct_w68(
                    target_arrays[key],
                    extra_noise_sigma_um=extra,
                    noise_seed=_noise_seed(key, total_resolution_um, replicate),
                )
                deltas[geometry] = {
                    "x": target_wx - empty_wx,
                    "y": target_wy - empty_wy,
                }
            for axis in ("x", "y"):
                block_contrasts[(material, seed, axis)] = _contrasts_for_axis(deltas, axis)
    return block_contrasts


def build_sensitivity_report(
    results_root: Path,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    resolutions_um: Sequence[float] = (3.0, 4.0, 5.0, 6.0),
    augmentation_replicates: int = 12,
) -> dict[str, Any]:
    seeds = tuple(int(seed) for seed in seeds)
    resolutions = tuple(float(value) for value in resolutions_um)
    if len(seeds) < 3 or len(set(seeds)) != len(seeds):
        raise ValueError("At least three unique seed blocks are required")
    if not resolutions or any(
        not math.isfinite(value) or value < BASE_HIT_RESOLUTION_UM for value in resolutions
    ):
        raise ValueError("Every total resolution must be finite and at least 3 um")
    if augmentation_replicates < 1:
        raise ValueError("augmentation_replicates must be at least one")

    empty_arrays, target_arrays, empty_hashes, target_hashes = load_inputs(results_root, seeds)
    scenario_reports = []
    for resolution in resolutions:
        n_replicates = 1 if math.isclose(resolution, BASE_HIT_RESOLUTION_UM) else augmentation_replicates
        replicate_blocks = [
            run_noise_replicate(
                empty_arrays, target_arrays, seeds, resolution, replicate
            )
            for replicate in range(n_replicates)
        ]
        material_reports = {}
        for material in MATERIALS:
            material_reports[material] = {}
            for axis in ("x", "y"):
                material_reports[material][axis] = {}
                names = (
                    "architecture_sheet_minus_network_mrad",
                    "pitch_4mm_minus_8mm_mrad",
                    "architecture_pitch_interaction_mrad",
                )
                for name in names:
                    values_by_seed = []
                    means_by_replicate = []
                    for seed in seeds:
                        values_by_seed.append(float(np.mean([
                            block[(material, seed, axis)][name]
                            for block in replicate_blocks
                        ])))
                    for block in replicate_blocks:
                        means_by_replicate.append(float(np.mean([
                            block[(material, seed, axis)][name] for seed in seeds
                        ])))
                    result = estimate(values_by_seed)
                    result["values_by_seed_after_noise_augmentation_average_mrad"] = values_by_seed
                    result["augmentation_replicates"] = n_replicates
                    result["replicate_mean_sd_mrad"] = (
                        float(np.std(means_by_replicate, ddof=1))
                        if n_replicates > 1 else 0.0
                    )
                    result["replicate_mean_range_mrad"] = [
                        float(np.min(means_by_replicate)),
                        float(np.max(means_by_replicate)),
                    ]
                    material_reports[material][axis][name] = result

        paired_reports = {}
        for axis in ("x", "y"):
            paired_reports[axis] = {}
            for name in (
                "architecture_sheet_minus_network_mrad",
                "pitch_4mm_minus_8mm_mrad",
                "architecture_pitch_interaction_mrad",
            ):
                paired_by_seed = []
                means_by_replicate = []
                for seed in seeds:
                    paired_by_seed.append(float(np.mean([
                        block[("alumina", seed, axis)][name]
                        - block[("alsi10mg", seed, axis)][name]
                        for block in replicate_blocks
                    ])))
                for block in replicate_blocks:
                    means_by_replicate.append(float(np.mean([
                        block[("alumina", seed, axis)][name]
                        - block[("alsi10mg", seed, axis)][name]
                        for seed in seeds
                    ])))
                result = estimate(paired_by_seed)
                result["values_by_seed_after_noise_augmentation_average_mrad"] = paired_by_seed
                result["augmentation_replicates"] = n_replicates
                result["replicate_mean_sd_mrad"] = (
                    float(np.std(means_by_replicate, ddof=1))
                    if n_replicates > 1 else 0.0
                )
                result["replicate_mean_range_mrad"] = [
                    float(np.min(means_by_replicate)),
                    float(np.max(means_by_replicate)),
                ]
                paired_reports[axis][name] = result

        sigma_delta = analytic_delta_theta_noise_sigma_mrad(resolution)
        scenario_reports.append({
            "total_per_hit_coordinate_resolution_um": resolution,
            "additional_noise_sigma_um_added_to_existing_3um": math.sqrt(
                max(0.0, resolution**2 - BASE_HIT_RESOLUTION_UM**2)
            ),
            "single_track_delta_theta_measurement_sigma_mrad": sigma_delta,
            "pure_gaussian_measurement_w68_mrad": GAUSSIAN_W68_FACTOR * sigma_delta,
            "augmentation_replicates": n_replicates,
            "material_model_contrasts": material_reports,
            "paired_material_model_differences": paired_reports,
        })

    return {
        "schema": "gyroid-material-resolution-sensitivity-1.0",
        "purpose": (
            "Reduced-order independent Gaussian hit-noise augmentation of the stored "
            "material-pilot hit coordinates; not new Geant4 transport."
        ),
        "input_artifact": "alsi10mg-gyroid-five-block-material-pilot, artifact 16852562203",
        "input_hit_resolution_um": BASE_HIT_RESOLUTION_UM,
        "tracker_plane_z_mm": Z_MM.tolist(),
        "analysis_window_mm": {"x": [-8.0, 8.0], "y": [-4.0, 4.0]},
        "independent_seed_blocks": list(seeds),
        "empty_reference_sha256_by_seed": empty_hashes,
        "target_hit_csv_sha256": target_hashes,
        "assumptions": [
            "The stored hit coordinates already include independent 3 um Gaussian x/y smearing at each plane.",
            "Higher-resolution scenarios add independent Gaussian coordinate noise with sigma sqrt(total_sigma^2 - 3^2) um.",
            "The same added noise realization is applied to the shared empty reference for both material-model comparisons.",
            "The original hit-only six-plane slope reconstruction and incoming-intercept fiducial cut are reapplied.",
            "Each of the five original Geant4 seed groups remains the independent uncertainty unit.",
            "Twelve noise augmentations are averaged within each original seed block; they do not create twelve new independent physics or Geant4 blocks.",
        ],
        "analytic_resolution_reference": [
            {
                "total_per_hit_coordinate_resolution_um": value,
                "single_track_delta_theta_measurement_sigma_mrad":
                    analytic_delta_theta_noise_sigma_mrad(value),
                "pure_gaussian_measurement_w68_mrad":
                    GAUSSIAN_W68_FACTOR * analytic_delta_theta_noise_sigma_mrad(value),
            }
            for value in resolutions
        ],
        "scenarios": scenario_reports,
        "limitations": [
            "ELSA's published phrase 'few-micrometre tracking resolution' is not interpreted here as a measured per-plane point resolution.",
            "The 3 um baseline is the simulation's assumed per-hit coordinate sigma, not a measured ANEMONE specification.",
            "Added independent Gaussian noise does not model alignment, non-Gaussian residuals, correlated telescope errors, efficiency, dead pixels, rolling shutter, trigger association or material changes.",
            "This is a reduced-order hit-coordinate transformation, not a Geant4 rerun or facility validation.",
            "The 16 x 8 mm incoming-intercept cut is reapplied after noise; therefore changes can include small selection-boundary effects as well as angular broadening.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-root", type=Path, required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--resolutions-um", type=float, nargs="+", default=[3.0, 4.0, 5.0, 6.0])
    parser.add_argument("--augmentation-replicates", type=int, default=12)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = build_sensitivity_report(
        args.results_root, args.seeds, args.resolutions_um, args.augmentation_replicates
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        scenario["total_per_hit_coordinate_resolution_um"]: {
            material: {
                axis: round(values["architecture_sheet_minus_network_mrad"]["mean_mrad"], 5)
                for axis, values in axes.items()
            }
            for material, axes in scenario["material_model_contrasts"].items()
        }
        for scenario in report["scenarios"]
    }, indent=2))


if __name__ == "__main__":
    main()
