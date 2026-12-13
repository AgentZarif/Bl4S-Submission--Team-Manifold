"""Blocked 2x2 architecture/pitch analysis of hit-only scattering widths.

The module compares network/sheet architecture and 4/8 mm pitch using
independent measurement blocks. Empty-reference subtraction is a matched
baseline contrast, not a deconvolution of intrinsic sample scattering.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.stats import t as student_t

from gyroidmcs.detector.reconstruction import TrackBatch

_GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
_BLOCK_KEYS = frozenset(("empty_pre", "empty_post", "targets"))


def scattering_width_summary(
    tracks: TrackBatch | npt.ArrayLike,
) -> dict[str, Any]:
    """Summarize whole-run projected scattering widths from hit-reconstructed tracks.

    Uses feature columns 4 and 5 (delta_theta_x_mrad and delta_theta_y_mrad).
    The central-68% half-width is [Q84 - Q16] / 2. No truth or CAD fields are
    accepted or consulted.
    """
    features = tracks.features if isinstance(tracks, TrackBatch) else tracks
    try:
        array = np.asarray(features, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("tracks must be a numeric array or TrackBatch") from exc
    if array.ndim != 2 or array.shape[1] != 6:
        raise ValueError("tracks must have shape (n, 6) in TrackBatch feature order")
    if len(array) < 2:
        raise ValueError("at least two complete tracks are required")
    if not np.isfinite(array).all():
        raise ValueError("track features must be finite")

    dx = array[:, 4]
    dy = array[:, 5]
    radial = np.hypot(dx, dy)

    qx16, qx84 = np.quantile(dx, [0.16, 0.84])
    qy16, qy84 = np.quantile(dy, [0.16, 0.84])
    med_x = float(np.median(dx))
    med_y = float(np.median(dy))

    return {
        "n_tracks": int(len(array)),
        "central68_halfwidth_x_mrad": float((qx84 - qx16) / 2.0),
        "central68_halfwidth_y_mrad": float((qy84 - qy16) / 2.0),
        "median_delta_theta_x_mrad": med_x,
        "median_delta_theta_y_mrad": med_y,
        "mad_scale_x_mrad": float(1.4826 * np.median(np.abs(dx - med_x))),
        "mad_scale_y_mrad": float(1.4826 * np.median(np.abs(dy - med_y))),
        "median_radial_mrad": float(np.median(radial)),
    }


def _summary_with_provenance(value: Any, context: str) -> dict[str, Any]:
    tracks = _validated_tracks(value, context)
    summary = scattering_width_summary(tracks)
    summary["reconstruction_audit"] = (
        dict(value.audit) if isinstance(value, TrackBatch) else None
    )
    return summary


def _validated_tracks(value: Any, context: str) -> np.ndarray:
    features = value.features if isinstance(value, TrackBatch) else value
    try:
        array = np.asarray(features, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{context} must be a numeric array or TrackBatch") from exc
    if array.ndim != 2 or array.shape[1] != 6:
        raise ValueError(f"{context} must have shape (n, 6)")
    if len(array) < 2:
        raise ValueError(f"{context} must contain at least two complete tracks")
    if not np.isfinite(array).all():
        raise ValueError(f"{context} contains non-finite track features")
    return array


def _mean_ci(values: list[float], confidence_level: float) -> dict[str, Any]:
    sample = np.asarray(values, dtype=float)
    n = int(sample.size)
    mean = float(np.mean(sample))
    sd = float(np.std(sample, ddof=1))
    sem = sd / float(np.sqrt(n))
    critical = float(student_t.ppf((1.0 + confidence_level) / 2.0, df=n - 1))
    return {
        "n_independent_blocks": n,
        "mean_mrad": mean,
        "sample_sd_mrad": sd,
        "standard_error_mrad": sem,
        "confidence_level": float(confidence_level),
        "t_interval_mrad": [float(mean - critical * sem), float(mean + critical * sem)],
    }


def analyze_architecture_pitch_blocks(
    blocks: Mapping[str, Mapping[str, Any]],
    *,
    confidence_level: float = 0.95,
) -> dict[str, Any]:
    """Analyse repeated 2x2 architecture/pitch blocks using hit-only track data.

    Every independent block contains empty_pre, empty_post and targets.
    The targets mapping contains network4, network8, sheet4 and sheet8. Values
    may be TrackBatch objects or numeric arrays with TrackBatch's six columns.

    A single block empty reference is the mean of the pre/post central-68
    widths. The same reference is subtracted from each target width. Balanced
    architecture and pitch contrasts therefore retain the matched baseline
    and its algebraic cancellation.

    Confidence intervals are Student-t intervals over independent blocks.
    Tracks within a run are not treated as independent experimental blocks.
    """
    if isinstance(confidence_level, (bool, np.bool_)) or not isinstance(
        confidence_level, (int, float, np.integer, np.floating)
    ):
        raise ValueError("confidence_level must be a finite number in (0, 1)")
    confidence = float(confidence_level)
    if not np.isfinite(confidence) or not 0.0 < confidence < 1.0:
        raise ValueError("confidence_level must be a finite number in (0, 1)")
    if not isinstance(blocks, Mapping) or len(blocks) < 2:
        raise ValueError("blocks must contain at least two independent measurement blocks")
    if any(not isinstance(key, str) or not key.strip() for key in blocks):
        raise ValueError("block identifiers must be non-empty strings")

    block_results: dict[str, Any] = {}
    contrast_values: dict[str, dict[str, list[float]]] = {
        name: {"x": [], "y": []}
        for name in ("architecture", "pitch", "architecture_by_pitch")
    }

    for block_id in sorted(blocks):
        block = blocks[block_id]
        if not isinstance(block, Mapping) or set(block) != _BLOCK_KEYS:
            raise ValueError(
                f"block {block_id!r} must contain exactly empty_pre, empty_post, and targets"
            )
        targets = block["targets"]
        if not isinstance(targets, Mapping) or set(targets) != set(_GEOMETRIES):
            raise ValueError(
                f"block {block_id!r} targets must contain exactly {list(_GEOMETRIES)}"
            )

        empty_pre = _summary_with_provenance(block["empty_pre"], f"{block_id}.empty_pre")
        empty_post = _summary_with_provenance(block["empty_post"], f"{block_id}.empty_post")
        empty_reference = {
            "x": (
                empty_pre["central68_halfwidth_x_mrad"]
                + empty_post["central68_halfwidth_x_mrad"]
            ) / 2.0,
            "y": (
                empty_pre["central68_halfwidth_y_mrad"]
                + empty_post["central68_halfwidth_y_mrad"]
            ) / 2.0,
        }

        target_summaries: dict[str, Any] = {}
        delta_widths: dict[str, dict[str, float]] = {}
        for geometry in _GEOMETRIES:
            summary = _summary_with_provenance(
                targets[geometry], f"{block_id}.targets.{geometry}"
            )
            target_summaries[geometry] = summary
            delta_widths[geometry] = {
                "x": summary["central68_halfwidth_x_mrad"] - empty_reference["x"],
                "y": summary["central68_halfwidth_y_mrad"] - empty_reference["y"],
            }

        contrasts = {
            "architecture": {
                axis: (
                    delta_widths["sheet4"][axis]
                    + delta_widths["sheet8"][axis]
                    - delta_widths["network4"][axis]
                    - delta_widths["network8"][axis]
                ) / 2.0
                for axis in ("x", "y")
            },
            "pitch": {
                axis: (
                    delta_widths["network4"][axis]
                    + delta_widths["sheet4"][axis]
                    - delta_widths["network8"][axis]
                    - delta_widths["sheet8"][axis]
                ) / 2.0
                for axis in ("x", "y")
            },
            "architecture_by_pitch": {
                axis: (
                    delta_widths["sheet4"][axis]
                    - delta_widths["sheet8"][axis]
                    - delta_widths["network4"][axis]
                    + delta_widths["network8"][axis]
                )
                for axis in ("x", "y")
            },
        }
        for name, axes in contrasts.items():
            for axis, value in axes.items():
                contrast_values[name][axis].append(float(value))

        block_results[block_id] = {
            "empty_pre": empty_pre,
            "empty_post": empty_post,
            "empty_pre_minus_post_width_mrad": {
                "x": empty_pre["central68_halfwidth_x_mrad"]
                - empty_post["central68_halfwidth_x_mrad"],
                "y": empty_pre["central68_halfwidth_y_mrad"]
                - empty_post["central68_halfwidth_y_mrad"],
            },
            "empty_reference_width_mrad": empty_reference,
            "targets": target_summaries,
            "target_minus_empty_widths_mrad": delta_widths,
            "contrasts_mrad": contrasts,
        }

    summaries = {
        name: {
            axis: _mean_ci(values[axis], confidence)
            for axis in ("x", "y")
        }
        for name, values in contrast_values.items()
    }

    return {
        "schema": "gyroidmcs-factorial-hit-only-analysis-1.0",
        "analysis_name": "blocked-network-sheet-by-4mm-8mm-scattering-width-contrasts",
        "confidence_level": confidence,
        "n_independent_blocks": len(block_results),
        "geometry_order": list(_GEOMETRIES),
        "primary_observable": "whole-run central-68% half-width of reconstructed delta-theta x/y",
        "matched_empty_reference": (
            "mean of pre- and post-block empty-reference widths; shared across the four "
            "coupon runs in a block"
        ),
        "contrast_definitions": {
            "architecture": "[(sheet4 + sheet8) - (network4 + network8)] / 2",
            "pitch": "[(network4 + sheet4) - (network8 + sheet8)] / 2",
            "architecture_by_pitch": "(sheet4 - sheet8) - (network4 - network8)",
        },
        "blocks": block_results,
        "across_block_contrasts": summaries,
        "interpretation_limits": [
            "Matched target-minus-empty width contrasts are reference differences, not deconvolved intrinsic sample variances.",
            "The same block empty reference is shared across the four coupons and cancels algebraically from balanced architecture and pitch contrasts.",
            "Confidence intervals use independent measurement blocks; tracks within a run are not treated as independent blocks.",
            "With one printed coupon per geometry, inference is conditional on those four specimens and does not estimate manufacturing variation.",
            "The analysis does not correct tracker alignment, hit resolution, efficiency, outliers, or beam drift.",
            "Simulation evidence is not a physical beam measurement.",
        ],
    }
