"""Distance metrics used by the CAD-only view-design screening workflow."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt


def _validated_sample(values: npt.ArrayLike, name: str) -> npt.NDArray[np.float64]:
    sample = np.asarray(values, dtype=float)
    if sample.ndim != 1 or sample.size == 0:
        raise ValueError(f"{name} must be a non-empty one-dimensional sample")
    if not np.isfinite(sample).all():
        raise ValueError(f"{name} must contain only finite values")
    return sample


def empirical_wasserstein_1d(a: npt.ArrayLike, b: npt.ArrayLike) -> float:
    """Compute the empirical 1-Wasserstein distance for equal-size 1D samples.

    For equally weighted samples with equal counts, W1 is the mean absolute
    difference between their sorted observations. Requiring equal sample
    sizes avoids silently changing weights in common-ray geometry comparisons.
    """
    sample_a = _validated_sample(a, "a")
    sample_b = _validated_sample(b, "b")
    if sample_a.shape != sample_b.shape:
        raise ValueError("empirical Wasserstein inputs must have equal sample sizes")
    return float(np.mean(np.abs(np.sort(sample_a) - np.sort(sample_b))))


def pair_separation(a: dict, b: dict) -> dict:
    """Combine path-length and chord-count W1 distances after pooled-SD scaling."""
    required = {"path_mm", "chord_count"}
    if not required.issubset(a) or not required.issubset(b):
        raise ValueError("each geometry sample must contain path_mm and chord_count")

    path_w1 = empirical_wasserstein_1d(a["path_mm"], b["path_mm"])
    chord_w1 = empirical_wasserstein_1d(a["chord_count"], b["chord_count"])
    path_values = np.concatenate([
        _validated_sample(a["path_mm"], "a.path_mm"),
        _validated_sample(b["path_mm"], "b.path_mm"),
    ])
    chord_values = np.concatenate([
        _validated_sample(a["chord_count"], "a.chord_count"),
        _validated_sample(b["chord_count"], "b.chord_count"),
    ])
    path_scale = float(np.std(path_values, ddof=1)) if path_values.size > 1 else 0.0
    chord_scale = float(np.std(chord_values, ddof=1)) if chord_values.size > 1 else 0.0

    normalized_path = path_w1 / path_scale if path_scale > 1.0e-12 else 0.0
    normalized_chord = chord_w1 / chord_scale if chord_scale > 1.0e-12 else 0.0
    return {
        "path_wasserstein1_mm": path_w1,
        "chord_count_wasserstein1": chord_w1,
        "path_pooled_sd_mm": path_scale,
        "chord_pooled_sd": chord_scale,
        "normalized_path_distance": float(normalized_path),
        "normalized_chord_distance": float(normalized_chord),
        "combined_distance": float(np.hypot(normalized_path, normalized_chord)),
    }
