#!/usr/bin/env python3
"""Hit-only global scattering summaries for the fixed gyroid pilot.

Only event, plane, x_mm and y_mm are read from the input CSVs. Truth columns
and target_path_mm are ignored entirely. All widths and tails are descriptive
detector observables; no analytic Highland subtraction is attempted.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
DEFAULT_SEEDS = (202612211, 202612212, 202612213)
CONFIG_KEYS = (
    "geant4_version_number", "em_option", "generated_events_requested",
    "momentum_GeV_c", "material_mode", "material_model",
    "material_density_g_cm3", "material_radiation_length_mm",
    "material_radiation_length_g_cm2", "beam_profile", "beam_sigma_x_mm",
    "beam_sigma_y_mm", "beam_divergence_x_mrad_rms",
    "beam_divergence_y_mrad_rms", "tracker_active_size_x_mm",
    "tracker_active_size_y_mm", "tracker_plane_z_mm",
    "tracker_plane_thickness_um", "hit_coordinate_smearing_um",
    "pla_model", "pla_density_g_cm3", "pla_radiation_length_mm",
)


PLANE_Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fit_slope(z: np.ndarray, values: np.ndarray) -> float:
    z0 = z - np.mean(z)
    denom = float(np.dot(z0, z0))
    if denom <= 0:
        raise ValueError("Cannot fit track slope with zero z variance")
    return float(np.dot(z0, values - np.mean(values)) / denom)


def reconstruct_hit_only(path: Path, footprint_half_width_mm: float = 8.0):
    """Return [x0, y0, Δθx, Δθy] from hits; never access truth/path CSV fields."""
    if footprint_half_width_mm <= 0:
        raise ValueError("footprint_half_width_mm must be positive")
    events: dict[int, dict[int, tuple[float, float]]] = defaultdict(dict)
    rows = 0
    duplicates = 0
    invalid_planes = 0

    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: missing hit columns {sorted(required)}")
        for row in reader:
            rows += 1
            event = int(row["event"])
            plane = int(row["plane"])
            if not 0 <= plane < 6:
                invalid_planes += 1
                continue
            if plane in events[event]:
                duplicates += 1
                continue
            events[event][plane] = (float(row["x_mm"]), float(row["y_mm"]))

    tracks = []
    complete = 0
    inside = 0
    for planes in events.values():
        if not all(index in planes for index in range(6)):
            continue
        complete += 1
        x = np.array([planes[index][0] for index in range(6)], dtype=float)
        y = np.array([planes[index][1] for index in range(6)], dtype=float)
        tx_up = fit_slope(PLANE_Z_MM[:3], x[:3])
        ty_up = fit_slope(PLANE_Z_MM[:3], y[:3])
        x0 = float(np.mean(x[:3]) - tx_up * np.mean(PLANE_Z_MM[:3]))
        y0 = float(np.mean(y[:3]) - ty_up * np.mean(PLANE_Z_MM[:3]))
        if abs(x0) > footprint_half_width_mm or abs(y0) > footprint_half_width_mm:
            continue
        inside += 1
        tx_down = fit_slope(PLANE_Z_MM[3:], x[3:])
        ty_down = fit_slope(PLANE_Z_MM[3:], y[3:])
        tracks.append((x0, y0, (tx_down - tx_up) * 1000.0,
                       (ty_down - ty_up) * 1000.0))

    result = np.asarray(tracks, dtype=float).reshape((-1, 4))
    audit = {
        "file": str(path),
        "sha256": sha256_file(path),
        "csv_rows": rows,
        "events_with_any_hit": len(events),
        "complete_six_plane_tracks": complete,
        "tracks_inside_footprint": inside,
        "duplicate_plane_rows_ignored": duplicates,
        "invalid_plane_rows_ignored": invalid_planes,
        "reconstruction_columns_used": ["event", "plane", "x_mm", "y_mm"],
        "target_path_and_truth_columns_read": False,
        "footprint_half_width_mm": float(footprint_half_width_mm),
    }
    return result, audit


def central68(values: np.ndarray) -> float:
    return float((np.quantile(values, 0.84) - np.quantile(values, 0.16)) / 2.0)


def summarize_angles(tracks: np.ndarray) -> dict:
    if tracks.ndim != 2 or tracks.shape[1] != 4 or len(tracks) < 2:
        raise ValueError("At least two [x0,y0,Δθx,Δθy] tracks are required")
    dx, dy = tracks[:, 2], tracks[:, 3]
    radial = np.hypot(dx, dy)
    return {
        "n_tracks": int(len(tracks)),
        "mean_delta_theta_x_mrad": float(np.mean(dx)),
        "mean_delta_theta_y_mrad": float(np.mean(dy)),
        "sd_delta_theta_x_mrad": float(np.std(dx, ddof=1)),
        "sd_delta_theta_y_mrad": float(np.std(dy, ddof=1)),
        "central68_halfwidth_x_mrad": central68(dx),
        "central68_halfwidth_y_mrad": central68(dy),
        "abs_delta_theta_x_q95_mrad": float(np.quantile(np.abs(dx), 0.95)),
        "abs_delta_theta_y_q95_mrad": float(np.quantile(np.abs(dy), 0.95)),
        "abs_delta_theta_x_q99_mrad": float(np.quantile(np.abs(dx), 0.99)),
        "abs_delta_theta_y_q99_mrad": float(np.quantile(np.abs(dy), 0.99)),
        "radial_rms_mrad": float(np.sqrt(np.mean(radial * radial))),
        "radial_q90_mrad": float(np.quantile(radial, 0.90)),
        "radial_q95_mrad": float(np.quantile(radial, 0.95)),
        "radial_q99_mrad": float(np.quantile(radial, 0.99)),
        "fraction_radial_gt_1mrad": float(np.mean(radial > 1.0)),
        "fraction_radial_gt_2mrad": float(np.mean(radial > 2.0)),
        "fraction_radial_gt_4mrad": float(np.mean(radial > 4.0)),
    }


def inspect_run_metadata(hits_root: Path, seeds: tuple[int, ...]) -> dict:
    """Validate one common Geant4 configuration and hash all metadata files."""
    records = []
    reference = None
    for seed in seeds:
        expected = [("empty", "empty")]
        expected.extend((geometry, geometry) for geometry in GEOMETRIES)
        for directory_name, expected_geometry in expected:
            if expected_geometry == "empty":
                run_dir = hits_root / "empty" / f"seed-{seed}"
            else:
                run_dir = hits_root / "targets" / directory_name / f"seed-{seed}"
            metadata_path = run_dir / "run_metadata.json"
            if not metadata_path.is_file():
                raise FileNotFoundError(f"Missing run metadata: {metadata_path}")
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            if int(metadata.get("seed", -1)) != int(seed):
                raise ValueError(f"{metadata_path}: seed does not match requested {seed}")
            if metadata.get("geometry") != expected_geometry:
                raise ValueError(
                    f"{metadata_path}: geometry {metadata.get('geometry')} does not match {expected_geometry}"
                )
            missing = [key for key in CONFIG_KEYS if key not in metadata]
            if missing:
                raise ValueError(f"{metadata_path}: missing configuration keys {missing}")
            signature = {key: metadata[key] for key in CONFIG_KEYS}
            if reference is None:
                reference = signature
            else:
                differences = [
                    key for key in CONFIG_KEYS if signature[key] != reference[key]
                ]
                if differences:
                    raise ValueError(
                        f"Inconsistent Geant4 configuration in {metadata_path}: {differences}"
                    )
            records.append({
                "file": str(metadata_path),
                "sha256": sha256_file(metadata_path),
                "seed": int(seed),
                "geometry": expected_geometry,
                "stl_path": metadata.get("stl_path"),
            })
    return {
        "configuration": reference,
        "all_runs_match_configuration": True,
        "metadata_file_count": len(records),
        "metadata_files": records,
    }


def summarize_pilot(hits_root: Path, seeds: tuple[int, ...], half_width: float):
    metadata_audit = inspect_run_metadata(hits_root, seeds)
    configuration = metadata_audit["configuration"]
    by_seed = {}
    file_audit = {}
    for seed in seeds:
        empty_path = hits_root / "empty" / f"seed-{seed}" / "hits_empty.csv"
        empty_tracks, empty_audit = reconstruct_hit_only(empty_path, half_width)
        empty_metrics = summarize_angles(empty_tracks)
        file_audit[f"{seed}:empty"] = empty_audit
        by_seed[str(seed)] = {"empty": {"audit": empty_audit, "metrics": empty_metrics},
                              "targets": {}}

        for geometry in GEOMETRIES:
            target_path = hits_root / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
            target_tracks, target_audit = reconstruct_hit_only(target_path, half_width)
            target_metrics = summarize_angles(target_tracks)
            file_audit[f"{seed}:{geometry}"] = target_audit
            by_seed[str(seed)]["targets"][geometry] = {
                "audit": target_audit,
                "metrics": target_metrics,
                "target_minus_empty": {
                    "delta_central68_x_mrad": (
                        target_metrics["central68_halfwidth_x_mrad"]
                        - empty_metrics["central68_halfwidth_x_mrad"]
                    ),
                    "delta_central68_y_mrad": (
                        target_metrics["central68_halfwidth_y_mrad"]
                        - empty_metrics["central68_halfwidth_y_mrad"]
                    ),
                    "delta_radial_rms_mrad": (
                        target_metrics["radial_rms_mrad"]
                        - empty_metrics["radial_rms_mrad"]
                    ),
                    "delta_radial_q90_mrad": (
                        target_metrics["radial_q90_mrad"]
                        - empty_metrics["radial_q90_mrad"]
                    ),
                    "delta_radial_q95_mrad": (
                        target_metrics["radial_q95_mrad"]
                        - empty_metrics["radial_q95_mrad"]
                    ),
                    "delta_fraction_radial_gt_2mrad": (
                        target_metrics["fraction_radial_gt_2mrad"]
                        - empty_metrics["fraction_radial_gt_2mrad"]
                    ),
                },
            }

    # Seed-group average and sample SD are descriptive; with three seeds they
    # are not treated as a formal population-level confidence interval.
    aggregate = {}
    summary_metrics = (
        "delta_central68_x_mrad", "delta_central68_y_mrad",
        "delta_radial_rms_mrad", "delta_radial_q90_mrad",
        "delta_radial_q95_mrad", "delta_fraction_radial_gt_2mrad",
    )
    for geometry in GEOMETRIES:
        aggregate[geometry] = {}
        for metric in summary_metrics:
            values = np.asarray([
                by_seed[str(seed)]["targets"][geometry]["target_minus_empty"][metric]
                for seed in seeds
            ], dtype=float)
            aggregate[geometry][metric] = {
                "seed_values": values.tolist(),
                "mean_across_seed_groups": float(np.mean(values)),
                "sample_sd_across_seed_groups": float(np.std(values, ddof=1)) if len(values) > 1 else 0.0,
            }

    return {
        "schema_version": "global-hit-only-angular-summary-1.0",
        "purpose": "Descriptive global angle-distribution comparison of the fixed four-geometry Geant4 pilot; not a classifier.",
        "purpose": (
            f"Hit-only global scattering summary for {float(configuration['momentum_GeV_c']):g} "
            f"GeV/c {configuration['beam_profile']} Geant4 EM Option {configuration['em_option']}."
        ),
        "input_configuration": {
            **configuration,
            "footprint_half_width_mm": float(half_width),
            "seeds": list(seeds),
        },
        "run_metadata_audit": metadata_audit,
        "reconstruction": {
            "source_columns_used": ["event", "plane", "x_mm", "y_mm"],
            "explicitly_excluded": ["target_path_mm", "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV"],
            "track_angle": "downstream three-plane fitted slope minus upstream three-plane fitted slope",
            "target_minus_empty": "raw descriptive differences of hit-only global metrics; no quadrature deconvolution",
        },
        "seed_results": by_seed,
        "across_seed_group_summary": aggregate,
        "input_file_audit": file_audit,
        "interpretation_limits": [
            "The inputs are Geant4 simulation, not real ELSA data.",
            "The four global angular summaries are descriptive and are not classifier performance.",
            "A small difference between global metrics does not imply that spatial maps contain no discriminating information.",
            "Three seed groups provide limited sampling of Monte Carlo variability; reported seed SD is descriptive only.",
            "No target_path_mm or truth fields are used to reconstruct or summarize the detector observables.",
            "The Stage-B independent four-class validation remains failed; this report does not change that gate.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hits-root", type=Path, required=True,
                        help="Pilot artifact root with empty/ and targets/ subdirectories")
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--footprint-half-width-mm", type=float, default=8.0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = summarize_pilot(args.hits_root, tuple(args.seeds), args.footprint_half_width_mm)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["across_seed_group_summary"], indent=2))


if __name__ == "__main__":
    main()
