from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

pytest.importorskip("vtk")

from gyroidmcs.cli import main  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "examples" / "geometry_comparison"


def test_synthetic_stl_example_reproduces_and_runs_cli(tmp_path):
    subprocess.run(
        [
            sys.executable,
            str(EXAMPLE / "generate_geometry.py"),
            "--output-directory",
            str(tmp_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    manifest = json.loads(
        (EXAMPLE / "manifest.json").read_text(encoding="utf-8")
    )
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    output_path = tmp_path / "geometry-report.json"

    assert main(
        ["compare-geometries", str(manifest_path), "--output", str(output_path)]
    ) == 0

    report = json.loads(output_path.read_text(encoding="utf-8"))
    schema = json.loads(
        (
            ROOT
            / "schemas"
            / "gyroidmcs-ray-comparison-batch-1.0.schema.json"
        ).read_text(encoding="utf-8")
    )
    assert list(Draft202012Validator(schema).iter_errors(report)) == []
    assert report["evidence_layer"] == "cad"
    assert report["ray_count_schedule"] == [64, 256]
    assert len(report["geometries"]) == 2
    assert report["geometries"][0]["geometry_sha256"] != report["geometries"][1]["geometry_sha256"]

    pair = report["paired_comparison"]["geometry_pairs"][0]
    metric = pair["paired_convergence"][0]["metrics"]["mean_material_path_mm"]
    assert metric["geometry_a_minus_geometry_b"] == pytest.approx(-1.0, abs=1e-9)
    assert metric["paired_replicate_differences"] == pytest.approx([-1.0, -1.0, -1.0], abs=1e-9)
