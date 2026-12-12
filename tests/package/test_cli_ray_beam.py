from __future__ import annotations

import hashlib
import json

import pytest

from gyroidmcs.cli import main


def write_cube_stl(path):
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


def test_trace_beam_cli_outputs_spatial_maps_and_provenance(tmp_path, capsys, assert_report_matches_schema):
    pytest.importorskip("vtk")
    stl = tmp_path / "cube.stl"
    output = tmp_path / "beam-path-map.json"
    write_cube_stl(stl)

    assert main(
        [
            "trace-beam",
            str(stl),
            "--n-rays",
            "1000",
            "--seed",
            "9127",
            "--profile",
            "uniform_disk",
            "--disk-radius-mm",
            "0.5",
            "--divergence-x-mrad",
            "0",
            "--divergence-y-mrad",
            "0",
            "--mesh-center-z-mm",
            "0",
            "--map-x-half-width-mm",
            "1",
            "--map-y-half-width-mm",
            "1",
            "--nx",
            "2",
            "--ny",
            "2",
            "--min-rays-per-cell",
            "10",
            "--output",
            str(output),
        ]
    ) == 0

    report = json.loads(output.read_text(encoding="utf-8"))
    assert_report_matches_schema(report, "gyroidmcs-straight-ray-beam-analysis-1.0.schema.json")
    assert report["schema"] == "gyroidmcs-straight-ray-beam-analysis-1.0"
    assert report["software_version"]
    assert report["evidence_layer"] == "cad"
    assert report["provenance"]["inputs"]["geometry"]["sha256"] == hashlib.sha256(stl.read_bytes()).hexdigest()
    assert report["global_summary"]["traced_rays"] == 1000
    assert report["global_summary"]["material_hit_rays"] == 1000
    assert report["global_summary"]["zero_material_rays"] == 0
    assert report["global_summary"]["mean_material_path_mm"] == pytest.approx(
        2.0, abs=1.0e-6
    )
    assert report["global_summary"]["mean_chord_count"] == pytest.approx(1.0)
    assert all(count >= 10 for row in report["track_counts"] for count in row)
    for row in report["spatial_maps"]["mean_path_mm"]:
        for value in row:
            assert value == pytest.approx(2.0, abs=1.0e-6)
    assert report["audit"]["zero_material_paths_included_in_statistics"] is True
    assert "Wrote" in capsys.readouterr().out


def test_trace_beam_cli_rejects_invalid_beam_config_before_vtk(tmp_path):
    stl = tmp_path / "does-not-need-to-exist.stl"
    with pytest.raises(SystemExit) as exc:
        main(
            [
                "trace-beam",
                str(stl),
                "--n-rays",
                "100",
                "--sigma-x-mm",
                "nan",
            ]
        )
    assert exc.value.code == 2
