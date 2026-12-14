from __future__ import annotations

import numpy as np
import pytest

from gyroidmcs.geometry.rays import (
    OddIntersectionError,
    pair_surface_intersections,
)


def test_pair_surface_intersections_sorts_and_deduplicates():
    points = np.array(
        [
            [1.0, 0.0, 0.0],
            [-1.0 + 2.0e-7, 0.0, 0.0],
            [1.0 - 3.0e-7, 0.0, 0.0],
            [-1.0, 0.0, 0.0],
        ]
    )
    path = pair_surface_intersections(
        points,
        start_mm=(-2.0, 0.0, 0.0),
        end_mm=(2.0, 0.0, 0.0),
        dedup_tolerance_mm=1.0e-6,
    )
    assert path.chord_count == 1
    assert path.total_path_mm == pytest.approx(2.0)
    np.testing.assert_allclose(path.chords_mm[0, 0], [-1.0, 0.0, 0.0])
    np.testing.assert_allclose(path.chords_mm[0, 1], [1.0, 0.0, 0.0], atol=1.0e-6)


def test_odd_unique_surface_crossings_fail_loudly():
    points = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, 0.0], [1.0, 0.0, 0.0]])
    with pytest.raises(OddIntersectionError, match="odd number"):
        pair_surface_intersections(
            points,
            start_mm=(-2.0, 0.0, 0.0),
            end_mm=(2.0, 0.0, 0.0),
        )


def test_no_intersections_is_zero_material_path():
    path = pair_surface_intersections(
        np.empty((0, 3)),
        start_mm=(-2.0, 0.0, 0.0),
        end_mm=(2.0, 0.0, 0.0),
    )
    assert path.chord_count == 0
    assert path.total_path_mm == 0.0
    assert path.chords_mm.shape == (0, 2, 3)


def test_invalid_segment_and_tolerance_are_rejected():
    with pytest.raises(ValueError, match="positive length"):
        pair_surface_intersections([], (0, 0, 0), (0, 0, 0))
    with pytest.raises(ValueError, match="positive"):
        pair_surface_intersections([], (0, 0, 0), (1, 0, 0), 0.0)


def test_nonfinite_intersections_are_rejected():
    with pytest.raises(ValueError, match="finite"):
        pair_surface_intersections(
            [[np.nan, 0.0, 0.0]],
            (-2.0, 0.0, 0.0),
            (2.0, 0.0, 0.0),
        )


