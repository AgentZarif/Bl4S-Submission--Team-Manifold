from dataclasses import replace

import numpy as np
import pytest

from gyroidmcs.detector.observables import (
    COVARIANCE_METRICS,
    CovarianceDifference,
    aggregate_seed_covariance_differences,
)


def make_seed_difference(value, *, valid_mask=None):
    shape = (2, 2)
    if valid_mask is None:
        valid_mask = np.asarray([[True, True], [True, False]], dtype=bool)
    maps = {
        metric: np.full(shape, float(value), dtype=float)
        for metric in COVARIANCE_METRICS
    }
    return CovarianceDifference(
        maps=maps,
        valid_mask=valid_mask.copy(),
        target_counts=np.full(shape, 20, dtype=np.int64),
        empty_counts=np.full(shape, 20, dtype=np.int64),
        audit={"seed_value": value},
    )


def test_seed_aggregation_uses_equal_seed_weight_and_masks_invalid_cells():
    inputs = {
        "seed-1": make_seed_difference(1.0),
        "seed-2": make_seed_difference(3.0),
        "seed-3": make_seed_difference(5.0),
    }
    result = aggregate_seed_covariance_differences(
        inputs,
        bootstrap_replicates=500,
        seed=123,
    )
    metric = COVARIANCE_METRICS[0]
    assert result.seed_labels == ("seed-1", "seed-2", "seed-3")
    assert result.mean_maps[metric][0, 0] == pytest.approx(3.0)
    assert result.median_maps[metric][0, 0] == pytest.approx(3.0)
    assert result.seed_counts[metric][0, 0] == 3
    assert np.isnan(result.mean_maps[metric][1, 1])
    assert np.isnan(result.ci_lower_maps[metric][1, 1])
    assert result.audit["resampling_unit"] == "whole independent seed/run group"
    assert result.audit["spatial_cells_resampled_as_independent"] is False
    assert result.audit["tracks_resampled_individually"] is False
    assert result.audit["shared_resample_indices_across_all_cells_and_metrics"] is True


def test_seed_bootstrap_is_reproducible_with_fixed_seed():
    inputs = {
        "a": make_seed_difference(0.5),
        "b": make_seed_difference(1.5),
        "c": make_seed_difference(2.5),
    }
    first = aggregate_seed_covariance_differences(
        inputs,
        bootstrap_replicates=300,
        seed=777,
    )
    second = aggregate_seed_covariance_differences(
        inputs,
        bootstrap_replicates=300,
        seed=777,
    )
    metric = COVARIANCE_METRICS[2]
    np.testing.assert_array_equal(
        first.ci_lower_maps[metric],
        second.ci_lower_maps[metric],
    )
    np.testing.assert_array_equal(
        first.ci_upper_maps[metric],
        second.ci_upper_maps[metric],
    )


def test_seed_aggregation_handles_cell_specific_missing_values():
    first = make_seed_difference(1.0)
    second = make_seed_difference(3.0)
    third = make_seed_difference(5.0)
    metric = COVARIANCE_METRICS[0]
    second.maps[metric][0, 1] = np.nan
    result = aggregate_seed_covariance_differences(
        {"first": first, "second": second, "third": third},
        bootstrap_replicates=200,
        seed=8,
    )
    assert result.seed_counts[metric][0, 1] == 2
    assert result.mean_maps[metric][0, 1] == pytest.approx(3.0)
    assert np.isfinite(result.ci_lower_maps[metric][0, 1])
    assert np.isfinite(result.ci_upper_maps[metric][0, 1])


def test_seed_aggregation_requires_at_least_two_groups():
    with pytest.raises(ValueError, match="at least two independent"):
        aggregate_seed_covariance_differences(
            {"only": make_seed_difference(1.0)}
        )


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"bootstrap_replicates": 99}, "at least 100"),
        ({"confidence_level": 1.0}, "strictly between"),
        ({"confidence_level": 0.0}, "strictly between"),
    ],
)
def test_seed_aggregation_validates_bootstrap_parameters(kwargs, message):
    inputs = {
        "a": make_seed_difference(1.0),
        "b": make_seed_difference(2.0),
    }
    with pytest.raises(ValueError, match=message):
        aggregate_seed_covariance_differences(inputs, **kwargs)


def test_seed_aggregation_rejects_mismatched_grid_shapes():
    first = make_seed_difference(1.0)
    second = replace(
        make_seed_difference(2.0),
        valid_mask=np.ones((3, 2), dtype=bool),
    )
    with pytest.raises(ValueError, match="inconsistent valid_mask"):
        aggregate_seed_covariance_differences({"a": first, "b": second})
