import hashlib
import json
import struct

import numpy as np

from gyroidmcs.cli import main


PAIR_NAMES = ["A_vs_B", "A_vs_C"]


def make_row(x, distances, seed):
    return {
        "tilt_x_deg": x,
        "tilt_y_deg": 0.0,
        "seed": seed,
        "pairwise_separation": {
            pair: {"combined_distance": float(value)}
            for pair, value in zip(PAIR_NAMES, distances)
        },
    }


def write_tetra_stl(path):
    a = np.array([0.0, 0.0, 0.0])
    b = np.array([1.0, 0.0, 0.0])
    c = np.array([0.0, 1.0, 0.0])
    d = np.array([0.0, 0.0, 1.0])
    triangles = np.array(
        [
            [a, c, b],
            [a, b, d],
            [a, d, c],
            [b, c, d],
        ],
        dtype=np.float32,
    )
    with path.open("wb") as handle:
        handle.write(b"gyroidmcs cli fixture".ljust(80, b"\0"))
        handle.write(struct.pack("<I", len(triangles)))
        for tri in triangles:
            handle.write(struct.pack("<12fH", 0, 0, 1, *tri.flatten().tolist(), 0))


def test_cli_audit_stl_writes_json_output(tmp_path, capsys, assert_report_matches_schema):
    mesh = tmp_path / "tetra.stl"
    output = tmp_path / "out" / "audit.json"
    write_tetra_stl(mesh)

    assert main(["audit-stl", str(mesh), "--output", str(output)]) == 0
    result = json.loads(output.read_text(encoding="utf-8"))
    assert_report_matches_schema(result, "gyroidmcs-stl-topology-audit-1.0.schema.json")
    assert result["schema"] == "gyroidmcs-stl-topology-audit-1.0"
    assert result["software_version"]
    assert result["evidence_layer"] == "cad"
    assert result["provenance"]["inputs"]["geometry"]["sha256"] == hashlib.sha256(mesh.read_bytes()).hexdigest()
    assert result["triangle_count"] == 4
    assert result["tolerance_sweep"][0]["components"][0]["genus_if_closed_orientable"] == 0
    assert "Wrote" in capsys.readouterr().out


