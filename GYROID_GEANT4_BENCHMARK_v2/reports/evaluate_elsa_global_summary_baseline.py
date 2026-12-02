#!/usr/bin/env python3
"""Position-independent global-scattering baseline for an ELSA pilot ZIP.

This is a diagnostic baseline, not a pre-registered final classifier. It reads
only the six tracker-hit columns needed to reconstruct a track. It reduces each
sample to seven whole-window scattering summaries and classifies by the nearest
training-class centroid in a training-standardized Euclidean metric. Whole
seed groups are held out together.
"""
from __future__ import annotations
import argparse
import csv
import io
import json
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
SEEDS = {
    "2p9": (202612201, 202612202, 202612203),
    "3p2": (202612211, 202612212, 202612213),
}
Z_MM = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
FEATURES = (
    "median_dx",
    "median_dy",
    "central68_width_x",
    "central68_width_y",
    "mad_x",
    "mad_y",
    "median_radial",
)


def slope(z: np.ndarray, y: np.ndarray) -> float:
    z0 = z - z.mean()
    return float(np.dot(z0, y - y.mean()) / np.dot(z0, z0))


def reconstruct(archive: zipfile.ZipFile, name: str) -> np.ndarray:
    events: dict[int, dict[int, tuple[float, float]]] = defaultdict(dict)
    with io.TextIOWrapper(archive.open(name), encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            event, plane = int(row["event"]), int(row["plane"])
            if 0 <= plane < 6:
                events[event][plane] = (float(row["x_mm"]), float(row["y_mm"]))

    tracks = []
    for hits in events.values():
        if not all(i in hits for i in range(6)):
            continue
        x = np.array([hits[i][0] for i in range(6)])
        y = np.array([hits[i][1] for i in range(6)])
        tx_in, ty_in = slope(Z_MM[:3], x[:3]), slope(Z_MM[:3], y[:3])
        x0 = x[:3].mean() - tx_in * Z_MM[:3].mean()
        y0 = y[:3].mean() - ty_in * Z_MM[:3].mean()
        if abs(x0) > 8.0 or abs(y0) > 4.0:
            continue
        dtx = (slope(Z_MM[3:], x[3:]) - tx_in) * 1000.0
        dty = (slope(Z_MM[3:], y[3:]) - ty_in) * 1000.0
        tracks.append((dtx, dty))
    if not tracks:
        raise ValueError(f"No reconstructed tracks inside fixed window: {name}")
    return np.asarray(tracks, dtype=float)


def summarize(tracks: np.ndarray) -> np.ndarray:
    dx, dy = tracks[:, 0], tracks[:, 1]
    radial = np.hypot(dx, dy)
    return np.array([
        np.median(dx),
        np.median(dy),
        (np.quantile(dx, 0.84) - np.quantile(dx, 0.16)) / 2.0,
        (np.quantile(dy, 0.84) - np.quantile(dy, 0.16)) / 2.0,
        1.4826 * np.median(np.abs(dx - np.median(dx))),
        1.4826 * np.median(np.abs(dy - np.median(dy))),
        np.median(radial),
    ])


def evaluate(values: dict, energy: str, representation: str) -> dict:
    seeds = SEEDS[energy]
    rows = []
    for held in seeds:
        training = [seed for seed in seeds if seed != held]
        training_matrix = np.stack([
            values[(energy, seed, geometry)][representation]
            for seed in training for geometry in GEOMETRIES
        ])
        scale = np.maximum(np.std(training_matrix, axis=0, ddof=1), 1.0e-6)
        templates = {
            geometry: np.mean(np.stack([
                values[(energy, seed, geometry)][representation]
                for seed in training
            ]), axis=0)
            for geometry in GEOMETRIES
        }
        for actual in GEOMETRIES:
            observed = values[(energy, held, actual)][representation]
            distances = {
                geometry: float(np.linalg.norm((observed - templates[geometry]) / scale))
                for geometry in GEOMETRIES
            }
            predicted = min(distances, key=distances.get)
            rows.append({
                "seed": held,
                "actual": actual,
                "predicted": predicted,
                "correct": predicted == actual,
                "distances": distances,
            })
    confusion = [[0 for _ in GEOMETRIES] for _ in GEOMETRIES]
    for row in rows:
        confusion[GEOMETRIES.index(row["actual"])][GEOMETRIES.index(row["predicted"])] += 1
    return {
        "correct": sum(int(row["correct"]) for row in rows),
        "total": len(rows),
        "accuracy": sum(int(row["correct"]) for row in rows) / len(rows),
        "confusion_matrix_actual_rows_predicted_columns": confusion,
        "predictions": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    values = {}
    with zipfile.ZipFile(args.artifact) as archive:
        for energy, seeds in SEEDS.items():
            for seed in seeds:
                empty = summarize(reconstruct(
                    archive, f"elsa/{energy}/empty/seed-{seed}/hits_empty.csv"
                ))
                for geometry in GEOMETRIES:
                    target = summarize(reconstruct(
                        archive,
                        f"elsa/{energy}/targets/{geometry}/seed-{seed}/hits_target.csv",
                    ))
                    values[(energy, seed, geometry)] = {
                        "target_only": target,
                        "target_minus_empty": target - empty,
                    }

    result = {
        "description": (
            "Position-independent whole-window seven-number scattering summaries; "
            "nearest training-class centroid in training-standardized Euclidean distance; "
            "leave-one-seed-group-out. Exploratory diagnostic, not a pre-registered classifier."
        ),
        "feature_order": list(FEATURES),
        "window_mm": {"x": [-8, 8], "y": [-4, 4]},
        "class_order": list(GEOMETRIES),
        "results": {
            energy: {
                representation: evaluate(values, energy, representation)
                for representation in ("target_only", "target_minus_empty")
            }
            for energy in SEEDS
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for energy, item in result["results"].items():
        print(energy, {
            key: value["correct"]
            for key, value in item.items()
        })


if __name__ == "__main__":
    main()
