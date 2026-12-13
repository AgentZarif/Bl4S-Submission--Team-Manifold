from __future__ import annotations

import numpy as np
import pytest

from gyroidmcs.detector.repeatability import summarize_map_repeatability


def test_repeatability_reports_within_and_between_class_correlations():
    base = np.arange(16, dtype=float).reshape(4, 4)
    samples = {
        "A": [{"width": base}, {"width": base + 0.01}],
        "B": [{"width": -base}, {"width": -base - 0.01}],
    }

    result = summarize_map_repeatability(samples)

    assert result["schema"] == "gyroidmcs-map-repeatability-1.0"
    assert result["classes"]["A"]["within_class_by_feature"]["width"]["mean"] == pytest.approx(1.0)
    assert result["between_class"]["A|B"]["between_class_by_feature"]["width"]["mean"] == pytest.approx(-1.0)
    assert result["classes"]["A"]["within_class_mean_across_features"]["n_valid_pairs"] == 1


def test_repeatability_uses_only_common_finite_cells():
    base = np.arange(16, dtype=float).reshape(4, 4)
    first = base.copy()
    second = base.copy()
    first[0, :] = np.nan
    second[1, :] = np.nan

    result = summarize_map_repeatability(
        {"A": [{"width": first}, {"width": second}], "B": [{"width": base}, {"width": base + 1}]},
        min_common_cells=8,
    )

    summary = result["classes"]["A"]["within_class_by_feature"]["width"]
    assert summary["n_valid_pairs"] == 1
    assert summary["mean"] == pytest.approx(1.0)


def test_repeatability_rejects_inconsistent_inputs():
    base = np.ones((3, 3))
    with pytest.raises(ValueError, match="same shape"):
        summarize_map_repeatability(
            {"A": [{"width": base}, {"width": np.ones((2, 3))}], "B": [{"width": base}, {"width": base}]}
        )

    with pytest.raises(ValueError, match="at least two"):
        summarize_map_repeatability({"A": [{"width": base}], "B": [{"width": base}, {"width": base}]})


def test_constant_maps_are_reported_as_undefined_not_zero():
    base = np.ones((3, 3))
    result = summarize_map_repeatability(
        {"A": [{"width": base}, {"width": base * 2}], "B": [{"width": base}, {"width": base * 3}]}
    )
    assert result["classes"]["A"]["within_class_by_feature"]["width"]["mean"] is None
