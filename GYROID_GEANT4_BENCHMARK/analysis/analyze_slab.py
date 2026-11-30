#!/usr/bin/env python3
"""Reconstruct target-minus-empty scattering from simulated plane hit positions.

Only x_mm/y_mm and the known plane z coordinates enter the angle fit.
truth_* columns are deliberately ignored by this analysis.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, Tuple

import numpy as np

PLANE_Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0], dtype=float)
UPSTREAM = np.array([0, 1, 2])
DOWNSTREAM = np.array([3, 4, 5])


def read_hits(path: Path) -> Dict[int, dict]:
    events: Dict[int, dict] = defaultdict(dict)
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: missing required columns {sorted(required)}")
        for row in reader:
            event = int(row["event"])
            plane = int(row["plane"])
            if not 0 <= plane < 6:
                continue
            if plane in events[event]:
                # Keep first valid crossing; duplicated plane hits are flagged in metadata.
                continue
            events[event][plane] = (float(row["x_mm"]), float(row["y_mm"]))
    return events


def fit_slope(z: np.ndarray, values: np.ndarray) -> float:
    z0 = z - z.mean()
    return float(np.dot(z0, values - values.mean()) / np.dot(z0, z0))


def reconstruct(events: Dict[int, dict], footprint_half_width_mm: float = 8.0) -> Tuple[np.ndarray, dict]:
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
        # Extrapolate the incoming track to the target centre. The 16 x 16 mm
        # slab only scatters tracks whose incident intercept is within this box.
        x_at_target = float(np.mean(x[UPSTREAM]) - tx_up*np.mean(PLANE_Z_MM[UPSTREAM]))
        y_at_target = float(np.mean(y[UPSTREAM]) - ty_up*np.mean(PLANE_Z_MM[UPSTREAM]))
        if abs(x_at_target) > footprint_half_width_mm or abs(y_at_target) > footprint_half_width_mm:
            continue
        n_inside_footprint += 1
        tx_down = fit_slope(PLANE_Z_MM[DOWNSTREAM], x[DOWNSTREAM])
        ty_down = fit_slope(PLANE_Z_MM[DOWNSTREAM], y[DOWNSTREAM])
        # Slopes are dimensionless (mm/mm); convert rad to mrad.
        angles.append(((tx_down - tx_up) * 1000.0,
                       (ty_down - ty_up) * 1000.0))
    array = np.asarray(angles, dtype=float).reshape((-1, 2))
    meta = {"generated_events": len(events), "complete_six_plane_tracks": n_complete,
            "tracks_inside_target_footprint": n_inside_footprint,
            "target_footprint_half_width_mm": footprint_half_width_mm}
    return array, meta


def summarize_angles(angles: np.ndarray) -> dict:
    if len(angles) < 2:
        raise ValueError("Need at least two complete six-plane tracks")
    x = angles[:, 0]
    y = angles[:, 1]
    radial = np.hypot(x, y)
    return {
        "n_tracks": int(len(angles)),
        "mean_delta_theta_x_mrad": float(np.mean(x)),
        "mean_delta_theta_y_mrad": float(np.mean(y)),
        "sigma_delta_theta_x_mrad": float(np.std(x, ddof=1)),
        "sigma_delta_theta_y_mrad": float(np.std(y, ddof=1)),
        "radial_rms_mrad": float(np.sqrt(np.mean(radial**2))),
        "radial_q68_mrad": float(np.quantile(radial, 0.68)),
        "radial_q95_mrad": float(np.quantile(radial, 0.95)),
    }


def analyze(target_path: Path, empty_path: Path, momentum_gev: float,
            pla_x0_mm: float, footprint_half_width_mm: float = 8.0) -> dict:
    target_events = read_hits(target_path)
    empty_events = read_hits(empty_path)
    target_angles, target_meta = reconstruct(target_events, footprint_half_width_mm)
    empty_angles, empty_meta = reconstruct(empty_events, footprint_half_width_mm)
    target_summary = summarize_angles(target_angles)
    empty_summary = summarize_angles(empty_angles)

    target_var = np.var(target_angles, axis=0, ddof=1)
    empty_var = np.var(empty_angles, axis=0, ddof=1)
    excess_var = np.maximum(target_var - empty_var, 0.0)
    excess_sigma = np.sqrt(excess_var)
    x_over_x0 = 8.0 / pla_x0_mm
    p_mev = momentum_gev * 1000.0
    theta0_mrad = (13.6 / p_mev * math.sqrt(x_over_x0)
                   * (1.0 + 0.038 * math.log(x_over_x0)) * 1000.0)

    return {
        "inputs": {"target_csv": str(target_path), "empty_csv": str(empty_path),
                   "beam_momentum_GeV_c": momentum_gev,
                   "slab_thickness_mm": 8.0,
                   "assumed_PLA_radiation_length_mm": pla_x0_mm,
                   "target_footprint_half_width_mm": footprint_half_width_mm,
                   "note": "PLA X0 is a provisional estimate; update from Geant4 material output / measured filament."},
        "target": {**target_meta, **target_summary},
        "empty": {**empty_meta, **empty_summary},
        "target_minus_empty": {
            "excess_sigma_x_mrad_quadrature": float(excess_sigma[0]),
            "excess_sigma_y_mrad_quadrature": float(excess_sigma[1]),
            "highland_projected_theta0_mrad_reference": float(theta0_mrad),
        },
        "interpretation": [
            "Angles are reconstructed from smeared x/y hit positions on the six planes.",
            "Both target and empty samples are restricted to tracks extrapolating into the 16 x 16 mm target footprint.",
            "truth_tx_mrad, truth_ty_mrad and truth_kinetic_GeV columns are not used.",
            "Quadrature subtraction is descriptive and is clipped at zero for negative finite-sample excess variance.",
            "This is a slab reference benchmark, not a gyroid result or a detector validation."
        ]
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--empty", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--momentum-gev", type=float, default=2.5)
    parser.add_argument("--pla-x0-mm", type=float, default=315.4)
    parser.add_argument("--footprint-half-width-mm", type=float, default=8.0)
    args = parser.parse_args()
    report = analyze(args.target, args.empty, args.momentum_gev, args.pla_x0_mm,
                     args.footprint_half_width_mm)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
