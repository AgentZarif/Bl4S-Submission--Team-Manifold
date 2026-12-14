import hashlib
import json

import pytest

from gyroidmcs.reporting.provenance import (
    ProvenanceInput,
    build_provenance_record,
    write_provenance_json,
    verify_provenance_record,
)


def test_provenance_record_hashes_inputs_and_labels_evidence_layers(tmp_path):
    cad_file = tmp_path / "sample.stl"
    hit_file = tmp_path / "hits.csv"
    cad_file.write_bytes(b"synthetic-cad-data")
    hit_file.write_text("event,plane,x_mm,y_mm\n0,0,0,0\n", encoding="utf-8")

    record = build_provenance_record(
        analysis_name="test-analysis",
        inputs={
            "geometry": ProvenanceInput(cad_file, "cad", "synthetic geometry"),
            "detector_hits": ProvenanceInput(hit_file, "simulation", "synthetic hits"),
        },
        configuration={"momentum_GeV_c": 3.2, "seed": 42},
        software_version="0.1.0",
        notes=("Synthetic test only.",),
    )

    assert record["schema"] == "gyroidmcs-provenance-1.0"
    assert record["evidence_layer"] == "mixed"
    assert record["evidence_layers_used"] == ["cad", "simulation"]
    assert record["inputs"]["geometry"]["sha256"] == hashlib.sha256(
        b"synthetic-cad-data"
    ).hexdigest()
    assert "tmp" not in record["inputs"]["geometry"]["file_name"]
    assert record["configuration"]["seed"] == 42
    assert len(record["configuration_sha256"]) == 64


def test_provenance_record_is_deterministic_for_same_inputs(tmp_path):
    source = tmp_path / "data.bin"
    source.write_bytes(b"same bytes")
    kwargs = {
        "analysis_name": "deterministic",
        "inputs": {"source": ProvenanceInput(source, "cad")},
        "configuration": {"seed": 9, "width_mm": 12.0},
        "software_version": "0.1.0",
    }
    first = build_provenance_record(**kwargs)
    second = build_provenance_record(**kwargs)
    assert first == second


def test_provenance_writer_creates_parent_and_valid_json(tmp_path):
    source = tmp_path / "mesh.stl"
    source.write_bytes(b"stl test")
    record = build_provenance_record(
        analysis_name="writer",
        inputs={"mesh": ProvenanceInput(source, "cad")},
        configuration={},
        software_version="0.1.0",
    )
    destination = write_provenance_json(record, tmp_path / "reports" / "run.json")
    loaded = json.loads(destination.read_text(encoding="utf-8"))
    assert loaded == record


def test_provenance_rejects_unknown_evidence_layer(tmp_path):
    source = tmp_path / "data"
    source.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="evidence_layer"):
        build_provenance_record(
            analysis_name="bad",
            inputs={"source": ProvenanceInput(source, "truth")},
            configuration={},
            software_version="0.1.0",
        )


def test_provenance_rejects_nonfinite_configuration(tmp_path):
    source = tmp_path / "data"
    source.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="JSON-serializable"):
        build_provenance_record(
            analysis_name="bad",
            inputs={"source": ProvenanceInput(source, "cad")},
            configuration={"invalid": float("nan")},
            software_version="0.1.0",
        )


def test_provenance_rejects_missing_input(tmp_path):
    with pytest.raises(FileNotFoundError):
        build_provenance_record(
            analysis_name="missing",
            inputs={"missing": ProvenanceInput(tmp_path / "absent", "cad")},
            configuration={},
            software_version="0.1.0",
        )

def test_provenance_accepts_synthetic_evidence_layer(tmp_path):
    source = tmp_path / "toy-hits.csv"
    source.write_text("event,plane,x_mm,y_mm\\n", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="synthetic-example",
        inputs={"toy_hits": ProvenanceInput(source, "synthetic", "deterministic toy data")},
        configuration={"generator": "gyroidmcs-toy-hit-example-1.0"},
        software_version="0.1.0",
    )
    assert record["evidence_layer"] == "synthetic"
    assert record["evidence_layers_used"] == ["synthetic"]


