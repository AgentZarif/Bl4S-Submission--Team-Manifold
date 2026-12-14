from __future__ import annotations

import copy
import json
from importlib.resources import files as resource_files
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "schemas"


@pytest.mark.parametrize(
    "schema_name,example_path",
    [
        (
            "gyroidmcs-hit-run-manifest-1.0.schema.json",
            ROOT / "examples" / "detector_runs" / "manifest.json",
        ),
        (
            "gyroidmcs-ray-comparison-manifest-1.0.schema.json",
            ROOT / "examples" / "geometry_comparison_manifest.template.json",
        ),
    ],
)
def test_versioned_manifest_schema_validates_its_example(schema_name, example_path):
    schema = json.loads((SCHEMAS / schema_name).read_text(encoding="utf-8"))
    example = json.loads(example_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema).iter_errors(example))
    assert errors == []


def test_hit_run_schema_requires_reference_for_target_role():
    schema = json.loads(
        (SCHEMAS / "gyroidmcs-hit-run-manifest-1.0.schema.json").read_text(
            encoding="utf-8"
        )
    )
    example = json.loads(
        (ROOT / "examples" / "detector_runs" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    invalid = copy.deepcopy(example)
    target = next(run for run in invalid["runs"] if run["role"] == "target")
    del target["empty_reference_run_id"]
    errors = list(Draft202012Validator(schema).iter_errors(invalid))
    assert any("empty_reference_run_id" in error.message for error in errors)


def test_geometry_schema_rejects_bad_rotation_shape():
    schema = json.loads(
        (SCHEMAS / "gyroidmcs-ray-comparison-manifest-1.0.schema.json").read_text(
            encoding="utf-8"
        )
    )
    example = json.loads(
        (
            ROOT
            / "examples"
            / "geometry_comparison_manifest.template.json"
        ).read_text(encoding="utf-8")
    )
    example["geometries"][0]["rotation"] = [[1.0, 0.0], [0.0, 1.0]]
    errors = list(Draft202012Validator(schema).iter_errors(example))
    assert errors


def test_all_output_report_schemas_are_valid_json_schemas():
    schema_names = (
        "gyroidmcs-paired-ray-convergence-comparison-1.0.schema.json",
        "gyroidmcs-ray-count-convergence-1.0.schema.json",
        "gyroidmcs-hit-run-batch-analysis-1.0.schema.json",
        "gyroidmcs-ray-comparison-batch-1.0.schema.json",
        "gyroidmcs-ray-tolerance-sensitivity-1.0.schema.json",
        "gyroidmcs-stl-topology-audit-1.0.schema.json",
        "gyroidmcs-budgeted-view-selection-1.0.schema.json",
        "gyroidmcs-hit-only-analysis-1.0.schema.json",
        "gyroidmcs-straight-ray-beam-analysis-1.0.schema.json",
        "gyroidmcs-factorial-hit-only-analysis-1.0.schema.json",
        "gyroidmcs-provenance-verification-1.0.schema.json",
        "gyroidmcs-provenance-1.0.schema.json",
    )
    for name in schema_names:
        schema = json.loads((SCHEMAS / name).read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)


def test_repository_schemas_match_packaged_resource_copies():
    package_schemas = resource_files("gyroidmcs.schemas")
    schema_names = (
        "gyroidmcs-hit-run-manifest-1.0.schema.json",
        "gyroidmcs-ray-comparison-manifest-1.0.schema.json",
        "gyroidmcs-hit-run-batch-analysis-1.0.schema.json",
        "gyroidmcs-ray-comparison-batch-1.0.schema.json",
        "gyroidmcs-paired-ray-convergence-comparison-1.0.schema.json",
        "gyroidmcs-ray-count-convergence-1.0.schema.json",
        "gyroidmcs-ray-tolerance-sensitivity-1.0.schema.json",
        "gyroidmcs-stl-topology-audit-1.0.schema.json",
        "gyroidmcs-budgeted-view-selection-1.0.schema.json",
        "gyroidmcs-hit-only-analysis-1.0.schema.json",
        "gyroidmcs-straight-ray-beam-analysis-1.0.schema.json",
        "gyroidmcs-factorial-hit-only-analysis-1.0.schema.json",
        "gyroidmcs-provenance-verification-1.0.schema.json",
        "gyroidmcs-provenance-1.0.schema.json",
    )
    for name in schema_names:
        repository_copy = (SCHEMAS / name).read_bytes()
        packaged_copy = package_schemas.joinpath(name).read_bytes()
        assert packaged_copy == repository_copy, name
        Draft202012Validator.check_schema(json.loads(packaged_copy))


def test_provenance_record_schema_validates_standard_and_unspecified_records(tmp_path):
    from gyroidmcs.reporting.provenance import (
        ProvenanceInput,
        build_provenance_record,
    )

    source = tmp_path / "angle_scan.json"
    source.write_text('{"orientations": {"train": [], "held_out": []}}', encoding="utf-8")
    record = build_provenance_record(
        analysis_name="schema-validation",
        inputs={"angle_scan": ProvenanceInput(source, "unspecified")},
        configuration={"candidate_view_count": 2},
        software_version="0.1.0",
    )
    schema = json.loads(
        (SCHEMAS / "gyroidmcs-provenance-1.0.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator.check_schema(schema)
    assert list(Draft202012Validator(schema).iter_errors(record)) == []
