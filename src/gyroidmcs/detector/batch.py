"""Run-manifest validation and batch analysis for matched hit-only detector runs."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

from gyroidmcs.detector.observables import (
    COVARIANCE_METRICS,
    aggregate_seed_covariance_differences,
    covariance_maps,
    subtract_empty_covariance_maps,
)
from gyroidmcs.detector.reconstruction import reconstruct_hit_only_csv
from gyroidmcs.geometry.stl import sha256_file


_MANIFEST_SCHEMA = "gyroidmcs-hit-run-manifest-1.0"

_ANALYSIS_DEFAULTS = {
    "plane_z_mm": [-75.0, -50.0, -25.0, 25.0, 50.0, 75.0],
    "target_exit_z_mm": 8.0,
    "x_half_width_mm": 8.0,
    "y_half_width_mm": 4.0,
    "target_offset_x_mm": 0.0,
    "target_offset_y_mm": 0.0,
    "duplicate_policy": "error",
    "nx": 16,
    "ny": 8,
    "min_tracks_per_cell": 10,
    "bootstrap_replicates": 2000,
    "confidence_level": 0.95,
    "bootstrap_seed": 20261211,
}

_ANALYSIS_ALLOWED = frozenset(_ANALYSIS_DEFAULTS)


def _integer(value: Any, name: str, *, minimum: int) -> int:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)):
        raise ValueError(f"{name} must be an integer")
    result = int(value)
    if result < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return result


def _finite_number(value: Any, name: str) -> float:
    if isinstance(value, (bool, np.bool_)) or not isinstance(
        value, (int, float, np.integer, np.floating)
    ):
        raise ValueError(f"{name} must be a finite number")
    result = float(value)
    if not np.isfinite(result):
        raise ValueError(f"{name} must be a finite number")
    return result


def _canonical_configuration(configuration: Any, context: str) -> tuple[str, str]:
    if not isinstance(configuration, Mapping) or not configuration:
        raise ValueError(f"{context} acquisition_configuration must be a non-empty JSON object")
    try:
        rendered = json.dumps(
            dict(configuration),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{context} acquisition_configuration must contain finite JSON values") from exc
    return rendered, hashlib.sha256(rendered.encode("utf-8")).hexdigest()


def _resolve_input_path(manifest_path: Path, value: Any, context: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context} hits_csv must be a non-empty path")
    candidate = Path(value).expanduser()
    resolved = candidate.resolve() if candidate.is_absolute() else (manifest_path.parent / candidate).resolve()
    if not resolved.is_file():
        raise ValueError(f"{context} hits_csv file does not exist: {resolved}")
    return resolved


def _validate_analysis_configuration(value: Any) -> dict:
    if value is None:
        value = {}
    if not isinstance(value, Mapping):
        raise ValueError("analysis_configuration must be a JSON object")
    unknown = sorted(set(value) - _ANALYSIS_ALLOWED)
    if unknown:
        raise ValueError(f"unknown analysis_configuration fields: {', '.join(unknown)}")

    config = {**_ANALYSIS_DEFAULTS, **dict(value)}
    raw_plane_z = config["plane_z_mm"]
    if not isinstance(raw_plane_z, (list, tuple)) or len(raw_plane_z) != 6:
        raise ValueError("analysis_configuration.plane_z_mm must contain six positions")
    plane_z = tuple(
        _finite_number(item, f"analysis_configuration.plane_z_mm[{index}]")
        for index, item in enumerate(raw_plane_z)
    )
    if any(right <= left for left, right in zip(plane_z, plane_z[1:])):
        raise ValueError("analysis_configuration.plane_z_mm must be strictly increasing")

    target_exit = _finite_number(config["target_exit_z_mm"], "analysis_configuration.target_exit_z_mm")
    x_half = _finite_number(config["x_half_width_mm"], "analysis_configuration.x_half_width_mm")
    y_half = _finite_number(config["y_half_width_mm"], "analysis_configuration.y_half_width_mm")
    offset_x = _finite_number(config["target_offset_x_mm"], "analysis_configuration.target_offset_x_mm")
    offset_y = _finite_number(config["target_offset_y_mm"], "analysis_configuration.target_offset_y_mm")
    if not plane_z[2] < target_exit < plane_z[3]:
        raise ValueError("target_exit_z_mm must lie between tracker planes 2 and 3")
    if x_half <= 0 or y_half <= 0:
        raise ValueError("analysis window half-widths must be positive")

    duplicate_policy = config["duplicate_policy"]
    if not isinstance(duplicate_policy, str) or duplicate_policy not in {"error", "first"}:
        raise ValueError("duplicate_policy must be 'error' or 'first'")

    nx = _integer(config["nx"], "analysis_configuration.nx", minimum=1)
    ny = _integer(config["ny"], "analysis_configuration.ny", minimum=1)
    min_tracks = _integer(
        config["min_tracks_per_cell"],
        "analysis_configuration.min_tracks_per_cell",
        minimum=2,
    )
    bootstrap_replicates = _integer(
        config["bootstrap_replicates"],
        "analysis_configuration.bootstrap_replicates",
        minimum=100,
    )
    bootstrap_seed = _integer(
        config["bootstrap_seed"],
        "analysis_configuration.bootstrap_seed",
        minimum=0,
    )
    confidence = _finite_number(
        config["confidence_level"], "analysis_configuration.confidence_level"
    )
    if not 0.0 < confidence < 1.0:
        raise ValueError("analysis_configuration.confidence_level must lie strictly between 0 and 1")

    return {
        "plane_z_mm": list(plane_z),
        "target_exit_z_mm": target_exit,
        "x_half_width_mm": x_half,
        "y_half_width_mm": y_half,
        "target_offset_x_mm": offset_x,
        "target_offset_y_mm": offset_y,
        "duplicate_policy": duplicate_policy,
        "nx": nx,
        "ny": ny,
        "min_tracks_per_cell": min_tracks,
        "bootstrap_replicates": bootstrap_replicates,
        "confidence_level": confidence,
        "bootstrap_seed": bootstrap_seed,
    }


def _matrix_to_json(values: np.ndarray) -> list[list[float | None]]:
    array = np.asarray(values, dtype=float)
    return [
        [float(value) if np.isfinite(value) else None for value in row]
        for row in array
    ]


def _serialize_difference(difference) -> dict:
    return {
        "maps": {
            metric: _matrix_to_json(difference.maps[metric])
            for metric in COVARIANCE_METRICS
        },
        "valid_mask": np.asarray(difference.valid_mask, dtype=bool).tolist(),
        "target_counts": np.asarray(difference.target_counts, dtype=int).tolist(),
        "empty_counts": np.asarray(difference.empty_counts, dtype=int).tolist(),
        "audit": difference.audit,
    }


def _serialize_aggregate(aggregate) -> dict:
    fields = (
        ("mean_maps", aggregate.mean_maps),
        ("median_maps", aggregate.median_maps),
        ("ci_lower_maps", aggregate.ci_lower_maps),
        ("ci_upper_maps", aggregate.ci_upper_maps),
    )
    result = {
        field: {
            metric: _matrix_to_json(values[metric])
            for metric in COVARIANCE_METRICS
        }
        for field, values in fields
    }
    result["seed_counts"] = {
        metric: np.asarray(aggregate.seed_counts[metric], dtype=int).tolist()
        for metric in COVARIANCE_METRICS
    }
    result.update(
        {
            "seed_labels": list(aggregate.seed_labels),
            "confidence_level": aggregate.confidence_level,
            "bootstrap_replicates": aggregate.bootstrap_replicates,
            "bootstrap_seed": aggregate.bootstrap_seed,
            "audit": aggregate.audit,
        }
    )
    return result


def analyze_hit_run_manifest(manifest_path: str | Path) -> dict:
    """Validate and analyse multiple target/empty hit runs from a JSON manifest.

    Each target run names one dedicated empty-reference run. The pair must
    share a seed-group label and an identical acquisition-configuration hash.
    Every sample must have at least two independent target seed groups before
    seed-cluster aggregation is attempted.
    """
    path = Path(manifest_path).expanduser().resolve()
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise OSError(f"cannot read hit-run manifest {path}: {exc}") from exc
    try:
        document = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"hit-run manifest {path} is not valid UTF-8 JSON") from exc
    if not isinstance(document, Mapping):
        raise ValueError("hit-run manifest root must be a JSON object")
    if document.get("schema") != _MANIFEST_SCHEMA:
        raise ValueError(f"manifest schema must be {_MANIFEST_SCHEMA!r}")

    evidence_layer = document.get("evidence_layer")
    if not isinstance(evidence_layer, str) or evidence_layer not in {"synthetic", "simulation", "measurement"}:
        raise ValueError("evidence_layer must be 'synthetic', 'simulation' or 'measurement'")
    analysis = _validate_analysis_configuration(document.get("analysis_configuration"))

    raw_runs = document.get("runs")
    if not isinstance(raw_runs, list) or len(raw_runs) < 4:
        raise ValueError("runs must contain at least two target/empty pairs (four run objects)")

    runs_by_id = {}
    input_hashes = []
    used_paths = set()
    for index, raw_run in enumerate(raw_runs):
        context = f"runs[{index}]"
        if not isinstance(raw_run, Mapping):
            raise ValueError(f"{context} must be a JSON object")
        run_id = raw_run.get("run_id")
        sample_id = raw_run.get("sample_id")
        seed_group = raw_run.get("seed_group")
        role = raw_run.get("role")
        for field_name, value in (
            ("run_id", run_id),
            ("sample_id", sample_id),
            ("seed_group", seed_group),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{context}.{field_name} must be a non-empty string")
        if run_id in runs_by_id:
            raise ValueError(f"run_id values must be unique; duplicate {run_id!r}")
        if not isinstance(role, str) or role not in {"target", "empty_reference"}:
            raise ValueError(f"{context}.role must be 'target' or 'empty_reference'")
        config_json, config_hash = _canonical_configuration(
            raw_run.get("acquisition_configuration"), context
        )
        hits_path = _resolve_input_path(path, raw_run.get("hits_csv"), context)
        if str(hits_path) in used_paths:
            raise ValueError(f"each run must use a distinct hits_csv path; duplicate {hits_path}")
        used_paths.add(str(hits_path))
        hits_hash = sha256_file(hits_path)
        input_hashes.append(hits_hash)

        reference_id = raw_run.get("empty_reference_run_id")
        if role == "target":
            if not isinstance(reference_id, str) or not reference_id.strip():
                raise ValueError(f"{context}.empty_reference_run_id is required for target runs")
        elif reference_id is not None:
            raise ValueError(f"{context}.empty_reference_run_id must be omitted for empty references")

        runs_by_id[run_id] = {
            "run_id": run_id,
            "sample_id": sample_id,
            "seed_group": seed_group,
            "role": role,
            "hits_path": hits_path,
            "hits_path_input": raw_run["hits_csv"],
            "hits_sha256": hits_hash,
            "configuration_json": config_json,
            "configuration_sha256": config_hash,
            "empty_reference_run_id": reference_id,
        }

    if len(set(input_hashes)) != len(input_hashes):
        raise ValueError("each run must have a distinct raw hit-file SHA-256; duplicate file contents detected")

    target_runs = [run for run in runs_by_id.values() if run["role"] == "target"]
    empty_runs = {run_id: run for run_id, run in runs_by_id.items() if run["role"] == "empty_reference"}
    if len(target_runs) < 2:
        raise ValueError("at least two target runs are required")

    referenced_empty_ids = []
    sample_seed_groups: dict[str, set[str]] = defaultdict(set)
    for target in target_runs:
        reference_id = target["empty_reference_run_id"]
        if reference_id not in empty_runs:
            raise ValueError(
                f"target run {target['run_id']!r} references unknown/non-empty run {reference_id!r}"
            )
        reference = empty_runs[reference_id]
        if target["seed_group"] != reference["seed_group"]:
            raise ValueError(
                f"target/empty pair {target['run_id']!r}/{reference_id!r} has mismatched seed_group"
            )
        if target["configuration_sha256"] != reference["configuration_sha256"]:
            raise ValueError(
                f"target/empty pair {target['run_id']!r}/{reference_id!r} has mismatched acquisition configuration"
            )
        referenced_empty_ids.append(reference_id)
        if target["seed_group"] in sample_seed_groups[target["sample_id"]]:
            raise ValueError(
                f"sample {target['sample_id']!r} has duplicate target seed_group {target['seed_group']!r}"
            )
        sample_seed_groups[target["sample_id"]].add(target["seed_group"])

    if len(set(referenced_empty_ids)) != len(referenced_empty_ids):
        raise ValueError("each empty-reference run must be matched to exactly one target run")
    if set(referenced_empty_ids) != set(empty_runs):
        raise ValueError("every empty-reference run must be matched to one target run")
    for sample_id, groups in sample_seed_groups.items():
        if len(groups) < 2:
            raise ValueError(f"sample {sample_id!r} requires at least two independent seed groups")

    per_sample_differences = defaultdict(dict)
    run_results = []
    for target in target_runs:
        reference = empty_runs[target["empty_reference_run_id"]]
        reconstruction_config = {
            "plane_z_mm": tuple(analysis["plane_z_mm"]),
            "target_exit_z_mm": analysis["target_exit_z_mm"],
            "x_half_width_mm": analysis["x_half_width_mm"],
            "y_half_width_mm": analysis["y_half_width_mm"],
            "target_offset_x_mm": analysis["target_offset_x_mm"],
            "target_offset_y_mm": analysis["target_offset_y_mm"],
            "duplicate_policy": analysis["duplicate_policy"],
        }
        target_tracks = reconstruct_hit_only_csv(target["hits_path"], **reconstruction_config)
        empty_tracks = reconstruct_hit_only_csv(reference["hits_path"], **reconstruction_config)
        map_config = {
            "x_half_width_mm": analysis["x_half_width_mm"],
            "y_half_width_mm": analysis["y_half_width_mm"],
            "nx": analysis["nx"],
            "ny": analysis["ny"],
            "min_tracks_per_cell": analysis["min_tracks_per_cell"],
        }
        target_maps = covariance_maps(target_tracks, **map_config)
        empty_maps = covariance_maps(empty_tracks, **map_config)
        difference = subtract_empty_covariance_maps(
            target_maps,
            empty_maps,
            min_tracks_in_each_sample=analysis["min_tracks_per_cell"],
        )
        per_sample_differences[target["sample_id"]][target["seed_group"]] = difference

        run_results.append(
            {
                "sample_id": target["sample_id"],
                "seed_group": target["seed_group"],
                "target_run_id": target["run_id"],
                "empty_reference_run_id": reference["run_id"],
                "target_hits_csv": target["hits_path_input"],
                "empty_hits_csv": reference["hits_path_input"],
                "target_hits_sha256": target["hits_sha256"],
                "empty_hits_sha256": reference["hits_sha256"],
                "acquisition_configuration_sha256": target["configuration_sha256"],
                "target_track_count": int(len(target_tracks.features)),
                "empty_track_count": int(len(empty_tracks.features)),
                "target_reconstruction_audit": target_tracks.audit,
                "empty_reconstruction_audit": empty_tracks.audit,
                "difference": _serialize_difference(difference),
            }
        )

    sample_results = {}
    for sample_id, seed_differences in per_sample_differences.items():
        aggregate = aggregate_seed_covariance_differences(
            seed_differences,
            bootstrap_replicates=analysis["bootstrap_replicates"],
            confidence_level=analysis["confidence_level"],
            seed=analysis["bootstrap_seed"],
        )
        sample_results[sample_id] = _serialize_aggregate(aggregate)

    return {
        "schema": "gyroidmcs-hit-run-batch-analysis-1.0",
        "evidence_layer": evidence_layer,
        "manifest_path": str(path),
        "manifest_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "analysis_configuration": analysis,
        "run_count": len(runs_by_id),
        "target_run_count": len(target_runs),
        "empty_reference_run_count": len(empty_runs),
        "run_pairs": run_results,
        "sample_aggregates": sample_results,
        "provenance": {
            "run_inputs": [
                {
                    "run_id": run["run_id"],
                    "role": run["role"],
                    "sample_id": run["sample_id"],
                    "seed_group": run["seed_group"],
                    "hits_csv": run["hits_path_input"],
                    "hits_sha256": run["hits_sha256"],
                    "acquisition_configuration_sha256": run["configuration_sha256"],
                    "empty_reference_run_id": run["empty_reference_run_id"],
                }
                for run in runs_by_id.values()
            ],
            "run_pairing": "Each target is paired to exactly one empty run with the same seed_group and acquisition_configuration_sha256.",
            "reconstruction_columns_used": ["event", "plane", "x_mm", "y_mm"],
            "truth_and_cad_columns_used": False,
        },
        "interpretation_limits": [
            "Every target run is reconstructed independently and paired to a dedicated empty-reference run.",
            "Seed-cluster aggregation treats each target/empty pair as one independent group; tracks are not pooled across runs.",
            "Configuration hashes are exact JSON hashes and only establish declared metadata equality; they do not prove hardware settings were correct.",
            "Only event, plane, x_mm and y_mm enter reconstruction; truth-angle and CAD-path columns are ignored.",
            "The caller declares synthetic, simulation or measurement evidence; the manifest does not independently establish it.",
            "The covariance maps are descriptive hit-derived observables, not a validated material classifier.",
            "Bootstrap intervals describe between-seed-group variability and exclude calibration, detector-response and physical-model uncertainty.",
        ],
    }
