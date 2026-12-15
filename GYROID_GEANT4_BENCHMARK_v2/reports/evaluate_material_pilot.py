#!/usr/bin/env python3
"""Hit-only analysis of the AlSi10Mg-versus-alumina Geant4 material pilot.

The evaluator reads only event, plane, x_mm and y_mm from tracker CSV files.
Geant4 truth columns, including target_path_mm, are not used as observables.
Each independent seed is one simulation block. This is a model comparison,
not facility validation or physical material qualification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from evaluate_stageB_fixed_window import GEOMETRIES, global_summary, load_tracks

EXPECTED_RUN = {
    "momentum_GeV_c": 3.2,
    "beam_profile": "elsa_gaussian",
    "beam_sigma_x_mm": 4.0,
    "beam_sigma_y_mm": 2.0,
    "beam_divergence_x_mrad_rms": 0.5,
    "beam_divergence_y_mrad_rms": 0.2,
    "tracker_active_size_x_mm": 20,
    "tracker_active_size_y_mm": 10,
    "tracker_plane_z_mm": [-75, -50, -25, 25, 50, 75],
    "tracker_plane_thickness_um": 50,
    "hit_coordinate_smearing_um": 3,
    "beam_momentum_sigma_GeV_c": 0.0,
    "em_option": 4,
    "geant4_version_number": 1143,
    "generated_events_requested": 12000,
}
T975 = {
    2: 12.706204736,
    3: 4.30265273,
    4: 3.182446305,
    5: 2.776445105,
    6: 2.570581836,
    7: 2.446911851,
    8: 2.364624252,
    9: 2.306004135,
    10: 2.262157163,
    11: 2.228138852,
    12: 2.20098516,
    13: 2.17881283,
    14: 2.160368656,
    15: 2.144786688,
    16: 2.131449546,
    17: 2.119905299,
    18: 2.109815578,
    19: 2.10092204,
    20: 2.093024054,
    21: 2.085963447,
    22: 2.079613845,
    23: 2.073873068,
    24: 2.06865761,
    25: 2.063898562,
    26: 2.059538553,
    27: 2.055529439,
    28: 2.051830516,
    29: 2.048407142,
    30: 2.045229642,
    31: 2.042272456,
}

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_metadata(path: Path, material: str, geometry: str, seed: int) -> dict:
    metadata_path = path.parent / "run_metadata.json"
    if not metadata_path.is_file():
        raise FileNotFoundError(metadata_path)
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    expected = {
        **EXPECTED_RUN,
        "material_mode": material,
        "geometry": geometry,
        "seed": seed,
    }
    for key, value in expected.items():
        # Pre-spread benchmark artifacts predate this optional metadata field;
        # their missing value is equivalent to the fixed-momentum default 0.
        observed = metadata.get(key, 0.0 if key == "beam_momentum_sigma_GeV_c" else None)
        if observed != value:
            raise ValueError(
                f"{metadata_path}: {key} expected {value!r}, got {observed!r}"
            )
    if not np.isfinite(metadata.get("material_radiation_length_mm", np.nan)):
        raise ValueError(f"{metadata_path}: missing/non-finite Geant4 radiation length")
    if metadata["material_radiation_length_mm"] <= 0:
        raise ValueError(f"{metadata_path}: non-positive Geant4 radiation length")
    if metadata.get("material_density_g_cm3", 0) <= 0:
        raise ValueError(f"{metadata_path}: non-positive material density")

    expected_models = {
        "alsi10mg": ("AlSi10Mg_Nominal", 2.67),
        "alumina": ("Al2O3_DLP_Sintered_Approx", 3.04),
    }
    model_name, nominal_density = expected_models[material]
    if metadata.get("material_model") != model_name:
        raise ValueError(
            f"{metadata_path}: expected Geant4 material model {model_name!r}, "
            f"got {metadata.get('material_model')!r}"
        )
    if not np.isclose(
        metadata["material_density_g_cm3"], nominal_density, rtol=0.0, atol=0.02
    ):
        raise ValueError(
            f"{metadata_path}: expected nominal density near {nominal_density} g/cm3, "
            f"got {metadata['material_density_g_cm3']}"
        )
    if material == "alsi10mg":
        composition = metadata.get("nominal_composition_mass_fraction", {})
        expected_composition = {"Al": 0.900, "Si": 0.097, "Mg": 0.003}
        if composition != expected_composition:
            raise ValueError(
                f"{metadata_path}: nominal AlSi10Mg composition does not match "
                f"{expected_composition!r}"
            )
    return metadata


def load_run(path: Path, material: str, geometry: str, seed: int):
    if not path.is_file():
        raise FileNotFoundError(path)
    metadata = validate_metadata(path, material, geometry, seed)
    tracks, audit = load_tracks(path)
    if len(tracks) < 2:
        raise ValueError(f"{path}: fewer than two complete tracks in the fixed 16 x 8 mm window")
    summary = global_summary(tracks)
    if not np.isfinite(summary).all():
        raise ValueError(f"{path}: non-finite hit-only summary")
    return summary, audit, metadata


def estimate(values: list[float]) -> dict[str, Any]:
    array = np.asarray(values, dtype=float)
    if array.ndim != 1 or len(array) < 3 or not np.isfinite(array).all():
        raise ValueError("At least three finite independent block values are required")
    mean = float(np.mean(array))
    sd = float(np.std(array, ddof=1))
    # T975 is keyed by sample count n (equivalently df + 1), not degrees of freedom.
    critical = T975.get(len(array))
    if critical is None:
        raise ValueError("This report supports 3 to 31 independent blocks")
    half_width = critical * sd / np.sqrt(len(array))
    return {
        "n_independent_blocks": int(len(array)),
        "mean_mrad": mean,
        "sd_between_blocks_mrad": sd,
        "ci95_student_t_mrad": [float(mean - half_width), float(mean + half_width)],
        "values_by_block_mrad": [float(value) for value in array],
    }


def contrasts(delta: dict[str, dict[str, float]], axis: str) -> dict[str, float]:
    n4 = delta["network4"][axis]
    n8 = delta["network8"][axis]
    s4 = delta["sheet4"][axis]
    s8 = delta["sheet8"][axis]
    return {
        "architecture_sheet_minus_network_mrad": 0.5 * ((s4 + s8) - (n4 + n8)),
        "pitch_4mm_minus_8mm_mrad": 0.5 * ((n4 + s4) - (n8 + s8)),
        "architecture_pitch_interaction_mrad": (s4 - s8) - (n4 - n8),
    }


def analyse_material(root: Path, material: str, seeds: list[int]) -> dict[str, Any]:
    blocks = []
    run_hashes = {}
    metadata_by_run = {}
    metadata_hashes = {}
    for seed in seeds:
        base = root / material
        empty_path = base / "empty" / f"seed-{seed}" / "hits_empty.csv"
        empty, empty_audit, empty_metadata = load_run(empty_path, material, "empty", seed)
        delta: dict[str, dict[str, float]] = {}
        track_counts = {"empty": empty_audit["complete_six_plane_tracks_in_window"]}
        complete_plane_event_counts = {
            "empty": empty_audit["complete_six_plane_events_before_window"]
        }
        for geometry in GEOMETRIES:
            target_path = base / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
            target, target_audit, target_metadata = load_run(
                target_path, material, geometry, seed
            )
            delta[geometry] = {
                "x": float(target[2] - empty[2]),
                "y": float(target[3] - empty[3]),
            }
            track_counts[geometry] = target_audit["complete_six_plane_tracks_in_window"]
            complete_plane_event_counts[geometry] = (
                target_audit["complete_six_plane_events_before_window"]
            )
            for file_path, metadata in (
                (empty_path, empty_metadata),
                (target_path, target_metadata),
            ):
                relative = str(file_path.relative_to(root))
                run_hashes[relative] = sha256_file(file_path)
                metadata_hashes[str((file_path.parent / "run_metadata.json").relative_to(root))] = sha256_file(file_path.parent / "run_metadata.json")
                metadata_by_run[relative] = {
                    "geometry": metadata["geometry"],
                    "seed": metadata["seed"],
                    "material_mode": metadata["material_mode"],
                    "density_g_cm3": metadata["material_density_g_cm3"],
                    "radiation_length_mm": metadata["material_radiation_length_mm"],
                }
        blocks.append({
            "seed": seed,
            "delta_w68_mrad": delta,
            "contrasts_mrad": {
                "x": contrasts(delta, "x"),
                "y": contrasts(delta, "y"),
            },
            "complete_tracks_in_window": track_counts,
            "complete_six_plane_events_before_window": complete_plane_event_counts,
        })

    output_contrasts = {}
    for axis in ("x", "y"):
        output_contrasts[axis] = {}
        for key in (
            "architecture_sheet_minus_network_mrad",
            "pitch_4mm_minus_8mm_mrad",
            "architecture_pitch_interaction_mrad",
        ):
            values = [block["contrasts_mrad"][axis][key] for block in blocks]
            output_contrasts[axis][key] = estimate(values)

    first_metadata = next(iter(metadata_by_run.values()))
    return {
        "material_mode": material,
        "geant4_material_density_g_cm3": first_metadata["density_g_cm3"],
        "geant4_material_radiation_length_mm": first_metadata["radiation_length_mm"],
        "independent_blocks": blocks,
        "contrasts": output_contrasts,
        "run_metadata": metadata_by_run,
        "run_metadata_sha256": metadata_hashes,
        "hit_csv_sha256": run_hashes,
    }


def paired_material_differences(
    alsi10mg: dict[str, Any], alumina: dict[str, Any]
) -> dict[str, Any]:
    """Compare the two material models on the same independent seed blocks."""
    alsi_blocks = alsi10mg["independent_blocks"]
    alumina_blocks = alumina["independent_blocks"]
    alsi_seeds = [block["seed"] for block in alsi_blocks]
    alumina_seeds = [block["seed"] for block in alumina_blocks]
    if alsi_seeds != alumina_seeds:
        raise ValueError("Material-model comparison requires identical ordered seed groups")

    output: dict[str, Any] = {"sign_convention": "alumina minus AlSi10Mg"}
    output["factor_contrasts"] = {}
    contrast_names = (
        "architecture_sheet_minus_network_mrad",
        "pitch_4mm_minus_8mm_mrad",
        "architecture_pitch_interaction_mrad",
    )
    for axis in ("x", "y"):
        output["factor_contrasts"][axis] = {}
        for name in contrast_names:
            differences = [
                alumina_block["contrasts_mrad"][axis][name]
                - alsi_block["contrasts_mrad"][axis][name]
                for alsi_block, alumina_block in zip(alsi_blocks, alumina_blocks)
            ]
            output["factor_contrasts"][axis][name] = estimate(differences)

    output["finite_specimen_response_differences"] = {}
    for geometry in GEOMETRIES:
        output["finite_specimen_response_differences"][geometry] = {}
        for axis_index, axis in enumerate(("x", "y")):
            differences = [
                alumina_block["delta_w68_mrad"][geometry][axis]
                - alsi_block["delta_w68_mrad"][geometry][axis]
                for alsi_block, alumina_block in zip(alsi_blocks, alumina_blocks)
            ]
            output["finite_specimen_response_differences"][geometry][axis] = estimate(
                differences
            )
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-root", type=Path, required=True)
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if len(args.seeds) < 3 or len(set(args.seeds)) != len(args.seeds):
        raise SystemExit("Supply at least three unique independent seed groups")
    materials = ("alsi10mg", "alumina")
    results = {
        material: analyse_material(args.results_root, material, args.seeds)
        for material in materials
    }
    output = {
        "schema": "gyroid-material-mcs-pilot-1.0",
        "purpose": "independent-block hit-only Geant4 comparison of nominal AlSi10Mg and effective porous alumina models",
        "beam_and_detector_model": {
            **EXPECTED_RUN,
            "electron_momentum_GeV_c": 3.2,
            "analysis_window_mm": {"x": [-8, 8], "y": [-4, 4]},
            "reconstruction_inputs": ["event", "plane", "x_mm", "y_mm"],
            "track_count_definitions": {
                "complete_six_plane_events_before_window": (
                    "Recorded event IDs with hit rows on all six tracker planes, "
                    "before applying the incoming-intercept fiducial cut; event IDs "
                    "with no recorded tracker hits are absent from the CSV and are not counted."
                ),
                "complete_six_plane_tracks_in_window": (
                    "Subset of complete six-plane events whose reconstructed incoming "
                    "intercept satisfies |x0| <= 8 mm and |y0| <= 4 mm."
                ),
            },
            "primary_observable": "matched-empty-reference difference in whole-window central-68% projected angular half-widths",
            "uncertainty_unit": "independent Geant4 seed block",
            "beam_momentum_distribution": "fixed momentum (Gaussian RMS sigma = 0 GeV/c)",
        },
        "seed_groups": args.seeds,
        "results": results,
        "paired_material_model_differences": paired_material_differences(
            results["alsi10mg"], results["alumina"]
        ),
        "interpretation_limits": [
            "These are Geant4 model results, not physical beam measurements or detector acceptance validation.",
            "Only tracker hit columns event, plane, x_mm and y_mm are used; truth columns and target_path_mm are ignored.",
            "The AlSi10Mg model is a nominal 90.0 wt% Al, 9.7 wt% Si, 0.3 wt% Mg surrogate at 2.67 g/cm3; supplier chemistry and as-built density must replace it when known.",
            "The alumina model is an effective porous-wall approximation at 3.04 g/cm3, not a measured project coupon.",
            "The four CAD designs have slightly different solid fractions; contrasts describe these finite specimens and do not isolate a pure architecture effect.",
            "The five simulated seed groups estimate between-seed variability conditional on this Geant4 setup; they do not include print variability or facility systematics.",
            "The primary architecture contrast is exploratory. Pitch and interaction are secondary.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for material in materials:
        print(f"\n{material} | X0={results[material]['geant4_material_radiation_length_mm']:.4f} mm")
        for axis in ("x", "y"):
            summary = results[material]["contrasts"][axis]["architecture_sheet_minus_network_mrad"]
            print(
                f"  architecture {axis}: {summary['mean_mrad']:+.6f} mrad "
                f"(95% t CI {summary['ci95_student_t_mrad'][0]:+.6f}, "
                f"{summary['ci95_student_t_mrad'][1]:+.6f}); n={summary['n_independent_blocks']}"
            )


if __name__ == "__main__":
    main()
