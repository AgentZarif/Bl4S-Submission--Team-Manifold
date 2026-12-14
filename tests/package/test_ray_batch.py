from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

import pytest

from gyroidmcs.cli import main
from gyroidmcs.geometry.ray_batch import run_ray_comparison_manifest


def write_box(path, z_half_width):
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


def make_manifest(tmp_path):
    write_box(tmp_path / "thin.stl", 1.0)
    write_box(tmp_path / "thick.stl", 2.0)
    return {
        "schema": "gyroidmcs-ray-comparison-manifest-1.0",
        "beam_configuration": {
            "profile": "uniform_disk",
            "disk_radius_mm": 0.5,
            "divergence_x_mrad": 0.0,
            "divergence_y_mrad": 0.0,
        },
        "ray_count_schedule": [16, 32],
        "n_replicates": 3,
        "base_seed": 700,
        "accepted_only": True,
        "locator_tolerance_mm": 1e-9,
        "dedup_tolerance_mm": 1e-6,
        "confidence_level": 0.95,
        "geometries": [
            {"name": "thin", "stl": "thin.stl", "centre_mm": [0.0, 0.0, 0.0]},
            {"name": "thick", "stl": "thick.stl", "centre_mm": [0.0, 0.0, 0.0]},
        ],
    }


def test_manifest_runner_compares_multiple_geometries_with_common_rays(tmp_path):
    pytest.importorskip("vtk")
    manifest = make_manifest(tmp_path)
    manifest_path = tmp_path / "comparison.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    report = run_ray_comparison_manifest(manifest_path)
    root = Path(__file__).resolve().parents[2]
    output_schema = json.loads(
        (root / "schemas" / "gyroidmcs-ray-comparison-batch-1.0.schema.json").read_text(
            encoding="utf-8"
        )
    )
    assert list(Draft202012Validator(output_schema).iter_errors(report)) == []

    paired_schema = json.loads(
        (root / "schemas" / "gyroidmcs-paired-ray-convergence-comparison-1.0.schema.json").read_text(
            encoding="utf-8"
        )
    )
    assert list(
        Draft202012Validator(paired_schema).iter_errors(report["paired_comparison"])
    ) == []

    convergence_schema = json.loads(
        (root / "schemas" / "gyroidmcs-ray-count-convergence-1.0.schema.json").read_text(
            encoding="utf-8"
        )
    )
    for convergence in report["geometry_results"].values():
        assert list(Draft202012Validator(convergence_schema).iter_errors(convergence)) == []

    assert report["schema"] == "gyroidmcs-ray-comparison-batch-1.0"
    assert report["evidence_layer"] == "cad"
    assert len(report["manifest_sha256"]) == 64
    assert report["replicate_seeds"] == [700, 701, 702]
    assert [item["name"] for item in report["geometries"]] == ["thin", "thick"]
    pair = report["paired_comparison"]["geometry_pairs"][0]
    assert pair["geometry_a"] == "thin"
    assert pair["geometry_b"] == "thick"
    for point in pair["paired_convergence"]:
        delta = point["metrics"]["mean_material_path_mm"]
        assert delta["geometry_a_minus_geometry_b"] == pytest.approx(-2.0, abs=1e-6)


