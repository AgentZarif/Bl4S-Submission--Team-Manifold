from __future__ import annotations

import csv
import json

import pytest

from gyroidmcs.cli import main
from gyroidmcs.detector.batch import analyze_hit_run_manifest

PLANE_Z = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)
HEADER = [
    "event",
    "plane",
    "x_mm",
    "y_mm",
    "truth_tx_mrad",
    "target_path_mm",
]


def write_hit_file(path, *, n_events, angular_scale, position_scale, seed_offset):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADER)
        writer.writeheader()
        for event in range(n_events):
            x0 = 0.1 + (event % 3) * 0.01 + seed_offset * 0.001
            y0 = -0.1 + (event % 2) * 0.01
            tx_up = 0.0002
            ty_up = -0.0001
            dtx = ((event % 7) - 3) * angular_scale / 1000.0
            dty = ((event % 5) - 2) * angular_scale * 0.8 / 1000.0
            dx_exit = (event - n_events / 2) * position_scale
            dy_exit = (n_events / 2 - event) * position_scale * 0.7
            for plane, z in enumerate(PLANE_Z):
                if plane < 3:
                    x = x0 + tx_up * z
                    y = y0 + ty_up * z
                else:
                    x = x0 + dx_exit + (tx_up + dtx) * (z - 8.0)
                    y = y0 + dy_exit + (ty_up + dty) * (z - 8.0)
                writer.writerow(
                    {
                        "event": str(event),
                        "plane": str(plane),
                        "x_mm": f"{x:.12g}",
                        "y_mm": f"{y:.12g}",
                        "truth_tx_mrad": "not-used",
                        "target_path_mm": "not-used",
                    }
                )


def make_manifest(tmp_path):
    write_hit_file(
        tmp_path / "target-g1.csv",
        n_events=32,
        angular_scale=0.30,
        position_scale=0.0010,
        seed_offset=1,
    )
    write_hit_file(
        tmp_path / "empty-g1.csv",
        n_events=32,
        angular_scale=0.10,
        position_scale=0.0004,
        seed_offset=2,
    )
    write_hit_file(
        tmp_path / "target-g2.csv",
        n_events=32,
        angular_scale=0.42,
        position_scale=0.0014,
        seed_offset=3,
    )
    write_hit_file(
        tmp_path / "empty-g2.csv",
        n_events=32,
        angular_scale=0.12,
        position_scale=0.0005,
        seed_offset=4,
    )
    acquisition = {
        "beam_energy_GeV": 3.2,
        "beam_profile": "gaussian",
        "tracker_configuration": "six-plane-reference-v1",
    }
    return {
        "schema": "gyroidmcs-hit-run-manifest-1.0",
        "evidence_layer": "simulation",
        "analysis_configuration": {
            "nx": 4,
            "ny": 2,
            "min_tracks_per_cell": 10,
            "bootstrap_replicates": 100,
            "bootstrap_seed": 1234,
        },
        "runs": [
            {
                "run_id": "target-g1",
                "sample_id": "network-4mm",
                "seed_group": "g1",
                "role": "target",
                "hits_csv": "target-g1.csv",
                "empty_reference_run_id": "empty-g1",
                "acquisition_configuration": dict(acquisition),
            },
            {
                "run_id": "empty-g1",
                "sample_id": "empty",
                "seed_group": "g1",
                "role": "empty_reference",
                "hits_csv": "empty-g1.csv",
                "acquisition_configuration": dict(acquisition),
            },
            {
                "run_id": "target-g2",
                "sample_id": "network-4mm",
                "seed_group": "g2",
                "role": "target",
                "hits_csv": "target-g2.csv",
                "empty_reference_run_id": "empty-g2",
                "acquisition_configuration": dict(acquisition),
            },
            {
                "run_id": "empty-g2",
                "sample_id": "empty",
                "seed_group": "g2",
                "role": "empty_reference",
                "hits_csv": "empty-g2.csv",
                "acquisition_configuration": dict(acquisition),
            },
        ],
    }


def write_manifest(tmp_path, manifest):
    path = tmp_path / "hit-runs.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    return path


