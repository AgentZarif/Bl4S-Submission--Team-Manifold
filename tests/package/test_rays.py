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
