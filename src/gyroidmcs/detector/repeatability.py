"""Seed-to-seed repeatability diagnostics for spatial detector maps.

The routines in this module quantify descriptive map similarity. Pairwise
correlations are not independent observations and are not confidence
intervals or evidence of physical class separability.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from itertools import combinations
from typing import Any

import numpy as np
import numpy.typing as npt


def _validate_samples(
    samples: Mapping[str, Sequence[Mapping[str, npt.ArrayLike]]],
) -> tuple[dict[str, list[dict[str, np.ndarray]]], tuple[str, ...], tuple[int, int]]:
    if not isinstance(samples, Mapping) or len(samples) < 2:
        raise ValueError("samples must map at least two class labels to map sequences")

    normalized: dict[str, list[dict[str, np.ndarray]]] = {}
    expected_features: tuple[str, ...] | None = None
    expected_shape: tuple[int, int] | None = None

    for raw_label, raw_maps in samples.items():
        if not isinstance(raw_label, str) or not raw_label.strip():
            raise ValueError("class labels must be non-empty strings")
        if isinstance(raw_maps, (str, bytes)) or not isinstance(raw_maps, Sequence):
            raise ValueError(f"{raw_label}: maps must be a sequence")
        if len(raw_maps) < 2:
            raise ValueError(f"{raw_label}: at least two independent maps are required")

        class_maps: list[dict[str, np.ndarray]] = []
        for map_index, raw_map in enumerate(raw_maps):
            if not isinstance(raw_map, Mapping) or not raw_map:
                raise ValueError(f"{raw_label} map {map_index}: expected a non-empty feature mapping")
            features = tuple(sorted(raw_map))
            if any(not isinstance(name, str) or not name.strip() for name in features):
                raise ValueError("feature names must be non-empty strings")
            if expected_features is None:
                expected_features = features
            elif features != expected_features:
                raise ValueError("all maps must contain the same feature names")

            feature_maps: dict[str, np.ndarray] = {}
            for feature in features:
                values = np.asarray(raw_map[feature], dtype=float)
                if values.ndim != 2 or min(values.shape) < 1:
                    raise ValueError(f"{raw_label} map {map_index} {feature}: expected a 2D array")
                if np.isinf(values).any():
                    raise ValueError(f"{raw_label} map {map_index} {feature}: infinite values are invalid")
                if expected_shape is None:
                    expected_shape = values.shape
                elif values.shape != expected_shape:
                    raise ValueError("all feature maps must have the same shape")
                feature_maps[feature] = values
            class_maps.append(feature_maps)
        normalized[raw_label] = class_maps

    assert expected_features is not None and expected_shape is not None
    return normalized, expected_features, expected_shape


def _pearson_on_common_cells(
    left: np.ndarray,
    right: np.ndarray,
    *,
    min_common_cells: int,
) -> float | None:
    valid = np.isfinite(left) & np.isfinite(right)
    if int(valid.sum()) < min_common_cells:
        return None
    x = left[valid].astype(float, copy=False)
    y = right[valid].astype(float, copy=False)
    if np.std(x) < 1.0e-12 or np.std(y) < 1.0e-12:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def _summarize(values: list[float | None]) -> dict[str, Any]:
    valid = np.asarray([value for value in values if value is not None], dtype=float)
    if valid.size == 0:
        return {
            "n_pairs": len(values),
            "n_valid_pairs": 0,
            "mean": None,
            "median": None,
            "standard_deviation": None,
        }
    return {
        "n_pairs": len(values),
        "n_valid_pairs": int(valid.size),
        "mean": float(np.mean(valid)),
        "median": float(np.median(valid)),
        "standard_deviation": float(np.std(valid, ddof=0)),
    }


def summarize_map_repeatability(
    samples: Mapping[str, Sequence[Mapping[str, npt.ArrayLike]]],
    *,
    min_common_cells: int = 8,
) -> dict[str, Any]:
    """Summarize within-class repeatability and between-class map similarity.

    Parameters
    ----------
    samples:
        Mapping from class label to at least two independent run/seed map
        collections. Each collection maps feature names to 2D arrays. NaN
        values represent unavailable cells; infinite values are rejected.
    min_common_cells:
        Minimum number of cells finite in both maps before Pearson correlation
        is calculated.

    Returns
    -------
    dict
        JSON-serializable descriptive correlations for every feature, plus
        class-level means across features. Pairwise values are not independent
        replicates; no inferential confidence interval is computed.
    """
    if isinstance(min_common_cells, bool) or not isinstance(min_common_cells, (int, np.integer)):
        raise ValueError("min_common_cells must be an integer")
    if min_common_cells < 2:
        raise ValueError("min_common_cells must be at least 2")

    normalized, features, shape = _validate_samples(samples)
    labels = tuple(sorted(normalized))

    def compare(left: Mapping[str, np.ndarray], right: Mapping[str, np.ndarray]):
        return {
            feature: _pearson_on_common_cells(
                left[feature], right[feature], min_common_cells=int(min_common_cells)
            )
            for feature in features
        }

    classes: dict[str, Any] = {}
    for label in labels:
        pairs = [
            compare(normalized[label][i], normalized[label][j])
            for i, j in combinations(range(len(normalized[label])), 2)
        ]
        feature_summaries = {
            feature: _summarize([pair[feature] for pair in pairs])
            for feature in features
        }
        per_pair_means = [
            float(np.mean(valid))
            for pair in pairs
            if (valid := [pair[feature] for feature in features if pair[feature] is not None])
        ]
        classes[label] = {
            "n_maps": len(normalized[label]),
            "within_class_by_feature": feature_summaries,
            "within_class_mean_across_features": _summarize(per_pair_means),
        }

    between: dict[str, Any] = {}
    for left_label, right_label in combinations(labels, 2):
        pairs = [
            compare(left_map, right_map)
            for left_map in normalized[left_label]
            for right_map in normalized[right_label]
        ]
        feature_summaries = {
            feature: _summarize([pair[feature] for pair in pairs])
            for feature in features
        }
        per_pair_means = [
            float(np.mean(valid))
            for pair in pairs
            if (valid := [pair[feature] for feature in features if pair[feature] is not None])
        ]
        between[f"{left_label}|{right_label}"] = {
            "left_maps": len(normalized[left_label]),
            "right_maps": len(normalized[right_label]),
            "between_class_by_feature": feature_summaries,
            "between_class_mean_across_features": _summarize(per_pair_means),
        }

    return {
        "schema": "gyroidmcs-map-repeatability-1.0",
        "method": "pairwise Pearson correlation over common finite spatial cells",
        "map_shape": list(shape),
        "min_common_cells": int(min_common_cells),
        "features": list(features),
        "classes": classes,
        "between_class": between,
        "limitations": [
            "Pairwise correlations share maps and are not independent observations.",
            "Summaries are descriptive and are not confidence intervals.",
            "High repeatability does not by itself establish between-class separability.",
            "Low correlation can result from weak spatial structure, noise, alignment drift, or model mismatch.",
        ],
    }
