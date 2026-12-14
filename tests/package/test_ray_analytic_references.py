from __future__ import annotations

import math

import pytest

from gyroidmcs.geometry.rays import STLRayTracer


def write_cylinder(path, *, radius=1.0, height=20.0, resolution=256):
    vtk = pytest.importorskip("vtk")
    cylinder = vtk.vtkCylinderSource()
    cylinder.SetCenter(0.0, 0.0, 0.0)
    cylinder.SetRadius(radius)
    cylinder.SetHeight(height)
    cylinder.SetResolution(resolution)
    cylinder.CappingOn()
    cylinder.Update()

    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(cylinder.GetOutputPort())
    triangles.Update()

    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1


def test_cylinder_chord_matches_exact_perpendicular_reference(tmp_path):
    pytest.importorskip("vtk")
    stl = tmp_path / "analytic-cylinder.stl"
    write_cylinder(stl)
    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))

    impact_parameter_mm = 0.2
    expected = 2.0 * math.sqrt(1.0 - impact_parameter_mm**2)
    path = tracer.trace_segment(
        (-3.0, 0.0, impact_parameter_mm),
        (3.0, 0.0, impact_parameter_mm),
        locator_tolerance_mm=1e-9,
        dedup_tolerance_mm=1e-6,
    )

    assert path.chord_count == 1
    assert path.total_path_mm == pytest.approx(expected, abs=2.0e-3)


def test_cylinder_chord_matches_exact_oblique_reference(tmp_path):
    pytest.importorskip("vtk")
    stl = tmp_path / "analytic-cylinder-oblique.stl"
    write_cylinder(stl)
    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))

    # Cylinder axis is y. The ray's radial component is 0.8, so the
    # analytic chord is the transverse circular chord divided by 0.8.
    impact_parameter_mm = 0.2
    radial_fraction = 0.8
    expected = 2.0 * math.sqrt(1.0 - impact_parameter_mm**2) / radial_fraction
    direction = (0.8, 0.6, 0.0)
    extent = 5.0
    start = tuple(-extent * value for value in direction)
    end = tuple(extent * value for value in direction)
    start = (start[0], start[1], impact_parameter_mm)
    end = (end[0], end[1], impact_parameter_mm)

    path = tracer.trace_segment(
        start,
        end,
        locator_tolerance_mm=1e-9,
        dedup_tolerance_mm=1e-6,
    )

    assert path.chord_count == 1
    assert path.total_path_mm == pytest.approx(expected, abs=2.0e-3)


def test_sphere_chord_matches_exact_analytic_reference(tmp_path):
    vtk = pytest.importorskip("vtk")
    sphere = vtk.vtkSphereSource()
    sphere.SetCenter(0.0, 0.0, 0.0)
    sphere.SetRadius(3.0)
    sphere.SetThetaResolution(160)
    sphere.SetPhiResolution(160)
    sphere.Update()

    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(sphere.GetOutputPort())
    triangles.Update()

    stl = tmp_path / "analytic-sphere.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1

    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    radius_mm = 3.0
    for y_mm, z_mm in ((0.4, 0.7), (1.2, -0.8), (-1.5, 0.6)):
        impact_parameter = math.hypot(y_mm, z_mm)
        expected = 2.0 * math.sqrt(radius_mm**2 - impact_parameter**2)
        path = tracer.trace_segment(
            (-5.0, y_mm, z_mm),
            (5.0, y_mm, z_mm),
            locator_tolerance_mm=1e-9,
            dedup_tolerance_mm=1e-6,
        )

        assert path.chord_count == 1
        assert path.total_path_mm == pytest.approx(expected, abs=1.5e-2)


def test_sphere_near_grazing_chords_match_analytic_reference(tmp_path):
    vtk = pytest.importorskip("vtk")
    sphere = vtk.vtkSphereSource()
    sphere.SetCenter(0.0, 0.0, 0.0)
    sphere.SetRadius(3.0)
    sphere.SetThetaResolution(160)
    sphere.SetPhiResolution(160)
    sphere.Update()

    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(sphere.GetOutputPort())
    triangles.Update()

    stl = tmp_path / "near-grazing-sphere.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1

    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    measured_lengths = []
    for impact_parameter_mm in (2.8, 2.9, 2.95):
        expected = 2.0 * math.sqrt(3.0**2 - impact_parameter_mm**2)
        path = tracer.trace_segment(
            (-5.0, impact_parameter_mm, 0.0),
            (5.0, impact_parameter_mm, 0.0),
            locator_tolerance_mm=1e-9,
            dedup_tolerance_mm=1e-6,
        )
        assert path.chord_count == 1
        assert path.total_path_mm == pytest.approx(expected, abs=3.0e-2)
        measured_lengths.append(path.total_path_mm)

    assert measured_lengths[0] > measured_lengths[1] > measured_lengths[2] > 0.0


def test_disconnected_closed_components_produce_separate_chords(tmp_path):
    vtk = pytest.importorskip("vtk")
    append = vtk.vtkAppendPolyData()
    for centre_x in (-1.25, 1.25):
        sphere = vtk.vtkSphereSource()
        sphere.SetCenter(centre_x, 0.0, 0.0)
        sphere.SetRadius(1.0)
        sphere.SetThetaResolution(96)
        sphere.SetPhiResolution(96)
        sphere.Update()
        append.AddInputConnection(sphere.GetOutputPort())
    append.Update()

    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(append.GetOutputPort())
    triangles.Update()

    stl = tmp_path / "disconnected-spheres.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1

    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    impact_parameter_mm = math.hypot(0.2, 0.3)
    one_chord = 2.0 * math.sqrt(1.0 - impact_parameter_mm**2)
    path = tracer.trace_segment(
        (-4.0, 0.2, 0.3),
        (4.0, 0.2, 0.3),
        locator_tolerance_mm=1e-9,
        dedup_tolerance_mm=1e-6,
    )

    assert path.chord_count == 2
    assert path.total_path_mm == pytest.approx(2.0 * one_chord, abs=2.0e-2)


@pytest.mark.parametrize("scale", [0.1, 1.0, 10.0])
def test_sphere_chord_is_equivariant_under_mesh_scaling(tmp_path, scale):
    vtk = pytest.importorskip("vtk")
    radius_mm = 3.0 * scale
    sphere = vtk.vtkSphereSource()
    sphere.SetCenter(0.0, 0.0, 0.0)
    sphere.SetRadius(radius_mm)
    sphere.SetThetaResolution(120)
    sphere.SetPhiResolution(120)
    sphere.Update()

    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(sphere.GetOutputPort())
    triangles.Update()

    stl = tmp_path / f"scaled-sphere-{scale:g}.stl"
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(stl))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1

    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    impact_parameter_mm = math.hypot(0.6 * scale, 0.9 * scale)
    expected = 2.0 * math.sqrt(radius_mm**2 - impact_parameter_mm**2)
    path = tracer.trace_segment(
        (-5.0 * scale, 0.6 * scale, 0.9 * scale),
        (5.0 * scale, 0.6 * scale, 0.9 * scale),
        locator_tolerance_mm=1.0e-9 * scale,
        dedup_tolerance_mm=1.0e-6 * scale,
    )

    assert path.chord_count == 1
    assert path.total_path_mm / scale == pytest.approx(expected / scale, abs=2.0e-2)

