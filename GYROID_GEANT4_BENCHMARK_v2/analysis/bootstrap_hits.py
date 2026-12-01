#!/usr/bin/env python3
"""Percentile bootstrap for target/empty scattering-core and tail summaries.

Resamples complete, footprint-accepted reconstructed tracks independently in
target and empty samples. CIs quantify finite-sample uncertainty only; they do
not include model, detector, alignment, material or beam-systematic errors.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from analyze_hits import read_hits, reconstruct, central68_halfwidth, summarize_angles


def metrics(target: np.ndarray, empty: np.ndarray) -> dict[str, float]:
    tw = np.array([central68_halfwidth(target[:, i]) for i in range(2)])
    ew = np.array([central68_halfwidth(empty[:, i]) for i in range(2)])
    core = np.sqrt(np.maximum(tw**2 - ew**2, 0.0))
    tr = np.hypot(target[:, 0], target[:, 1])
    return {
        "target_central68_x_mrad": float(tw[0]),
        "target_central68_y_mrad": float(tw[1]),
        "empty_central68_x_mrad": float(ew[0]),
        "empty_central68_y_mrad": float(ew[1]),
        "descriptive_quad_core_x_mrad": float(core[0]),
        "descriptive_quad_core_y_mrad": float(core[1]),
        "target_radial_q95_mrad": float(np.quantile(tr, 0.95)),
        "target_radial_q99_mrad": float(np.quantile(tr, 0.99)),
        "target_radial_q995_mrad": float(np.quantile(tr, 0.995)),
        "target_radial_fraction_gt_1mrad": float(np.mean(tr > 1.0)),
        "target_radial_fraction_gt_2mrad": float(np.mean(tr > 2.0)),
        "target_radial_fraction_gt_4mrad": float(np.mean(tr > 4.0)),
    }


def percentile_ci(values: list[float]) -> list[float]:
    a = np.asarray(values, dtype=float)
    return [float(np.quantile(a, 0.025)), float(np.quantile(a, 0.975))]


def run(target_csv: Path, empty_csv: Path, target_generated: int,
        empty_generated: int, footprint_half_width_mm: float,
        n_boot: int, seed: int) -> dict:
    te, _, ta = read_hits(target_csv)
    ee, _, ea = read_hits(empty_csv)
    target, tm = reconstruct(te, footprint_half_width_mm, target_generated)
    empty, em = reconstruct(ee, footprint_half_width_mm, empty_generated)
    if len(target) < 100 or len(empty) < 100:
        raise ValueError("At least 100 accepted complete tracks are required in each sample")
    point = metrics(target, empty)
    rng = np.random.default_rng(seed)
    draws = {k: [] for k in point}
    for _ in range(n_boot):
        ti = rng.integers(0, len(target), size=len(target))
        ei = rng.integers(0, len(empty), size=len(empty))
        sample = metrics(target[ti], empty[ei])
        for key, value in sample.items():
            draws[key].append(value)
    ci = {key: percentile_ci(vals) for key, vals in draws.items()}
    return {
        "method": "independent percentile bootstrap over accepted complete tracks",
        "bootstrap_replicates": n_boot,
        "random_seed": seed,
        "target_csv_audit": ta,
        "empty_csv_audit": ea,
        "target_track_accounting": tm,
        "empty_track_accounting": em,
        "point_estimates": point,
        "bootstrap_95_percentile_intervals": ci,
        "uncertainty_scope": "Statistical sampling uncertainty only; excludes all systematic and model uncertainties.",
        "interpretation_warning": (
            "Quadrature subtraction of central-68% quantile widths is descriptive only, "
            "not an exact deconvolution for non-Gaussian distributions. Tail quantile CIs "
            "are unstable when the number of sampled tail events is small."
        ),
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--target", type=Path, required=True)
    p.add_argument("--empty", type=Path, required=True)
    p.add_argument("--target-generated-events", type=int, required=True)
    p.add_argument("--empty-generated-events", type=int, required=True)
    p.add_argument("--footprint-half-width-mm", type=float, default=8.0)
    p.add_argument("--bootstrap-replicates", type=int, default=1000)
    p.add_argument("--seed", type=int, default=20261130)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if a.bootstrap_replicates < 100:
        p.error("Use at least 100 bootstrap replicates")
    result = run(a.target, a.empty, a.target_generated_events,
                 a.empty_generated_events, a.footprint_half_width_mm,
                 a.bootstrap_replicates, a.seed)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
