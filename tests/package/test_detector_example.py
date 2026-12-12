from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

from gyroidmcs.detector.batch import analyze_hit_run_manifest


ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_DIR = ROOT / "examples" / "detector_runs"
DATA_FILES = (
    "seed_01_target.csv",
    "seed_01_empty.csv",
    "seed_02_target.csv",
    "seed_02_empty.csv",
)


def test_committed_synthetic_detector_example_reproduces_and_runs(tmp_path):
    generator = EXAMPLE_DIR / "generate_dataset.py"
    subprocess.run(
        [
            sys.executable,
            str(generator),
            "--output-directory",
            str(tmp_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    for filename in DATA_FILES:
        assert (tmp_path / filename).read_bytes().replace(b"\r\n", b"\n") == (EXAMPLE_DIR / filename).read_bytes().replace(b"\r\n", b"\n")

    report = analyze_hit_run_manifest(EXAMPLE_DIR / "manifest.json")
    output_schema = json.loads(
        (ROOT / "schemas" / "gyroidmcs-hit-run-batch-analysis-1.0.schema.json").read_text(
            encoding="utf-8"
        )
    )
    assert list(Draft202012Validator(output_schema).iter_errors(report)) == []
    assert report["evidence_layer"] == "synthetic"
    assert report["run_count"] == 4
    assert report["target_run_count"] == 2
    assert report["empty_reference_run_count"] == 2
    assert [item["seed_group"] for item in report["run_pairs"]] == [
        "seed-01",
        "seed-02",
    ]
    aggregate = report["sample_aggregates"]["toy-target"]
    assert aggregate["seed_labels"] == ["seed-01", "seed-02"]
    assert any(
        value is not None
        for row in aggregate["mean_maps"]["var_dtheta_x_mrad2"]
        for value in row
    )