def test_verify_provenance_record_checks_metadata_and_original_input_bytes(tmp_path):
    source = tmp_path / "sample.csv"
    source.write_text("event,plane,x_mm,y_mm\\n0,0,1,2\\n", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="verification-test",
        inputs={"hits": ProvenanceInput(source, "simulation")},
        configuration={"seed": 12, "momentum_GeV_c": 3.2},
        software_version="0.1.0",
    )

    result = verify_provenance_record(record, {"hits": source})

    assert result["verification_status"] == "passed"
    assert result["fully_verified"] is True
    assert result["record_metadata_valid"] is True
    assert result["configuration_hash_valid"] is True
    assert result["inputs"]["hits"]["status"] == "verified"


def test_verify_provenance_record_detects_changed_input_and_configuration(tmp_path):
    source = tmp_path / "sample.csv"
    source.write_text("original", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="verification-test",
        inputs={"hits": ProvenanceInput(source, "measurement")},
        configuration={"seed": 13},
        software_version="0.1.0",
    )

    source.write_text("modified", encoding="utf-8")
    changed_record = dict(record)
    changed_record["configuration"] = {"seed": 14}
    result = verify_provenance_record(changed_record, {"hits": source})

    assert result["verification_status"] == "failed"
    assert result["configuration_hash_valid"] is False
    assert result["inputs"]["hits"]["status"] == "mismatch"
    assert result["input_errors"]


def test_verify_provenance_record_marks_unavailable_inputs_as_partial(tmp_path):
    source = tmp_path / "sample.csv"
    source.write_text("data", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="verification-test",
        inputs={"hits": ProvenanceInput(source, "synthetic")},
        configuration={"seed": 1},
        software_version="0.1.0",
    )

    result = verify_provenance_record(record)

    assert result["verification_status"] == "partial"
    assert result["input_verification_status"] == "not_checked"
    assert result["fully_verified"] is False
    assert result["record_metadata_valid"] is True


def test_verify_provenance_record_rejects_unrecognised_input_labels(tmp_path):
    source = tmp_path / "sample.csv"
    source.write_text("data", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="verification-test",
        inputs={"hits": ProvenanceInput(source, "synthetic")},
        configuration={"seed": 1},
        software_version="0.1.0",
    )

    result = verify_provenance_record(record, {"unknown": source})

    assert result["verification_status"] == "failed"
    assert result["input_errors"]


def test_verify_provenance_record_marks_corrupted_input_metadata_as_failed(tmp_path):
    source = tmp_path / "sample.csv"
    source.write_text("data", encoding="utf-8")
    record = build_provenance_record(
        analysis_name="verification-test",
        inputs={"hits": ProvenanceInput(source, "simulation")},
        configuration={"seed": 23},
        software_version="0.1.0",
    )
    record["inputs"]["hits"]["sha256"] = "tampered"

    result = verify_provenance_record(record)

    assert result["verification_status"] == "failed"
    assert result["record_metadata_valid"] is False
    assert result["input_verification_status"] == "failed"
    assert result["inputs"]["hits"]["status"] == "not_supplied"


def test_provenance_accepts_unspecified_evidence_layer_without_relabelling(tmp_path):
    source = tmp_path / "scan.json"
    source.write_text('{"orientations": {}}', encoding="utf-8")
    record = build_provenance_record(
        analysis_name="unspecified-source",
        inputs={
            "angle_scan": ProvenanceInput(
                source,
                "unspecified",
                "Source did not declare whether it was CAD, simulation or measurement.",
            )
        },
        configuration={"candidate_view_count": 2},
        software_version="0.1.0",
    )

    assert record["evidence_layer"] == "unspecified"
    assert record["evidence_layers_used"] == ["unspecified"]
    assert record["inputs"]["angle_scan"]["evidence_layer"] == "unspecified"
