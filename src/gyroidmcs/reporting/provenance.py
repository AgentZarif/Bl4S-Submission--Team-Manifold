"""Provenance records for reproducible GyroidMCS analyses."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Mapping

from gyroidmcs.geometry.stl import sha256_file

EvidenceLayer = Literal["cad", "synthetic", "simulation", "measurement"]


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
        if asset.evidence_layer not in {"cad", "synthetic", "simulation", "measurement"}:
            raise ValueError(
                f"{label}: evidence_layer must be cad, synthetic, simulation or measurement"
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


def write_provenance_json(record: Mapping, output_path: str | Path) -> Path:
    """Write a provenance record as deterministic, human-readable JSON."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(record, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    path.write_text(rendered, encoding="utf-8")
    return path