def test_vtk_tracer_loads_and_traces_synthetic_cube(tmp_path):
    vtk = pytest.importorskip("vtk")

    cube = vtk.vtkCubeSource()
    cube.SetBounds(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
    cube.Update()

    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(cube.GetOutputPort())
    triangles.Update()

    stl_path = tmp_path / "cube.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl_path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1

    from gyroidmcs.geometry.rays import STLRayTracer

    tracer = STLRayTracer.from_stl(
        stl_path,
        centre_mm=(0.0, 0.0, 0.0),
        translation_mm=(5.0, 0.0, 0.0),
    )
    path = tracer.trace_segment((3.0, 0.0, 0.0), (7.0, 0.0, 0.0))
    assert path.chord_count == 1
    assert path.total_path_mm == pytest.approx(2.0, abs=1.0e-6)
    assert len(tracer.source_sha256) == 64


def test_rotation_matrix_validation_is_strict(tmp_path):
    vtk = pytest.importorskip("vtk")
    cube = vtk.vtkCubeSource()
    cube.SetBounds(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
    cube.Update()
    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(cube.GetOutputPort())
    triangles.Update()
    stl_path = tmp_path / "cube.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl_path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    writer.Write()

    from gyroidmcs.geometry.rays import STLRayTracer

    with pytest.raises(ValueError, match="orthogonal"):
        STLRayTracer.from_stl(stl_path, rotation=np.eye(3) * 2.0)



def test_batch_beam_tracing_preserves_ray_order_and_acceptance_mask(tmp_path):
    vtk = pytest.importorskip("vtk")
    from gyroidmcs.beam.profiles import BeamSample
    from gyroidmcs.geometry.rays import STLRayTracer

    cube = vtk.vtkCubeSource()
    cube.SetBounds(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
    cube.Update()
    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(cube.GetOutputPort())
    triangles.Update()
    stl_path = tmp_path / "cube_batch.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl_path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1

    tracer = STLRayTracer.from_stl(
        stl_path,
        centre_mm=(0.0, 0.0, 0.0),
    )
    beam = BeamSample(
        x_entry_mm=np.array([0.0, 2.0, 0.5]),
        y_entry_mm=np.array([0.0, 0.0, 0.0]),
        tx=np.zeros(3),
        ty=np.zeros(3),
        nominal_tracker_acceptance=np.array([True, False, True]),
        configuration={
            "target_entry_z_mm": -8.0,
            "target_exit_z_mm": 8.0,
        },
    )
    result = tracer.trace_beam(beam, accepted_only=True)

    assert result.traced_count == 2
    np.testing.assert_array_equal(result.traced_mask, [True, False, True])
    assert result.path_lengths_mm[0] == pytest.approx(2.0, abs=1.0e-6)
    assert np.isnan(result.path_lengths_mm[1])
    assert result.path_lengths_mm[2] == pytest.approx(2.0, abs=1.0e-6)
    np.testing.assert_array_equal(result.chord_counts, [1, -1, 1])
    assert result.ray_paths[1] is None


def test_batch_beam_tracing_can_include_tracker_rejected_rays(tmp_path):
    vtk = pytest.importorskip("vtk")
    from gyroidmcs.beam.profiles import BeamSample
    from gyroidmcs.geometry.rays import STLRayTracer

    cube = vtk.vtkCubeSource()
    cube.SetBounds(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
    cube.Update()
    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(cube.GetOutputPort())
    triangles.Update()
    stl_path = tmp_path / "cube_all_rays.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl_path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    writer.Write()

    tracer = STLRayTracer.from_stl(stl_path, centre_mm=(0.0, 0.0, 0.0))
    beam = BeamSample(
        x_entry_mm=np.array([0.0, 2.0]),
        y_entry_mm=np.zeros(2),
        tx=np.zeros(2),
        ty=np.zeros(2),
        nominal_tracker_acceptance=np.array([True, False]),
        configuration={"target_entry_z_mm": -8.0, "target_exit_z_mm": 8.0},
    )
    result = tracer.trace_beam(beam, accepted_only=False)
    np.testing.assert_array_equal(result.traced_mask, [True, True])
    np.testing.assert_allclose(result.path_lengths_mm, [2.0, 0.0], atol=1.0e-6)
    np.testing.assert_array_equal(result.chord_counts, [1, 0])


def test_intersections_off_the_requested_ray_line_are_rejected():
    points = np.array([[-1.0, 0.0, 0.0], [1.0, 0.01, 0.0]])
    with pytest.raises(ValueError, match="ray line"):
        pair_surface_intersections(
            points,
            start_mm=(-2.0, 0.0, 0.0),
            end_mm=(2.0, 0.0, 0.0),
            dedup_tolerance_mm=1.0e-6,
        )


def test_intersections_outside_the_finite_segment_are_rejected():
    points = np.array([[-3.0, 0.0, 0.0], [3.0, 0.0, 0.0]])
    with pytest.raises(ValueError, match="finite ray segment"):
        pair_surface_intersections(
            points,
            start_mm=(-2.0, 0.0, 0.0),
            end_mm=(2.0, 0.0, 0.0),
            dedup_tolerance_mm=1.0e-6,
        )


def test_chunked_beam_iterator_matches_full_trace_and_preserves_order(tmp_path):
    vtk = pytest.importorskip("vtk")
    from gyroidmcs.beam.profiles import BeamSample
    from gyroidmcs.geometry.rays import STLRayTracer

    cube = vtk.vtkCubeSource()
    cube.SetBounds(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
    cube.Update()
    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(cube.GetOutputPort())
    triangles.Update()
    stl_path = tmp_path / "cube_chunked.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl_path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1

    tracer = STLRayTracer.from_stl(stl_path, centre_mm=(0.0, 0.0, 0.0))
    beam = BeamSample(
        x_entry_mm=np.array([0.0, 2.0, 0.5, -0.5, 0.0]),
        y_entry_mm=np.zeros(5),
        tx=np.zeros(5),
        ty=np.zeros(5),
        nominal_tracker_acceptance=np.array([True, False, True, True, False]),
        configuration={"target_entry_z_mm": -8.0, "target_exit_z_mm": 8.0},
    )

    full = tracer.trace_beam(beam, accepted_only=True)
    chunks = list(tracer.iter_trace_beam(beam, chunk_size=2, accepted_only=True))

    assert [batch.traced_count for batch in chunks] == [1, 2, 0]
    assert all(len(batch.ray_paths) <= 2 for batch in chunks)
    np.testing.assert_allclose(
        np.concatenate([batch.path_lengths_mm for batch in chunks]),
        full.path_lengths_mm,
        equal_nan=True,
    )
    np.testing.assert_array_equal(
        np.concatenate([batch.chord_counts for batch in chunks]),
        full.chord_counts,
    )
    np.testing.assert_array_equal(
        np.concatenate([batch.traced_mask for batch in chunks]),
        full.traced_mask,
    )
    flattened_paths = tuple(path for batch in chunks for path in batch.ray_paths)
    assert len(flattened_paths) == len(full.ray_paths)
    for expected, actual in zip(full.ray_paths, flattened_paths):
        if expected is None:
            assert actual is None
        else:
            assert actual is not None
            assert actual.total_path_mm == pytest.approx(expected.total_path_mm)


def test_chunked_beam_iterator_validates_chunk_size():
    from gyroidmcs.geometry.rays import STLRayTracer

    for value in (0, -1, 1.5, True):
        with pytest.raises(ValueError, match="chunk_size"):
            list(
                STLRayTracer.iter_trace_beam(
                    object(),
                    beam_sample=None,
                    chunk_size=value,
                )
            )


@pytest.mark.parametrize("method_name", ["trace_beam", "iter_trace_beam"])
@pytest.mark.parametrize(
    "acceptance",
    [
        pytest.param(np.array([1, 0], dtype=int), id="integer-mask"),
        pytest.param(np.array([0.0, np.nan]), id="nan-mask"),
        pytest.param(np.array(["", "accepted"]), id="string-mask"),
    ],
)
def test_beam_tracing_rejects_non_boolean_acceptance_masks(method_name, acceptance):
    from gyroidmcs.beam.profiles import BeamSample
    from gyroidmcs.geometry.rays import STLRayTracer

    beam = BeamSample(
        x_entry_mm=np.zeros(2),
        y_entry_mm=np.zeros(2),
        tx=np.zeros(2),
        ty=np.zeros(2),
        nominal_tracker_acceptance=acceptance,
        configuration={
            "target_entry_z_mm": -8.0,
            "target_exit_z_mm": 8.0,
        },
    )

    trace = getattr(STLRayTracer, method_name)
    with pytest.raises(ValueError, match="nominal_tracker_acceptance.*boolean"):
        result = trace(object(), beam)
        if method_name == "iter_trace_beam":
            list(result)


def test_beam_input_validator_preserves_a_boolean_acceptance_mask():
    from gyroidmcs.beam.profiles import BeamSample
    from gyroidmcs.geometry.rays import _validated_beam_sample_arrays

    acceptance = np.array([True, False, True], dtype=bool)
    beam = BeamSample(
        x_entry_mm=np.array([0.0, 1.0, 2.0]),
        y_entry_mm=np.zeros(3),
        tx=np.zeros(3),
        ty=np.zeros(3),
        nominal_tracker_acceptance=acceptance,
        configuration={
            "target_entry_z_mm": -8.0,
            "target_exit_z_mm": 8.0,
        },
    )

    *_, validated_acceptance, z_entry, z_exit = _validated_beam_sample_arrays(beam)
    assert validated_acceptance.dtype == np.bool_
    np.testing.assert_array_equal(validated_acceptance, acceptance)
    assert z_entry == -8.0
    assert z_exit == 8.0


def test_near_coincident_separate_crossings_above_tolerance_remain_distinct():
    from gyroidmcs.geometry.rays import pair_surface_intersections

    gap_mm = 2.0e-6
    tolerance_mm = 1.0e-6
    points = np.array(
        [
            [3.0 + gap_mm, 0.0, 0.0],
            [1.0 + gap_mm, 0.0, 0.0],
            [-1.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
        ]
    )

    path = pair_surface_intersections(
        points,
        start_mm=(-2.0, 0.0, 0.0),
        end_mm=(5.0, 0.0, 0.0),
        dedup_tolerance_mm=tolerance_mm,
    )

    assert path.chord_count == 2
    assert path.total_path_mm == pytest.approx(4.0, abs=1.0e-12)
    np.testing.assert_allclose(
        path.chord_lengths_mm,
        [2.0, 2.0],
        atol=1.0e-12,
    )


def test_near_coincident_separate_crossings_below_tolerance_fail_loudly():
    from gyroidmcs.geometry.rays import pair_surface_intersections

    gap_mm = 0.5e-6
    points = np.array(
        [
            [-1.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
            [1.0 + gap_mm, 0.0, 0.0],
            [3.0 + gap_mm, 0.0, 0.0],
        ]
    )

    with pytest.raises(OddIntersectionError, match="odd number"):
        pair_surface_intersections(
            points,
            start_mm=(-2.0, 0.0, 0.0),
            end_mm=(5.0, 0.0, 0.0),
            dedup_tolerance_mm=1.0e-6,
        )

