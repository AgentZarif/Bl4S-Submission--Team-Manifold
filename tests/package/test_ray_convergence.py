from __future__ import annotations

import pytest

from gyroidmcs.beam.profiles import BeamConfig
from gyroidmcs.geometry.rays import STLRayTracer
from gyroidmcs.geometry.ray_convergence import run_ray_count_convergence


def write_cube(path):
    vtk = pytest.importorskip("vtk")
    cube = vtk.vtkCubeSource()
    cube.SetBounds(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
    cube.Update()
    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(cube.GetOutputPort())
    triangles.Update()
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1


def test_ray_count_convergence_recovers_exact_cube_path(tmp_path):
    pytest.importorskip("vtk")
    stl = tmp_path / "cube.stl"
    write_cube(stl)
    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    config = BeamConfig(
        n_rays=16,
        seed=10,
        profile="uniform_disk",
        disk_radius_mm=0.5,
        divergence_x_mrad=0.0,
        divergence_y_mrad=0.0,
    )

    result = run_ray_count_convergence(
        tracer,
        config,
        ray_counts=(16, 32, 64),
        n_replicates=3,
        base_seed=900,
        accepted_only=True,
    )

    assert result["ray_counts_nested"] is True
    assert result["replicate_seeds"] == [900, 901, 902]
    assert len(result["convergence_curve"]) == 3
    for row in result["convergence_curve"]:
        aggregate = row["aggregate"]
        assert aggregate["mean_material_path_mm"]["mean_across_replicates"] == pytest.approx(
            2.0, abs=1.0e-6
        )
        assert aggregate["mean_chord_count"]["mean_across_replicates"] == pytest.approx(1.0)
        assert aggregate["material_hit_fraction"]["mean_across_replicates"] == pytest.approx(1.0)
        assert aggregate["mean_material_path_mm"]["between_seed_standard_deviation"] == pytest.approx(
            0.0
        )
        assert aggregate["mean_material_path_mm"]["standard_error_of_mean"] == pytest.approx(
            0.0
        )


@pytest.mark.parametrize(
    "ray_counts, replicates, base_seed, message",
    [
        ((0, 8), 2, 1, "ray_counts entry"),
        ((8, 4), 2, 1, "strictly increasing"),
        ((4, 4), 2, 1, "strictly increasing"),
        ((4, 8), 1, 1, "at least 2"),
        ((4, 8), 2, -1, "base_seed"),
    ],
)
def test_ray_count_convergence_rejects_invalid_design(
    ray_counts, replicates, base_seed, message
):
    with pytest.raises(ValueError, match=message):
        run_ray_count_convergence(
            object(),
            BeamConfig(n_rays=10),
            ray_counts=ray_counts,
            n_replicates=replicates,
            base_seed=base_seed,
        )


def test_convergence_report_records_actual_base_seed(tmp_path):
    pytest.importorskip("vtk")
    stl = tmp_path / "seed-provenance-cube.stl"
    write_cube(stl)
    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    config = BeamConfig(
        n_rays=16,
        seed=10,
        profile="uniform_disk",
        disk_radius_mm=0.5,
        divergence_x_mrad=0.0,
        divergence_y_mrad=0.0,
    )
    result = run_ray_count_convergence(
        tracer,
        config,
        ray_counts=(16, 32),
        n_replicates=2,
        base_seed=900,
    )
    assert result["base_beam_configuration"]["seed"] == 900
    assert result["base_beam_configuration"]["n_rays"] == 32
    assert result["replicate_seeds"] == [900, 901]


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"accepted_only": 1}, "accepted_only must be boolean"),
        ({"locator_tolerance_mm": True}, "locator_tolerance_mm must be a finite number"),
        ({"dedup_tolerance_mm": False}, "dedup_tolerance_mm must be a finite number"),
        ({"confidence_level": "0.95"}, "confidence_level must be a finite number"),
    ],
)
def test_ray_count_convergence_rejects_invalid_scalar_configuration(kwargs, message):
    with pytest.raises(ValueError, match=message):
        run_ray_count_convergence(
            object(),
            BeamConfig(n_rays=8),
            ray_counts=(4, 8),
            **kwargs,
        )


def test_ray_count_convergence_rejects_non_tracer_after_input_validation():
    with pytest.raises(TypeError, match="STLRayTracer"):
        run_ray_count_convergence(
            object(),
            BeamConfig(n_rays=8),
            ray_counts=(4, 8),
        )


def test_convergence_report_records_actual_base_seed(tmp_path):
    pytest.importorskip("vtk")
    stl = tmp_path / "seed-provenance-cube.stl"
    write_cube(stl)
    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    config = BeamConfig(
        n_rays=16,
        seed=10,
        profile="uniform_disk",
        disk_radius_mm=0.5,
        divergence_x_mrad=0.0,
        divergence_y_mrad=0.0,
    )
    result = run_ray_count_convergence(
        tracer,
        config,
        ray_counts=(16, 32),
        n_replicates=2,
        base_seed=900,
    )
    assert result["base_beam_configuration"]["seed"] == 900
    assert result["base_beam_configuration"]["n_rays"] == 32
    assert result["replicate_seeds"] == [900, 901]


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"accepted_only": 1}, "accepted_only must be boolean"),
        ({"locator_tolerance_mm": True}, "locator_tolerance_mm must be a finite number"),
        ({"dedup_tolerance_mm": False}, "dedup_tolerance_mm must be a finite number"),
        ({"confidence_level": "0.95"}, "confidence_level must be a finite number"),
    ],
)
def test_ray_count_convergence_rejects_invalid_scalar_configuration(kwargs, message):
    with pytest.raises(ValueError, match=message):
        run_ray_count_convergence(
            object(),
            BeamConfig(n_rays=8),
            ray_counts=(4, 8),
            **kwargs,
        )


def test_ray_count_convergence_rejects_non_tracer_after_input_validation():
    with pytest.raises(TypeError, match="STLRayTracer"):
        run_ray_count_convergence(
            object(),
            BeamConfig(n_rays=8),
            ray_counts=(4, 8),
        )