def test_cli_budgeted_view_selection_writes_json_output(tmp_path, capsys, assert_report_matches_schema):
    scan = {
        "orientations": {
            "train": [
                make_row(0.0, [1.0, 3.0], 100),
                make_row(25.0, [3.0, 1.0], 100),
                make_row(0.0, [0.4, 0.4], 100),
            ],
            "held_out": [
                make_row(0.0, [1.0, 3.0], 200),
                make_row(25.0, [3.0, 1.0], 200),
                make_row(0.0, [0.4, 0.4], 200),
            ],
        }
    }
    source = tmp_path / "angle_scan.json"
    output = tmp_path / "reports" / "budgeted.json"
    source.write_text(json.dumps(scan), encoding="utf-8")

    assert main([
        "select-budgeted-views",
        str(source),
        "--candidate-views",
        "2",
        "--output",
        str(output),
    ]) == 0

    result = json.loads(output.read_text(encoding="utf-8"))
    assert_report_matches_schema(result, "gyroidmcs-budgeted-view-selection-1.0.schema.json")
    assert result["schema"] == "gyroidmcs-budgeted-view-selection-1.0"
    assert result["software_version"]
    assert result["provenance"]["schema"] == "gyroidmcs-provenance-1.0"
    assert result["provenance"]["evidence_layer"] == "unspecified"
    assert result["provenance"]["inputs"]["angle_scan"]["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()
    from gyroidmcs.reporting.provenance import verify_provenance_record
    verification = verify_provenance_record(
        result["provenance"], {"angle_scan": source}
    )
    assert verification["verification_status"] == "passed"

    verification_path = tmp_path / "reports" / "provenance-check.json"
    assert main([
        "verify-provenance",
        str(output),
        "--input",
        f"angle_scan={source}",
        "--output",
        str(verification_path),
    ]) == 0
    cli_verification = json.loads(verification_path.read_text(encoding="utf-8"))
    assert_report_matches_schema(
        cli_verification,
        "gyroidmcs-provenance-verification-1.0.schema.json",
    )
    assert cli_verification["verification_status"] == "passed"

    assert result["active_view_count"] == 2
    assert [row["track_fraction"] for row in result["selected_views"]] == [0.5, 0.5]
    assert "Wrote" in capsys.readouterr().out


def test_cli_verify_provenance_passes_only_when_input_hashes_match(
    tmp_path, assert_report_matches_schema
):
    from gyroidmcs.reporting.provenance import (
        ProvenanceInput,
        build_provenance_record,
    )

    source = tmp_path / "source.csv"
    source.write_text("event,plane,x_mm,y_mm\\n0,0,0,0\\n", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="cli-verification",
        inputs={"hits": ProvenanceInput(source, "simulation")},
        configuration={"seed": 42},
        software_version="0.1.0",
    )
    report = tmp_path / "provenance.json"
    report.write_text(json.dumps({"provenance": record}), encoding="utf-8")
    output = tmp_path / "verification.json"

    assert main([
        "verify-provenance",
        str(report),
        "--input",
        f"hits={source}",
        "--output",
        str(output),
    ]) == 0

    result = json.loads(output.read_text(encoding="utf-8"))
    assert_report_matches_schema(
        result,
        "gyroidmcs-provenance-verification-1.0.schema.json",
    )
    assert result["verification_status"] == "passed"
    assert result["fully_verified"] is True


def test_cli_verify_provenance_returns_nonzero_when_original_input_is_missing(tmp_path):
    from gyroidmcs.reporting.provenance import (
        ProvenanceInput,
        build_provenance_record,
    )

    source = tmp_path / "source.csv"
    source.write_text("data", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="cli-verification",
        inputs={"hits": ProvenanceInput(source, "simulation")},
        configuration={"seed": 42},
        software_version="0.1.0",
    )
    report = tmp_path / "provenance.json"
    report.write_text(json.dumps({"provenance": record}), encoding="utf-8")

    assert main([
        "verify-provenance",
        str(report),
        "--input",
        f"hits={tmp_path / 'missing.csv'}",
    ]) == 1


def test_cli_verify_provenance_reports_tampered_input_metadata_as_failed(
    tmp_path, assert_report_matches_schema
):
    from gyroidmcs.reporting.provenance import (
        ProvenanceInput,
        build_provenance_record,
    )

    source = tmp_path / "source.csv"
    source.write_text("original", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="cli-tamper-test",
        inputs={"hits": ProvenanceInput(source, "simulation")},
        configuration={"seed": 17},
        software_version="0.1.0",
    )
    record["inputs"]["hits"]["sha256"] = "not-a-sha256"
    report = tmp_path / "tampered.json"
    report.write_text(json.dumps({"provenance": record}), encoding="utf-8")
    output = tmp_path / "verification.json"

    assert main([
        "verify-provenance",
        str(report),
        "--input",
        f"hits={source}",
        "--output",
        str(output),
    ]) == 1

    result = json.loads(output.read_text(encoding="utf-8"))
    assert_report_matches_schema(
        result,
        "gyroidmcs-provenance-verification-1.0.schema.json",
    )
    assert result["verification_status"] == "failed"
    assert result["input_verification_status"] == "failed"


def test_analyze_runs_emits_verifiable_standard_provenance(tmp_path, assert_report_matches_schema):
    from pathlib import Path

    from gyroidmcs.reporting.provenance import verify_provenance_record

    root = Path(__file__).resolve().parents[2]
    example_dir = root / "examples" / "detector_runs"
    manifest = example_dir / "manifest.json"
    report_path = tmp_path / "batch-report.json"
    verification_path = tmp_path / "verification.json"

    assert main([
        "analyze-runs",
        str(manifest),
        "--output",
        str(report_path),
    ]) == 0

    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert_report_matches_schema(
        report,
        "gyroidmcs-hit-run-batch-analysis-1.0.schema.json",
    )
    record = report["provenance"]
    assert record["schema"] == "gyroidmcs-provenance-1.0"
    assert record["software"]["version"] == report["software_version"]

    manifest_document = json.loads(manifest.read_text(encoding="utf-8"))
    input_paths = {"manifest": manifest}
    verify_args = [
        "verify-provenance",
        str(report_path),
        "--output",
        str(verification_path),
    ]
    for run in manifest_document["runs"]:
        label = f"run:{run['run_id']}"
        input_path = (manifest.parent / run["hits_csv"]).resolve()
        input_paths[label] = input_path
        verify_args.extend(["--input", f"{label}={input_path}"])
    verify_args.extend(["--input", f"manifest={manifest}"])

    assert main(verify_args) == 0

    result = json.loads(verification_path.read_text(encoding="utf-8"))
    assert_report_matches_schema(
        result,
        "gyroidmcs-provenance-verification-1.0.schema.json",
    )
    assert result["verification_status"] == "passed"
    assert result["fully_verified"] is True
    assert result["expected_input_count"] == 5
    assert result["supplied_input_count"] == 5

    direct_result = verify_provenance_record(record, input_paths)
    assert direct_result["verification_status"] == "passed"