def test_hit_run_manifest_preserves_pairs_and_aggregates_by_seed_group(tmp_path):
    manifest = make_manifest(tmp_path)
    report = analyze_hit_run_manifest(write_manifest(tmp_path, manifest))

    assert report["schema"] == "gyroidmcs-hit-run-batch-analysis-1.0"
    assert report["evidence_layer"] == "simulation"
    assert report["run_count"] == 4
    assert report["target_run_count"] == 2
    assert report["empty_reference_run_count"] == 2
    assert len(report["manifest_sha256"]) == 64
    assert len(report["run_pairs"]) == 2

    first = report["run_pairs"][0]
    assert first["target_run_id"] == "target-g1"
    assert first["empty_reference_run_id"] == "empty-g1"
    assert first["target_track_count"] == 32
    assert first["empty_track_count"] == 32
    assert first["target_reconstruction_audit"]["truth_and_cad_columns_used"] is False
    assert first["target_reconstruction_audit"]["columns_used"] == [
        "event",
        "plane",
        "x_mm",
        "y_mm",
    ]
    assert first["difference"]["audit"]["valid_cell_count"] >= 1

    aggregate = report["sample_aggregates"]["network-4mm"]
    assert aggregate["seed_labels"] == ["g1", "g2"]
    metric = "var_dx_exit_mm2"
    assert max(max(row) for row in aggregate["seed_counts"][metric]) == 2
    assert any(value is not None for row in aggregate["mean_maps"][metric] for value in row)
    assert any(value is not None for row in aggregate["ci_lower_maps"][metric] for value in row)
    assert report["provenance"]["truth_and_cad_columns_used"] is False



def test_hit_run_manifest_keeps_synthetic_evidence_layer_distinct(tmp_path):
    manifest = make_manifest(tmp_path)
    manifest["evidence_layer"] = "synthetic"
    report = analyze_hit_run_manifest(write_manifest(tmp_path, manifest))
    assert report["evidence_layer"] == "synthetic"

def test_analyze_runs_cli_exports_manifest_report(tmp_path, capsys):
    manifest = make_manifest(tmp_path)
    manifest_path = write_manifest(tmp_path, manifest)
    output_path = tmp_path / "batch-report.json"

    assert main(
        ["analyze-runs", str(manifest_path), "--output", str(output_path)]
    ) == 0

    report = json.loads(output_path.read_text(encoding="utf-8"))
    assert report["schema"] == "gyroidmcs-hit-run-batch-analysis-1.0"
    assert report["software_version"]
    assert report["provenance"]["software"]["name"] == "gyroidmcs"
    assert report["provenance"]["manifest"]["sha256"] == report["manifest_sha256"]
    assert report["sample_aggregates"]["network-4mm"]["seed_labels"] == ["g1", "g2"]
    assert "Wrote" in capsys.readouterr().out


@pytest.mark.parametrize(
    "mutate, message",
    [
        (lambda value: value.__setitem__("evidence_layer", "cad"), "evidence_layer"),
        (lambda value: value["runs"][1]["acquisition_configuration"].__setitem__("beam_energy_GeV", 2.9), "mismatched acquisition configuration"),
        (lambda value: value["runs"][1].__setitem__("seed_group", "wrong"), "mismatched seed_group"),
        (lambda value: (value["runs"][2].__setitem__("empty_reference_run_id", "empty-g1"), value["runs"][2].__setitem__("seed_group", "g1"), value["runs"][2].__setitem__("sample_id", "second-sample")), "exactly one target"),
        (lambda value: value["runs"][2].__setitem__("sample_id", "second-sample"), "at least two independent seed groups"),
        (lambda value: value.__setitem__("analysis_configuration", {"nx": 0}), "analysis_configuration.nx"),
    ],
)
def test_hit_run_manifest_rejects_invalid_pairing_and_settings(tmp_path, mutate, message):
    manifest = make_manifest(tmp_path)
    mutate(manifest)
    with pytest.raises(ValueError, match=message):
        analyze_hit_run_manifest(write_manifest(tmp_path, manifest))


def test_hit_run_manifest_rejects_unknown_run_reference(tmp_path):
    manifest = make_manifest(tmp_path)
    manifest["runs"][0]["empty_reference_run_id"] = "missing-empty"
    with pytest.raises(ValueError, match="unknown/non-empty"):
        analyze_hit_run_manifest(write_manifest(tmp_path, manifest))


def test_hit_run_manifest_rejects_duplicate_raw_file_hashes(tmp_path):
    manifest = make_manifest(tmp_path)
    (tmp_path / "copy.csv").write_bytes((tmp_path / "target-g1.csv").read_bytes())
    manifest["runs"][2]["hits_csv"] = "copy.csv"
    with pytest.raises(ValueError, match="distinct raw hit-file SHA-256"):
        analyze_hit_run_manifest(write_manifest(tmp_path, manifest))
