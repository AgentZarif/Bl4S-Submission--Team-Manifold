#!/usr/bin/env python3
"""Training-only Geant4 truth-path mechanism diagnostic.

This is deliberately separate from detector-only classification. It reads
Geant4's target_path_mm truth field only to describe the simulated material-path
distribution; that field is never used as a classifier input or proposed
detector observable. The script reads the five training seed groups only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
SEEDS = (202612301, 202612302, 202612303, 202612304, 202612305)
Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
HALF_X_MM = 8.0
HALF_Y_MM = 4.0


def slope(z: np.ndarray, values: np.ndarray) -> float:
    z0 = z - z.mean()
    return float(np.dot(z0, values - values.mean()) / np.dot(z0, z0))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def analyze_run(path: Path) -> dict[str, Any]:
    events: dict[int, dict[int, dict[str, str]]] = defaultdict(dict)
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        required = {"event", "plane", "x_mm", "y_mm", "target_path_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: missing columns {sorted(required)}")
        for row in reader:
            event = int(row["event"])
            plane = int(row["plane"])
            if 0 <= plane < 6:
                if plane in events[event]:
                    raise ValueError(f"{path}: duplicate event/plane {event}/{plane}")
                events[event][plane] = row

    paths: list[float] = []
    radial: list[float] = []
    for hits in events.values():
        if not all(plane in hits for plane in range(6)):
            continue
        x = np.asarray([float(hits[plane]["x_mm"]) for plane in range(6)])
        y = np.asarray([float(hits[plane]["y_mm"]) for plane in range(6)])
        tx_in = slope(Z_MM[:3], x[:3])
        ty_in = slope(Z_MM[:3], y[:3])
        x0 = float(x[:3].mean() - tx_in * Z_MM[:3].mean())
        y0 = float(y[:3].mean() - ty_in * Z_MM[:3].mean())
        if abs(x0) > HALF_X_MM or abs(y0) > HALF_Y_MM:
            continue

        tx_out = slope(Z_MM[3:], x[3:])
        ty_out = slope(Z_MM[3:], y[3:])
        dtheta_x = (tx_out - tx_in) * 1000.0
        dtheta_y = (ty_out - ty_in) * 1000.0
        paths.append(float(hits[5]["target_path_mm"]))
        radial.append(float(np.hypot(dtheta_x, dtheta_y)))

    path_values = np.asarray(paths, dtype=float)
    radial_values = np.asarray(radial, dtype=float)
    if path_values.size == 0:
        raise ValueError(f"{path}: no complete in-window tracks")

    return {
        "complete_tracks_in_fixed_window": int(path_values.size),
        "mean_target_path_mm": float(np.mean(path_values)),
        "median_target_path_mm": float(np.median(path_values)),
        "p16_target_path_mm": float(np.quantile(path_values, 0.16)),
        "p84_target_path_mm": float(np.quantile(path_values, 0.84)),
        "zero_path_fraction": float(np.mean(path_values == 0.0)),
        "nonzero_path_fraction": float(np.mean(path_values > 0.0)),
        "median_hit_reconstructed_radial_deflection_mrad": float(np.median(radial_values)),
        "pearson_path_vs_radial_deflection": (
            float(np.corrcoef(path_values, radial_values)[0, 1])
            if np.std(path_values) > 0 and np.std(radial_values) > 0
            else None
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.train_dir.is_dir():
        parser.error(f"training directory does not exist: {args.train_dir}")

    results: dict[str, Any] = {}
    hashes: dict[str, str] = {}
    for geometry in GEOMETRIES:
        results[geometry] = {}
        for seed in SEEDS:
            path = (
                args.train_dir
                / "targets"
                / geometry
                / f"seed-{seed}"
                / "hits_target.csv"
            )
            results[geometry][str(seed)] = analyze_run(path)
            hashes[str(path.relative_to(args.train_dir))] = sha256_file(path)

    aggregate = {}
    for geometry in GEOMETRIES:
        rows = [results[geometry][str(seed)] for seed in SEEDS]
        aggregate[geometry] = {
            key: float(np.mean([row[key] for row in rows]))
            for key in (
                "complete_tracks_in_fixed_window",
                "mean_target_path_mm",
                "median_target_path_mm",
                "p16_target_path_mm",
                "p84_target_path_mm",
                "zero_path_fraction",
                "nonzero_path_fraction",
                "median_hit_reconstructed_radial_deflection_mrad",
            )
        }
        correlations = [
            row["pearson_path_vs_radial_deflection"]
            for row in rows
            if row["pearson_path_vs_radial_deflection"] is not None
        ]
        aggregate[geometry]["mean_seed_correlation_path_vs_radial_deflection"] = (
            float(np.mean(correlations)) if correlations else None
        )

    result = {
        "schema": "stageB-training-truth-path-mechanism-1.0",
        "evidence_layer": "Geant4 transport truth diagnostic; not a detector observable",
        "training_seeds": list(SEEDS),
        "validation_bank_loaded": False,
        "sealed_final_test_data_loaded": False,
        "classifier_input": False,
        "path_field": "target_path_mm at downstream tracker plane 5",
        "track_selection": "complete six-plane tracks whose reconstructed incident intercept lies in the fixed 16x8 mm2 window",
        "hit_observable": "radial deflection reconstructed only from six-plane x/y hits",
        "per_run": results,
        "mean_across_training_seeds": aggregate,
        "input_sha256": hashes,
        "limitations": [
            "target_path_mm is Geant4 truth and cannot be measured directly by the telescope.",
            "The path field is used only for a separate mechanism diagnostic, never as a classifier input.",
            "These are idealized Geant4 runs, not physical coupon measurements.",
            "A path distribution difference does not prove the measured detector response can identify architecture.",
            "The five independent Monte Carlo seed groups are a small development sample.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    for geometry, summary in aggregate.items():
        print(
            f"{geometry}: mean path={summary['mean_target_path_mm']:.4f} mm, "
            f"zero-path fraction={summary['zero_path_fraction']:.4%}, "
            f"median radial deflection={summary['median_hit_reconstructed_radial_deflection_mrad']:.4f} mrad"
        )
    print(f"Hashed {len(hashes)} target hit CSVs. No validation or final-test data loaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
