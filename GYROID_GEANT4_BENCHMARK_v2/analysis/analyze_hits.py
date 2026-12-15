#!/usr/bin/env python3
"""Hit-only reconstruction and diagnostics for slab / gyroid Geant4 runs.

Only event, plane, x_mm and y_mm are used to reconstruct scattering angles.
The optional target_path_mm column is retained as a separate Geant4 geometry diagnostic for any target material.
Truth columns are never read by this analysis.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Dict, Tuple
import numpy as np

PLANE_Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0], dtype=float)
UPSTREAM = np.array([0, 1, 2])
DOWNSTREAM = np.array([3, 4, 5])


def read_hits(path: Path) -> tuple[Dict[int, dict], dict, dict]:
    events: Dict[int, dict] = defaultdict(dict)
    path_lengths: Dict[int, float] = {}
    rows = 0
    duplicates = 0
    invalid_planes = 0
    target_path_column = False
    path_value_inconsistency_events = set()
    max_path_value_spread_mm = 0.0
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: missing required columns {sorted(required)}")
        target_path_column = "target_path_mm" in (reader.fieldnames or [])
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
            if target_path_column and plane >= 3:
                value = float(row["target_path_mm"] or 0.0)
                if not math.isfinite(value) or value < -1.0e-9:
                    raise ValueError(f"{path}: invalid target_path_mm={value} for event {event}")
                value = max(0.0, value)
                if event in path_lengths:
                    spread = abs(path_lengths[event] - value)
                    max_path_value_spread_mm = max(max_path_value_spread_mm, spread)
                    if spread > 1.0e-6:
                        path_value_inconsistency_events.add(event)
                else:
                    # Zero is a physical result: a ray can pass entirely through
                    # the gyroid's void without entering PLA. Do not discard it.
                    path_lengths[event] = value
    if not events:
        raise ValueError(f"{path}: no valid hit records")
    audit = {
        "csv_rows": rows,
        "events_with_any_hit": len(events),
        "duplicate_plane_rows": duplicates,
        "out_of_range_plane_rows": invalid_planes,
        "has_target_path_column": target_path_column,
        "events_with_downstream_path_record": len(path_lengths),
        "path_value_inconsistency_events": len(path_value_inconsistency_events),
        "max_downstream_path_plane_spread_mm": max_path_value_spread_mm,
    }
    return events, path_lengths, audit


def fit_slope(z: np.ndarray, values: np.ndarray) -> float:
    z0 = z - z.mean()
    return float(np.dot(z0, values - values.mean()) / np.dot(z0, z0))


def reconstruct(events: Dict[int, dict], footprint_half_width_mm: float = 8.0,
                generated_events: int | None = None) -> Tuple[np.ndarray, dict]:
    angles = []
    n_complete = 0
    n_inside_footprint = 0
    for planes in events.values():
        if not all(i in planes for i in range(6)):
            continue
        n_complete += 1
        x = np.array([planes[i][0] for i in range(6)], dtype=float)
        y = np.array([planes[i][1] for i in range(6)], dtype=float)
        tx_up = fit_slope(PLANE_Z_MM[UPSTREAM], x[UPSTREAM])
        ty_up = fit_slope(PLANE_Z_MM[UPSTREAM], y[UPSTREAM])
        x_at_target = float(np.mean(x[UPSTREAM]) - tx_up*np.mean(PLANE_Z_MM[UPSTREAM]))
        y_at_target = float(np.mean(y[UPSTREAM]) - ty_up*np.mean(PLANE_Z_MM[UPSTREAM]))
        if abs(x_at_target) > footprint_half_width_mm or abs(y_at_target) > footprint_half_width_mm:
            continue
        n_inside_footprint += 1
        tx_down = fit_slope(PLANE_Z_MM[DOWNSTREAM], x[DOWNSTREAM])
        ty_down = fit_slope(PLANE_Z_MM[DOWNSTREAM], y[DOWNSTREAM])
        angles.append(((tx_down-tx_up)*1000.0, (ty_down-ty_up)*1000.0))
    array = np.asarray(angles, dtype=float).reshape((-1,2))
    if generated_events is None:
        # Event IDs are generated sequentially from zero in this benchmark.
        generated_events = max(events.keys()) + 1
        generated_count_basis = (
            "lower-bound inference from max(event_id)+1; assumes sequential zero-based IDs "
            "and cannot detect zero-hit events after the last recorded event; pass the explicit run count"
        )
    else:
        generated_count_basis = "explicit command-line run count"
    if generated_events < len(events):
        raise ValueError("generated_events cannot be smaller than events_with_any_hit")
    meta = {
        "generated_events": int(generated_events),
        "generated_count_basis": generated_count_basis,
        "events_with_any_hit": len(events),
        "zero_hit_events": int(generated_events-len(events)),
        "complete_six_plane_tracks": n_complete,
        "incomplete_events_with_some_hits": int(len(events)-n_complete),
        "tracks_inside_target_footprint": n_inside_footprint,
        "complete_track_fraction_of_generated": float(n_complete/generated_events) if generated_events else 0.0,
        "footprint_acceptance_of_complete": float(n_inside_footprint/n_complete) if n_complete else 0.0,
        "target_footprint_half_width_mm": footprint_half_width_mm,
    }
    return array, meta


def central68_halfwidth(values: np.ndarray) -> float:
    return float((np.quantile(values, 0.84)-np.quantile(values, 0.16))/2.0)


def summarize_angles(angles: np.ndarray) -> dict:
    if len(angles) < 2:
        raise ValueError("Need at least two complete six-plane tracks")
    x = angles[:,0]
    y = angles[:,1]
    radial = np.hypot(x,y)
    return {
        "n_tracks": int(len(angles)),
        "mean_delta_theta_x_mrad": float(np.mean(x)),
        "mean_delta_theta_y_mrad": float(np.mean(y)),
        "sigma_delta_theta_x_mrad": float(np.std(x,ddof=1)),
        "sigma_delta_theta_y_mrad": float(np.std(y,ddof=1)),
        "central68_halfwidth_x_mrad": central68_halfwidth(x),
        "central68_halfwidth_y_mrad": central68_halfwidth(y),
        "abs_theta_x_q95_mrad": float(np.quantile(np.abs(x),0.95)),
        "abs_theta_x_q99_mrad": float(np.quantile(np.abs(x),0.99)),
        "abs_theta_y_q95_mrad": float(np.quantile(np.abs(y),0.95)),
        "abs_theta_y_q99_mrad": float(np.quantile(np.abs(y),0.99)),
        "radial_rms_mrad": float(np.sqrt(np.mean(radial**2))),
        "radial_q90_mrad": float(np.quantile(radial,0.90)),
        "radial_q95_mrad": float(np.quantile(radial,0.95)),
        "radial_q99_mrad": float(np.quantile(radial,0.99)),
        "radial_q995_mrad": float(np.quantile(radial,0.995)),
        "fraction_radial_gt_1mrad": float(np.mean(radial>1.0)),
        "fraction_radial_gt_2mrad": float(np.mean(radial>2.0)),
        "fraction_radial_gt_4mrad": float(np.mean(radial>4.0)),
    }


def path_summary(paths: dict[int,float]) -> dict | None:
    if not paths:
        return None
    v = np.asarray(list(paths.values()),dtype=float)
    zero = v <= 1.0e-9
    material = v[~zero]
    return {
        "n_observed_downstream_tracks": int(len(v)),
        "n_tracks_with_path_diagnostic": int(len(v)),
        "n_zero_material_path_tracks": int(np.sum(zero)),
        "zero_material_path_fraction": float(np.mean(zero)),
        "n_nonzero_material_path_tracks": int(len(material)),
        "mean_mm_all_tracks_including_zero": float(np.mean(v)),
        "median_mm_all_tracks_including_zero": float(np.median(v)),
        # Backward-compatible aliases; both include zero-material trajectories.
        "mean_mm": float(np.mean(v)),
        "median_mm": float(np.median(v)),
        "q05_mm_all_tracks_including_zero": float(np.quantile(v,0.05)),
        "q95_mm_all_tracks_including_zero": float(np.quantile(v,0.95)),
        "mean_mm_conditional_on_material_path": float(np.mean(material)) if len(material) else 0.0,
        "median_mm_conditional_on_material_path": float(np.median(material)) if len(material) else 0.0,
        "max_mm": float(np.max(v)),
        "note": "Primary-track step length inside the PLA target; zero-length trajectories are retained because they pass entirely through void. This is a Geant4 geometry diagnostic, not an experimentally observed path-length measurement and not used in hit-angle reconstruction.",
    }


def analyze(target_path: Path, empty_path: Path, footprint_half_width_mm: float = 8.0,
            target_generated_events: int | None = None,
            empty_generated_events: int | None = None,
            highland_thickness_mm: float | None = None,
            pla_x0_mm: float | None = None,
            beam_momentum_gev_c: float = 2.5) -> dict:
    target_events, target_paths, target_audit = read_hits(target_path)
    empty_events, empty_paths, empty_audit = read_hits(empty_path)
    target_angles, target_meta = reconstruct(target_events, footprint_half_width_mm,
                                             target_generated_events)
    empty_angles, empty_meta = reconstruct(empty_events, footprint_half_width_mm,
                                            empty_generated_events)
    target_summary = summarize_angles(target_angles)
    empty_summary = summarize_angles(empty_angles)
    target_var = np.var(target_angles,axis=0,ddof=1)
    empty_var = np.var(empty_angles,axis=0,ddof=1)
    excess_sigma = np.sqrt(np.maximum(target_var-empty_var,0.0))
    target_widths = np.array([central68_halfwidth(target_angles[:,i]) for i in range(2)])
    empty_widths = np.array([central68_halfwidth(empty_angles[:,i]) for i in range(2)])
    robust_excess = np.sqrt(np.maximum(target_widths**2-empty_widths**2,0.0))

    target_minus_empty = {
        "excess_sigma_x_mrad_quadrature": float(excess_sigma[0]),
        "excess_sigma_y_mrad_quadrature": float(excess_sigma[1]),
        "descriptive_central68_width_difference_x_mrad_quadrature": float(robust_excess[0]),
        "descriptive_central68_width_difference_y_mrad_quadrature": float(robust_excess[1]),
        "central68_quadrature_subtraction_warning": "Descriptive only; quantile widths do not generally deconvolve in quadrature for non-Gaussian distributions.",
    }
    if highland_thickness_mm is not None and pla_x0_mm is not None:
        if highland_thickness_mm <= 0 or pla_x0_mm <= 0:
            raise ValueError("Highland thickness and X0 must be positive")
        x_over_x0 = highland_thickness_mm/pla_x0_mm
        if beam_momentum_gev_c <= 0:
            raise ValueError("Beam momentum must be positive")
        p_mev = beam_momentum_gev_c * 1000.0
        theta0 = (13.6/p_mev*math.sqrt(x_over_x0)
                  *(1.0+0.038*math.log(x_over_x0))*1000.0)
        target_minus_empty["highland_projected_theta0_mrad_reference"] = float(theta0)
        target_minus_empty["highland_inputs"] = {
            "thickness_mm": highland_thickness_mm,
            "pla_radiation_length_mm": pla_x0_mm,
            "beam_momentum_GeV_c_assumed": beam_momentum_gev_c,
            "note": "Only a homogeneous-slab reference. Do not apply a single thickness to a gyroid without specifying the track path model.",
        }

    return {
        "inputs": {
            "target_csv": str(target_path), "empty_csv": str(empty_path),
            "target_footprint_half_width_mm": footprint_half_width_mm,
            "truth_columns_used_for_reconstruction": False,
        },
        "target": {**target_audit, **target_meta, **target_summary},
        "empty": {**empty_audit, **empty_meta, **empty_summary},
        "target_path_length": path_summary(target_paths),
        "empty_path_length": path_summary(empty_paths),
        "target_minus_empty": target_minus_empty,
        "interpretation": [
            "Angles are reconstructed from smeared x/y hit positions on all six planes.",
            "The truth_* columns are ignored by the reconstruction.",
            "Generated-event accounting uses the explicit CLI count when provided; otherwise it assumes sequential zero-based event IDs.",
            "The 16 x 16 mm target-footprint cut is based on the extrapolated upstream incident track.",
            "RMS is tail-sensitive; central-68% widths and explicit tail quantiles are reported separately.",
            "A central-quantile width quadrature subtraction is descriptive, not an exact deconvolution for non-Gaussian data.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--empty", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--footprint-half-width-mm", type=float, default=8.0)
    parser.add_argument("--target-generated-events", type=int, default=None)
    parser.add_argument("--empty-generated-events", type=int, default=None)
    parser.add_argument("--highland-thickness-mm", type=float, default=None)
    parser.add_argument("--pla-x0-mm", type=float, default=None)
    parser.add_argument("--beam-momentum-gev-c", type=float, default=2.5,
                        help="Momentum for optional Highland slab reference (GeV/c)")
    args = parser.parse_args()
    report = analyze(args.target,args.empty,args.footprint_half_width_mm,
                     args.target_generated_events,args.empty_generated_events,
                     args.highland_thickness_mm,args.pla_x0_mm,args.beam_momentum_gev_c)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
