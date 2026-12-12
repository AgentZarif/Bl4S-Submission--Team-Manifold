from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from gyroidmcs.beam.profiles import BeamConfig, generate_beam
from gyroidmcs.geometry.ray_tolerance import run_ray_tolerance_sensitivity
from gyroidmcs.geometry.rays import STLRayTracer


def write_box(path, z_half_width=1.0):
    vtk = pytest.importorskip("vtk")
    box = vtk.vtkCubeSource()
    box.SetBounds(-1.0, 1.0, -1.0, 1.0, -z_half_width, z_half_width)
    box.Update()
    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(box.GetOutputPort())
    triangles.Update()
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    assert writer.Write() == 1


def test_tolerance_sensitivity_recovers_box_path_and_paired_deltas(tmp_path):
    pytest.importorskip("vtk")
    stl = tmp_path / "box.stl"
    write_box(stl)
    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    config = BeamConfig(
        n_rays=12,
        seed=10,
        profile="uniform_disk",
        disk_radius_mm=0.5,
        divergence_x_mrad=0.0,
        divergence_y_mrad=0.0,
    )

    report = run_ray_tolerance_sensitivity(
        tracer,
        config,
        tolerance_pairs=((1e-9, 1e-6), (1e-9, 1e-7)),
        n_replicates=3,
        base_seed=800,
    )

    assert report["schema"] == "gyroidmcs-ray-tolerance-sensitivity-1.0"
    assert report["replicate_seeds"] == [800, 801, 802]
    assert report["beam_configuration"]["seed"] == 800
    assert len(report["per_tolerance_summary"]) == 2
    for row in report["per_tolerance_summary"]:
        aggregate = row["aggregate"]
        assert aggregate["mean_material_path_mm"]["mean_across_replicates"] == pytest.approx(
            2.0, abs=1e-6
        )
        assert aggregate["mean_chord_count"]["mean_across_replicates"] == pytest.approx(1.0)
        assert aggregate["odd_intersection_fraction"]["mean_across_replicates"] == pytest.approx(0.0)
        assert aggregate["valid_fraction_of_attempted_rays"]["mean_across_replicates"] == pytest.approx(1.0)
    difference = report["paired_comparisons_to_first_tolerance"][0]["metrics"]
    assert difference["mean_material_path_mm"]["mean_across_replicates"] == pytest.approx(0.0)
    assert difference["odd_intersection_fraction"]["mean_across_replicates"] == pytest.approx(0.0)


def test_tolerance_sensitivity_counts_collapsed_thin_crossings(tmp_path):
    pytest.importorskip("vtk")
    stl = tmp_path / "thin_box.stl"
    write_box(stl, z_half_width=1.43e-6)
    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    config = BeamConfig(
        n_rays=8,
        seed=11,
        profile="uniform_disk",
        disk_radius_mm=0.1,
        divergence_x_mrad=0.0,
        divergence_y_mrad=0.0,
    )

    report = run_ray_tolerance_sensitivity(
        tracer,
        config,
        tolerance_pairs=((1e-9, 1e-5), (1e-9, 1e-6)),
        n_replicates=2,
        base_seed=900,
    )

    root = Path(__file__).resolve().parents[2]
    output_schema = json.loads(
        (root / "schemas" / "gyroidmcs-ray-tolerance-sensitivity-1.0.schema.json").read_text(
            encoding="utf-8"
        )
    )
    assert list(Draft202012Validator(output_schema).iter_errors(report)) == []

    broad, fine = report["per_tolerance_summary"]
    assert broad["aggregate"]["odd_intersection_fraction"]["mean_across_replicates"] == pytest.approx(1.0)
    assert broad["aggregate"]["valid_fraction_of_attempted_rays"]["mean_across_replicates"] == pytest.approx(0.0)
    assert broad["aggregate"]["mean_material_path_mm"]["mean_across_replicates"] is None
    assert broad["aggregate"]["mean_material_path_mm"]["replicate_count"] == 0
    assert broad["aggregate"]["mean_material_path_mm"]["requested_replicate_count"] == 2
    assert fine["aggregate"]["odd_intersection_fraction"]["mean_across_replicates"] == pytest.approx(0.0)
    assert fine["aggregate"]["valid_fraction_of_attempted_rays"]["mean_across_replicates"] == pytest.approx(1.0)
    paired_path = report["paired_comparisons_to_first_tolerance"][0]["metrics"]["mean_material_path_mm"]
    assert paired_path["mean_across_replicates"] is None
    assert paired_path["paired_differences_by_seed"] == [None, None]
    assert all(
        row["odd_intersection_failures"] == row["attempted_rays"]
        for group in report["replicate_records"]
        for row in group["tolerance_results"]
        if row["dedup_tolerance_mm"] == 1e-5
    )


@pytest.mark.parametrize(
    "pairs, replicates, base_seed, message",
    [
        ((), 2, 1, "at least one pair"),
        (((-1e-9, 1e-6),), 2, 1, "non-negative"),
        (((1e-9, 0.0),), 2, 1, "positive"),
        (((1e-9, 1e-6), (1e-9, 1e-6)), 2, 1, "duplicates"),
        (((1e-9,),), 2, 1, "must contain locator"),
        (((1e-9, 1e-6),), 1, 1, "at least 2"),
        (((1e-9, 1e-6),), 2, -1, "base_seed"),
    ],
)
def test_tolerance_sensitivity_rejects_invalid_design(
    pairs, replicates, base_seed, message
):
    with pytest.raises((ValueError, TypeError), match=message):
        run_ray_tolerance_sensitivity(
            object(),
            BeamConfig(n_rays=10),
            pairs,
            n_replicates=replicates,
            base_seed=base_seed,
        )

def test_stl_ray_tracer_rejects_boolean_acceptance_and_tolerances(tmp_path):
    pytest.importorskip("vtk")
    stl = tmp_path / "validation-box.stl"
    write_box(stl)
    tracer = STLRayTracer.from_stl(stl, centre_mm=(0.0, 0.0, 0.0))
    beam = generate_beam(
        BeamConfig(
            n_rays=8,
            seed=123,
            profile="uniform_disk",
            disk_radius_mm=0.2,
            divergence_x_mrad=0.0,
            divergence_y_mrad=0.0,
        )
    )

    with pytest.raises(ValueError, match="accepted_only must be boolean"):
        tracer.trace_beam(beam, accepted_only=1)
    with pytest.raises(ValueError, match="locator_tolerance_mm must be a finite number"):
        tracer.trace_beam(beam, locator_tolerance_mm=True)
    with pytest.raises(ValueError, match="dedup_tolerance_mm must be a finite number"):
        tracer.trace_segment(
            (0.0, 0.0, -1.0),
            (0.0, 0.0, 1.0),
            dedup_tolerance_mm=False,
        )
