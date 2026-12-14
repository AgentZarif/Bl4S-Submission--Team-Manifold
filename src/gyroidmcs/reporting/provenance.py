"""Provenance records for reproducible GyroidMCS analyses."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Mapping

from gyroidmcs.geometry.stl import sha256_file

EvidenceLayer = Literal["cad", "synthetic", "simulation", "measurement", "unspecified"]


@dataclass(frozen=True)
class ProvenanceInput:
    """One input file and the evidence layer it belongs to."""

    path: Path | str
    evidence_layer: EvidenceLayer
    description: str = ""


def _canonical_json(value: Mapping) -> str:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("configuration must contain finite JSON-serializable values") from exc


def build_provenance_record(
    *,
    analysis_name: str,
    inputs: Mapping[str, ProvenanceInput],
    configuration: Mapping,
    software_version: str,
    notes: tuple[str, ...] = (),
) -> dict:
    """Build a deterministic record of analysis inputs and configuration.

    Absolute local paths are deliberately not serialized. Each input is
    identified by its caller-provided label, basename, byte size, SHA-256 and
    evidence layer. If different layers are mixed, the output explicitly says
    so instead of relabelling the entire result as measured data.
    """
    if not analysis_name.strip():
        raise ValueError("analysis_name must be non-empty")
    if not software_version.strip():
        raise ValueError("software_version must be non-empty")
    if not inputs:
        raise ValueError("at least one input file is required")

    input_records = {}
    layers = set()
    for label, asset in sorted(inputs.items()):
        if not isinstance(label, str) or not label.strip():
            raise ValueError("input labels must be non-empty strings")
        if asset.evidence_layer not in {"cad", "synthetic", "simulation", "measurement", "unspecified"}:
            raise ValueError(
                f"{label}: evidence_layer must be cad, synthetic, simulation, measurement or unspecified"
            )
        path = Path(asset.path)
        if not path.is_file():
            raise FileNotFoundError(path)
        layers.add(asset.evidence_layer)
        input_records[label] = {
            "file_name": path.name,
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
            "evidence_layer": asset.evidence_layer,
            "description": asset.description,
        }

    canonical_configuration = _canonical_json(configuration)
    configuration_hash = hashlib.sha256(
        canonical_configuration.encode("utf-8")
    ).hexdigest()
    ordered_layers = sorted(layers)

    return {
        "schema": "gyroidmcs-provenance-1.0",
        "analysis_name": analysis_name,
        "software": {
            "name": "gyroidmcs",
            "version": software_version,
        },
        "evidence_layer": ordered_layers[0] if len(ordered_layers) == 1 else "mixed",
        "evidence_layers_used": ordered_layers,
        "inputs": input_records,
        "configuration": json.loads(canonical_configuration),
        "configuration_sha256": configuration_hash,
        "notes": list(notes),
        "interpretation_warning": (
            "Input provenance does not by itself validate a physical model or "
            "turn CAD/simulation predictions into measurements."
        ),
    }



def verify_provenance_record(
    record: Mapping,
    input_paths: Mapping[str, str | Path] | None = None,
) -> dict:
    """Verify a provenance record and, optionally, its original input files.

    input_paths maps recorded input labels to files available to the verifier.
    Paths are explicit because provenance records intentionally omit
    machine-specific absolute paths. File names are informational; byte count
    and SHA-256 determine whether an input matches.

    Metadata validation and complete input verification are separate. If
    original files are not all supplied, the result is partial, not passed.
    """
    if not isinstance(record, Mapping):
        raise TypeError("record must be a mapping")
    if input_paths is not None and not isinstance(input_paths, Mapping):
        raise TypeError("input_paths must be a mapping of labels to paths")

    metadata_errors: list[str] = []
    input_errors: list[str] = []
    configuration_hash_valid = False

    if record.get("schema") != "gyroidmcs-provenance-1.0":
        metadata_errors.append("unsupported or missing provenance schema")
    if not isinstance(record.get("analysis_name"), str) or not record["analysis_name"].strip():
        metadata_errors.append("analysis_name must be a non-empty string")

    software = record.get("software")
    if not isinstance(software, Mapping):
        metadata_errors.append("software must be an object")
    else:
        if software.get("name") != "gyroidmcs":
            metadata_errors.append("software.name must be 'gyroidmcs'")
        if not isinstance(software.get("version"), str) or not software["version"].strip():
            metadata_errors.append("software.version must be a non-empty string")

    configuration = record.get("configuration")
    recorded_configuration_hash = record.get("configuration_sha256")
    if not isinstance(configuration, Mapping):
        metadata_errors.append("configuration must be an object")
    elif (
        not isinstance(recorded_configuration_hash, str)
        or len(recorded_configuration_hash) != 64
        or any(character not in "0123456789abcdef" for character in recorded_configuration_hash)
    ):
        metadata_errors.append("configuration_sha256 must be a lowercase SHA-256 digest")
    else:
        try:
            canonical = _canonical_json(configuration)
            actual_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            configuration_hash_valid = actual_hash == recorded_configuration_hash
            if not configuration_hash_valid:
                metadata_errors.append("configuration_sha256 does not match configuration")
        except ValueError:
            metadata_errors.append("configuration is not finite JSON-serializable data")

    input_records = record.get("inputs")
    input_metadata_invalid = False
    if not isinstance(input_records, Mapping) or not input_records:
        metadata_errors.append("inputs must be a non-empty object")
        input_metadata_invalid = True
        input_records = {}

    allowed_layers = {"cad", "synthetic", "simulation", "measurement", "unspecified"}
    layers_found: set[str] = set()
    normalized_records: dict[str, Mapping] = {}
    for raw_label, item in input_records.items():
        if not isinstance(raw_label, str) or not raw_label.strip():
            metadata_errors.append("input labels must be non-empty strings")
            continue
        label = raw_label
        if not isinstance(item, Mapping):
            metadata_errors.append(f"{label}: input metadata must be an object")
            input_metadata_invalid = True
            continue
        normalized_records[label] = item
        file_name = item.get("file_name")
        item_metadata_invalid = False
        byte_count = item.get("bytes")
        digest = item.get("sha256")
        layer = item.get("evidence_layer")
        if not isinstance(file_name, str) or not file_name.strip():
            metadata_errors.append(f"{label}: file_name must be a non-empty string")
            item_metadata_invalid = True
        if isinstance(byte_count, bool) or not isinstance(byte_count, int) or byte_count < 0:
            metadata_errors.append(f"{label}: bytes must be a non-negative integer")
            item_metadata_invalid = True
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(character not in "0123456789abcdef" for character in digest)
        ):
            metadata_errors.append(f"{label}: sha256 must be a lowercase SHA-256 digest")
            item_metadata_invalid = True
        if not isinstance(layer, str) or layer not in allowed_layers:
            metadata_errors.append(f"{label}: unsupported evidence_layer")
            item_metadata_invalid = True
        else:
            layers_found.add(layer)
        input_metadata_invalid = input_metadata_invalid or item_metadata_invalid

    expected_layers = sorted(layers_found)
    if record.get("evidence_layers_used") != expected_layers:
        metadata_errors.append("evidence_layers_used does not match input evidence layers")
    expected_layer_summary = expected_layers[0] if len(expected_layers) == 1 else "mixed"
    if record.get("evidence_layer") != expected_layer_summary:
        metadata_errors.append("evidence_layer does not match input evidence layers")

    supplied_paths = dict(input_paths or {})
    for label in supplied_paths:
        if label not in normalized_records:
            input_errors.append(f"{label}: supplied path has no matching provenance input")

    input_results: dict[str, dict] = {}
    for label in sorted(normalized_records):
        item = normalized_records[label]
        expected_name = item.get("file_name") if isinstance(item.get("file_name"), str) else None
        raw_bytes = item.get("bytes")
        expected_bytes = (
            raw_bytes if isinstance(raw_bytes, int) and not isinstance(raw_bytes, bool) else None
        )
        expected_digest = item.get("sha256") if isinstance(item.get("sha256"), str) else None
        result = {
            "status": "not_supplied",
            "expected_file_name": expected_name,
            "expected_bytes": expected_bytes,
            "actual_bytes": None,
            "expected_sha256": expected_digest,
            "actual_sha256": None,
        }
        if label not in supplied_paths:
            input_results[label] = result
            continue
        if expected_bytes is None or expected_digest is None or expected_name is None:
            result["status"] = "invalid_record"
            input_results[label] = result
            continue
        try:
            source = Path(supplied_paths[label]).expanduser()
            if not source.is_file():
                result["status"] = "missing"
                input_errors.append(f"{label}: supplied input file does not exist or is not a file")
            else:
                actual_bytes = source.stat().st_size
                actual_digest = sha256_file(source)
                result["actual_bytes"] = actual_bytes
                result["actual_sha256"] = actual_digest
                if actual_bytes == expected_bytes and actual_digest == expected_digest:
                    result["status"] = "verified"
                else:
                    result["status"] = "mismatch"
                    input_errors.append(f"{label}: input bytes or SHA-256 do not match provenance")
        except (OSError, TypeError, ValueError) as exc:
            result["status"] = "missing"
            input_errors.append(f"{label}: could not read supplied input ({type(exc).__name__})")
        input_results[label] = result

    supplied_count = sum(1 for label in supplied_paths if label in normalized_records)
    expected_count = len(normalized_records)
    if input_errors or input_metadata_invalid:
        input_status = "failed"
    elif supplied_count == 0:
        input_status = "not_checked"
    elif supplied_count < expected_count:
        input_status = "partial"
    else:
        input_status = "verified"

    record_metadata_valid = not metadata_errors
    if not record_metadata_valid or input_status == "failed":
        verification_status = "failed"
    elif input_status == "verified":
        verification_status = "passed"
    else:
        verification_status = "partial"

    return {
        "schema": "gyroidmcs-provenance-verification-1.0",
        "verification_status": verification_status,
        "fully_verified": verification_status == "passed",
        "record_metadata_valid": record_metadata_valid,
        "configuration_hash_valid": configuration_hash_valid,
        "input_verification_status": input_status,
        "expected_input_count": expected_count,
        "supplied_input_count": supplied_count,
        "inputs": input_results,
        "metadata_errors": metadata_errors,
        "input_errors": input_errors,
        "interpretation_limits": [
            "A passing check confirms recorded metadata and input-byte identity only.",
            "Hash verification does not validate the scientific model, detector calibration or physical interpretation.",
            "A partial result means one or more original input files were not supplied for verification.",
        ],
    }



def write_provenance_json(record: Mapping, output_path: str | Path) -> Path:
    """Write a provenance record as deterministic, human-readable JSON."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(record, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    path.write_text(rendered, encoding="utf-8")
    return path
