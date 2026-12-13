#!/usr/bin/env python3
"""Training-only track-count precision curve for the Stage-B architecture contrast.

This resamples detector-hit-reconstructed tracks from the five training seed
groups only. It estimates finite-track sampling noise conditional on the
existing Geant4 samples; it does not estimate physical run-to-run systematics.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from evaluate_stageB_fixed_window import GEOMETRIES, load_tracks

DEFAULT_SEEDS = (202612301, 202612302, 202612303, 202612304, 202612305)
DEFAULT_COUNTS = (1000, 2000, 4000, 6000, 10000, 14000, 18000)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def central68_widths(deflections: np.ndarray) -> np.ndarray:
    """Return x/y central-68% half-widths for arrays with shape (..., tracks, 2)."""
    quantiles = np.quantile(deflections, [0.84, 0.16], axis=-2)
    return (quantiles[0] - quantiles[1]) / 2.0


def bootstrap_architecture_contrast(
    samples: dict[str, np.ndarray],
    *,
    n_tracks: int,
    replicates: int,
    rng: np.random.Generator,
) -> dict[str, Any]:
    widths = {}
    for geometry in GEOMETRIES:
        deflections = samples[geometry][:, 2:4]
        if n_tracks > len(deflections):
            raise ValueError(
                f"{geometry}: requested {n_tracks} tracks but only {len(deflections)} are available"
            )
        indices = rng.integers(0, len(deflections), size=(replicates, n_tracks))
        widths[geometry] = central68_widths(deflections[indices])

    contrast = (
        widths["sheet4"]
        + widths["sheet8"]
        - widths["network4"]
        - widths["network8"]
    ) / 2.0
    return {
        "n_tracks_per_coupon_run": int(n_tracks),
        "mean_x_mrad": float(np.mean(contrast[:, 0])),
        "mean_y_mrad": float(np.mean(contrast[:, 1])),
        "sampling_sd_x_mrad": float(np.std(contrast[:, 0], ddof=1)),
        "sampling_sd_y_mrad": float(np.std(contrast[:, 1], ddof=1)),
        "replicates": int(replicates),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--training-seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--track-counts", type=int, nargs="+", default=list(DEFAULT_COUNTS))
    parser.add_argument("--replicates", type=int, default=200)
    parser.add_argument("--bootstrap-seed", type=int, default=202612132)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    seeds = sorted(set(args.training_seeds))
    counts = sorted(set(args.track_counts))
    if len(seeds) < 3:
        parser.error("at least three distinct training seed groups are required")
    if any(value < 100 for value in counts):
        parser.error("each track count must be at least 100")
    if args.replicates < 100:
        parser.error("at least 100 resampling replicates are required")
    if not args.train_dir.is_dir():
        parser.error(f"training directory does not exist: {args.train_dir}")

    bank: dict[int, dict[str, np.ndarray]] = {}
    input_tracks: dict[str, int] = {}
    input_sha256: dict[str, str] = {}
    for seed in seeds:
        bank[seed] = {}
        for geometry in GEOMETRIES:
            path = (
                args.train_dir
                / "targets"
                / geometry
                / f"seed-{seed}"
                / "hits_target.csv"
            )
            tracks, _ = load_tracks(path)
            bank[seed][geometry] = tracks
            input_tracks[f"{seed}:{geometry}"] = int(len(tracks))
            input_sha256[str(path.relative_to(args.train_dir))] = sha256_file(path)

    observed_contrasts = []
    for seed in seeds:
        width = {
            geometry: central68_widths(bank[seed][geometry][:, 2:4])
            for geometry in GEOMETRIES
        }
        contrast = (
            width["sheet4"]
            + width["sheet8"]
            - width["network4"]
            - width["network8"]
        ) / 2.0
        observed_contrasts.append(
            {
                "seed": seed,
                "x_mrad": float(contrast[0]),
                "y_mrad": float(contrast[1]),
            }
        )

    rng = np.random.default_rng(args.bootstrap_seed)
    result_by_count: dict[str, Any] = {}
    for n_tracks in counts:
        per_seed = [
            {
                "seed": seed,
                **bootstrap_architecture_contrast(
                    bank[seed],
                    n_tracks=n_tracks,
                    replicates=args.replicates,
                    rng=rng,
                ),
            }
            for seed in seeds
        ]
        result_by_count[str(n_tracks)] = {
            "per_seed": per_seed,
            "mean_sampling_sd_x_mrad": float(
                np.mean([row["sampling_sd_x_mrad"] for row in per_seed])
            ),
            "mean_sampling_sd_y_mrad": float(
                np.mean([row["sampling_sd_y_mrad"] for row in per_seed])
            ),
            "mean_bootstrap_effect_x_mrad": float(
                np.mean([row["mean_x_mrad"] for row in per_seed])
            ),
            "mean_bootstrap_effect_y_mrad": float(
                np.mean([row["mean_y_mrad"] for row in per_seed])
            ),
        }

    effects_x = np.asarray([row["x_mrad"] for row in observed_contrasts])
    effects_y = np.asarray([row["y_mrad"] for row in observed_contrasts])
    result = {
        "schema": "stageB-training-event-budget-curve-1.0",
        "evidence_layer": "Geant4 detector-hit-derived training data",
        "training_seeds": seeds,
        "validation_bank_loaded": False,
        "sealed_final_test_data_loaded": False,
        "input_columns_used": ["event", "plane", "x_mm", "y_mm"],
        "empty_reference_loaded": False,
        "empty_reference_note": "The common within-block empty width cancels algebraically from the balanced sheet-minus-network architecture contrast when the same block baseline is applied to all four coupon runs.",
        "n_tracks_by_seed_and_geometry": input_tracks,
        "input_sha256": input_sha256,
        "track_counts_tested": counts,
        "replicates_per_seed_per_track_count": int(args.replicates),
        "sampling_method": (
            "Accepted hit-reconstructed tracks resampled with replacement within each "
            "training run; each of four coupon runs uses the same requested track count."
        ),
        "architecture_contrast": (
            "[(sheet4 + sheet8) - (network4 + network8)] / 2, calculated separately for x and y."
        ),
        "observed_full_sample_seed_effects": observed_contrasts,
        "observed_seed_effect_summary": {
            "mean_x_mrad": float(np.mean(effects_x)),
            "seed_sd_x_mrad": float(np.std(effects_x, ddof=1)),
            "mean_y_mrad": float(np.mean(effects_y)),
            "seed_sd_y_mrad": float(np.std(effects_y, ddof=1)),
        },
        "track_sampling_precision_curve": result_by_count,
        "interpretation_limits": [
            "This is finite-track Monte Carlo sampling precision conditional on the existing simulation model.",
            "It does not include facility beam drift, detector alignment/resolution uncertainty, readout effects, physical coupon variability, or material-density uncertainty.",
            "The five training seed groups are a small Monte Carlo sample.",
            "The training-bank architecture effect is exploratory and was selected after inspecting this development bank.",
            "Track bootstrap assumes accepted tracks are exchangeable within each run.",
            "Track counts are accepted six-plane tracks, not incident primaries or a guaranteed physical beam rate.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    for count, item in result_by_count.items():
        print(
            f"{count} accepted tracks/coupon: "
            f"sampling SD x={item['mean_sampling_sd_x_mrad']:.5f} mrad, "
            f"y={item['mean_sampling_sd_y_mrad']:.5f} mrad; "
            f"effect x/y={item['mean_bootstrap_effect_x_mrad']:.5f}/"
            f"{item['mean_bootstrap_effect_y_mrad']:.5f} mrad"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
