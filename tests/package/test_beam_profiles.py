import numpy as np
import pytest

from gyroidmcs.beam.profiles import BeamConfig, generate_beam


def test_gaussian_beam_is_reproducible_for_fixed_seed():
    config = BeamConfig(n_rays=500, seed=1234)
    first = generate_beam(config)
    second = generate_beam(config)

    np.testing.assert_array_equal(first.x_entry_mm, second.x_entry_mm)
    np.testing.assert_array_equal(first.y_entry_mm, second.y_entry_mm)
    np.testing.assert_array_equal(first.tx, second.tx)
    np.testing.assert_array_equal(first.ty, second.ty)
    np.testing.assert_array_equal(
        first.nominal_tracker_acceptance,
        second.nominal_tracker_acceptance,
    )
    assert first.configuration["profile"] == "elsa_gaussian"
    assert first.configuration["tracker_active_size_x_mm"] == 20.0


def test_beam_arrays_have_expected_shape_and_units_are_documented():
    sample = generate_beam(BeamConfig(n_rays=200, seed=5))
    assert sample.x_entry_mm.shape == (200,)
    assert sample.y_entry_mm.shape == (200,)
    assert sample.tx.shape == (200,)
    assert sample.ty.shape == (200,)
    assert sample.nominal_tracker_acceptance.dtype == np.bool_
    assert sample.configuration["divergence_x_mrad_rms"] == 0.5
    assert sample.configuration["divergence_y_mrad_rms"] == 0.2


def test_uniform_disk_profile_is_inside_configured_source_radius():
    config = BeamConfig(
        n_rays=5000,
        seed=81,
        profile="uniform_disk",
        disk_radius_mm=7.5,
        divergence_x_mrad=0.0,
        divergence_y_mrad=0.0,
    )
    sample = generate_beam(config)
    x_source = sample.x_entry_mm
    y_source = sample.y_entry_mm
    assert np.max(np.hypot(x_source, y_source)) <= 7.5 + 1.0e-12


@pytest.mark.parametrize(
    "config",
    [
        BeamConfig(n_rays=0),
        BeamConfig(n_rays=10, profile="unsupported"),
        BeamConfig(n_rays=10, sigma_x_mm=0),
        BeamConfig(n_rays=10, divergence_x_mrad=-0.1),
        BeamConfig(n_rays=10, tracker_z_mm=(-1, -2, -3, -4, -5)),
    ],
)
def test_invalid_beam_configurations_are_rejected(config):
    with pytest.raises(ValueError):
        generate_beam(config)