def test_compare_geometries_cli_writes_json_report(tmp_path, capsys):
    pytest.importorskip("vtk")
    manifest = make_manifest(tmp_path)
    manifest_path = tmp_path / "comparison.json"
    output_path = tmp_path / "comparison-report.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    assert main(
        [
            "compare-geometries",
            str(manifest_path),
            "--output",
            str(output_path),
        ]
    ) == 0

    report = json.loads(output_path.read_text(encoding="utf-8"))
    assert report["schema"] == "gyroidmcs-ray-comparison-batch-1.0"
    assert report["software_version"]
    assert report["provenance"]["schema"] == "gyroidmcs-provenance-1.0"
    assert report["provenance"]["software"]["name"] == "gyroidmcs"
    assert report["provenance"]["inputs"]["manifest"]["sha256"] == report["manifest_sha256"]
    assert set(report["provenance"]["inputs"]) == {
        "manifest",
        "geometry:thin",
        "geometry:thick",
    }

    from gyroidmcs.reporting.provenance import verify_provenance_record

    input_paths = {
        "manifest": manifest_path,
        "geometry:thin": tmp_path / "thin.stl",
        "geometry:thick": tmp_path / "thick.stl",
    }
    verified = verify_provenance_record(report["provenance"], input_paths)
    assert verified["verification_status"] == "passed"
    assert verified["fully_verified"] is True

    verification_path = tmp_path / "verification.json"
    verify_args = ["verify-provenance", str(output_path), "--output", str(verification_path)]
    for label, input_path in input_paths.items():
        verify_args.extend(["--input", f"{label}={input_path}"])
    assert main(verify_args) == 0
    verification_report = json.loads(verification_path.read_text(encoding="utf-8"))
    assert verification_report["verification_status"] == "passed"
    assert verification_report["expected_input_count"] == 3

    assert report["paired_comparison"]["n_replicates"] == 3
    assert "Wrote" in capsys.readouterr().out


@pytest.mark.parametrize(
    "mutate, message",
    [
        (lambda value: value.__setitem__("schema", "wrong"), "manifest schema"),
        (lambda value: value.__setitem__("ray_count_schedule", [32, 16]), "strictly increasing"),
        (lambda value: value.__setitem__("n_replicates", 1), "at least 2"),
        (lambda value: value["geometries"][1].__setitem__("name", "first"), "unique"),
        (lambda value: value["geometries"][0].__setitem__("centre_mm", [0, 1]), "three finite numbers"),
        (lambda value: value["beam_configuration"].__setitem__("mystery", 1), "unknown beam_configuration"),
    ],
)
def test_manifest_rejects_invalid_configuration_before_tracing(tmp_path, mutate, message):
    (tmp_path / "first.stl").write_bytes(b"placeholder one")
    (tmp_path / "second.stl").write_bytes(b"placeholder two")
    manifest = {
        "schema": "gyroidmcs-ray-comparison-manifest-1.0",
        "beam_configuration": {"profile": "uniform_disk"},
        "ray_count_schedule": [16, 32],
        "n_replicates": 3,
        "base_seed": 700,
        "geometries": [
            {"name": "first", "stl": "first.stl", "centre_mm": [0, 0, 0]},
            {"name": "second", "stl": "second.stl", "centre_mm": [0, 0, 0]},
        ],
    }
    mutate(manifest)
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        run_ray_comparison_manifest(path)


def test_manifest_rejects_duplicate_geometry_files_before_vtk(tmp_path):
    stl = tmp_path / "same.stl"
    stl.write_bytes(b"not parsed because duplicate hashes are detected first")
    manifest = {
        "schema": "gyroidmcs-ray-comparison-manifest-1.0",
        "beam_configuration": {"profile": "uniform_disk"},
        "ray_count_schedule": [16, 32],
        "n_replicates": 2,
        "base_seed": 700,
        "geometries": [
            {"name": "first", "stl": "same.stl", "centre_mm": [0, 0, 0]},
            {"name": "second", "stl": "same.stl", "centre_mm": [0, 0, 0]},
        ],
    }
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="distinct SHA-256"):
        run_ray_comparison_manifest(path)

def test_manifest_reports_missing_geometry_file(tmp_path):
    manifest = {
        "schema": "gyroidmcs-ray-comparison-manifest-1.0",
        "beam_configuration": {"profile": "uniform_disk"},
        "ray_count_schedule": [16, 32],
        "n_replicates": 2,
        "base_seed": 700,
        "geometries": [
            {"name": "first", "stl": "absent.stl", "centre_mm": [0, 0, 0]},
            {"name": "second", "stl": "also-absent.stl", "centre_mm": [0, 0, 0]},
        ],
    }
    path = tmp_path / "missing.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="STL file does not exist"):
        run_ray_comparison_manifest(path)
