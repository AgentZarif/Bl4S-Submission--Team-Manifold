import numpy as np
import pytest

from gyroidmcs.detector.observables import (
    covariance_maps,
    subtract_empty_covariance_maps,
)


def synthetic_features(scale=1.0):
    rows = []
    for k in range(4):
        rows.append(
            (
                -0.5,
                0.5,
                scale * float(k),
                scale * float(2 * k),
                scale * float(2 * k),
                scale * float(-3 * k),
            )
        )
    return np.asarray(rows, dtype=float)


def test_covariance_maps_match_known_sample_covariances():
    maps = covariance_maps(
        synthetic_features(),
        x_half_width_mm=8.0,
        y_half_width_mm=4.0,
        nx=16,
        ny=8,
        min_tracks_per_cell=4,
    )
    assert maps.track_counts[7, 4] == 4
    assert maps.maps["var_dx_exit_mm2"][7, 4] == pytest.approx(5.0 / 3.0)
    assert maps.maps["cov_dx_exit_dtheta_x_mm_mrad"][7, 4] == pytest.approx(10.0 / 3.0)
    assert maps.maps["var_dtheta_x_mrad2"][7, 4] == pytest.approx(20.0 / 3.0)
    assert maps.maps["var_dy_exit_mm2"][7, 4] == pytest.approx(20.0 / 3.0)
    assert maps.maps["cov_dy_exit_dtheta_y_mm_mrad"][7, 4] == pytest.approx(-10.0)
    assert maps.maps["var_dtheta_y_mrad2"][7, 4] == pytest.approx(15.0)


def test_covariance_maps_respect_minimum_cell_occupancy():
    maps = covariance_maps(synthetic_features()[:3], min_tracks_per_cell=4)
    assert maps.track_counts[7, 4] == 3
    assert np.isnan(maps.maps["var_dx_exit_mm2"][7, 4])


def test_covariance_maps_ignore_tracks_outside_window():
    features = np.concatenate(
        [synthetic_features(), np.asarray([[9.0, 0.0, 0, 0, 0, 0]], dtype=float)]
    )
    maps = covariance_maps(features, min_tracks_per_cell=2)
    assert int(np.sum(maps.track_counts)) == 4


def test_target_minus_empty_uses_shared_valid_cells():
    target = covariance_maps(synthetic_features(scale=1.5), min_tracks_per_cell=4)
    empty = covariance_maps(synthetic_features(scale=1.0), min_tracks_per_cell=4)
    difference = subtract_empty_covariance_maps(target, empty)
    assert difference.valid_mask[7, 4]
    assert difference.audit["valid_cell_count"] == 1
    assert difference.maps["var_dx_exit_mm2"][7, 4] == pytest.approx(
        (1.5**2 - 1.0) * (5.0 / 3.0)
    )


def test_target_empty_subtraction_rejects_grid_mismatch():
    target = covariance_maps(synthetic_features(), nx=16, ny=8)
    empty = covariance_maps(synthetic_features(), nx=8, ny=8)
    with pytest.raises(ValueError, match="grids must match"):
        subtract_empty_covariance_maps(target, empty)
