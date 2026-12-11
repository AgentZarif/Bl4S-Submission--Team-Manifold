import numpy as np
import pytest

from gyroidmcs.beam.profiles import BeamSample
from gyroidmcs.geometry.rays import BeamPathBatch
from gyroidmcs.geometry.ray_statistics import summarize_beam_paths


def fixture_inputs():
    x = np.asarray([-1, -1, -1, -1, 1, 1, 1, 1, 3, 0], dtype=float)
    y = np.asarray([-1, -1, 1, 1, -1, -1, 1, 1, 0, 0], dtype=float)
    traced = np.asarray([True] * 9 + [False], dtype=bool)
    lengths = np.asarray([0, 2, 4, 6, 1, 3, 0, 0, 2, np.nan], dtype=float)
    chords = np.asarray([0, 1, 2, 3, 1, 1, 0, 0, 1, -1], dtype=np.int64)
    beam = BeamSample(
        x_entry_mm=x,
        y_entry_mm=y,
        tx=np.zeros(len(x)),
        ty=np.zeros(len(x)),
        nominal_tracker_acceptance=traced.copy(),
        configuration={"target_entry_z_mm": -8.0, "target_exit_z_mm": 8.0},
    )
    batch = BeamPathBatch(
        path_lengths_mm=lengths,
        chord_counts=chords,
        traced_mask=traced,
        ray_paths=tuple([None] * len(x)),
        source_sha256="a" * 64,
    )
    return beam, batch


def test_spatial_maps_preserve_zero_paths_and_exclude_untraced_rays():
    beam, batch = fixture_inputs()
    result = summarize_beam_paths(
        beam,
        batch,
        x_half_width_mm=2.0,
        y_half_width_mm=2.0,
        nx=2,
        ny=2,
        min_rays_per_cell=2,
    )

    assert result.track_counts.tolist() == [[2, 2], [2, 2]]
    assert result.maps["mean_path_mm"][0, 0] == pytest.approx(1.0)
    assert result.maps["mean_path_mm"][0, 1] == pytest.approx(5.0)
    assert result.maps["mean_path_mm"][1, 0] == pytest.approx(2.0)
    assert result.maps["mean_path_mm"][1, 1] == pytest.approx(0.0)
    assert result.maps["mean_chord_count"][0, 0] == pytest.approx(0.5)
    assert result.maps["material_hit_fraction"][0, 0] == pytest.approx(0.5)
    assert result.maps["material_hit_fraction"][1, 1] == pytest.approx(0.0)

    assert result.global_summary["traced_rays"] == 9
    assert result.global_summary["material_hit_rays"] == 6
    assert result.global_summary["zero_material_rays"] == 3
    assert result.global_summary["untraced_rays"] == 1
    assert result.audit["traced_rays_inside_map"] == 8
    assert result.audit["traced_rays_outside_map"] == 1


def test_spatial_map_computes_monte_carlo_standard_errors():
    beam, batch = fixture_inputs()
    result = summarize_beam_paths(
        beam,
        batch,
        x_half_width_mm=2.0,
        y_half_width_mm=2.0,
        nx=2,
        ny=2,
        min_rays_per_cell=2,
    )
    assert result.maps["sem_path_mm"][0, 0] == pytest.approx(1.0)
    assert result.maps["sem_path_mm"][0, 1] == pytest.approx(1.0)
    assert result.maps["sem_path_mm"][1, 1] == pytest.approx(0.0)
    assert result.global_summary["sem_material_path_mm"] > 0.0


def test_cells_below_occupancy_threshold_are_nan_but_counts_remain():
    beam, batch = fixture_inputs()
    result = summarize_beam_paths(
        beam,
        batch,
        x_half_width_mm=2.0,
        y_half_width_mm=2.0,
        nx=2,
        ny=2,
        min_rays_per_cell=3,
    )
    assert np.all(result.track_counts == 2)
    assert np.isnan(result.maps["mean_path_mm"]).all()
    assert np.isnan(result.maps["mean_chord_count"]).all()
    assert result.audit["cells_below_occupancy_threshold"] == 4


@pytest.mark.parametrize(
    "mutator, message",
    [
        (lambda b, p: (b, BeamPathBatch(
            path_lengths_mm=np.where(p.traced_mask, 0.0, np.nan),
            chord_counts=p.chord_counts,
            traced_mask=p.traced_mask,
            ray_paths=p.ray_paths,
            source_sha256=p.source_sha256,
        )), "zero-material rays must have zero chords"),
        (lambda b, p: (b, BeamPathBatch(
            path_lengths_mm=p.path_lengths_mm,
            chord_counts=np.where(p.traced_mask, 0, -1).astype(np.int64),
            traced_mask=p.traced_mask,
            ray_paths=p.ray_paths,
            source_sha256=p.source_sha256,
        )), "positive material paths must contain at least one chord"),
    ],
)
def test_inconsistent_path_batch_representation_is_rejected(mutator, message):
    beam, batch = fixture_inputs()
    bad_beam, bad_batch = mutator(beam, batch)
    with pytest.raises(ValueError, match=message):
        summarize_beam_paths(bad_beam, bad_batch)


def test_spatial_path_statistics_reject_grid_and_occupancy_errors():
    beam, batch = fixture_inputs()
    with pytest.raises(ValueError, match="equal lengths"):
        summarize_beam_paths(
            beam,
            BeamPathBatch(
                path_lengths_mm=batch.path_lengths_mm[:-1],
                chord_counts=batch.chord_counts[:-1],
                traced_mask=batch.traced_mask[:-1],
                ray_paths=batch.ray_paths[:-1],
                source_sha256=batch.source_sha256,
            ),
        )
    with pytest.raises(ValueError, match="positive"):
        summarize_beam_paths(beam, batch, min_rays_per_cell=0)
