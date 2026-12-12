"""Manifest-driven paired ray-count comparisons across multiple STL geometries."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

from gyroidmcs.beam.profiles import BeamConfig
from gyroidmcs.geometry.ray_comparison import compare_ray_count_convergence
from gyroidmcs.geometry.ray_convergence import run_ray_count_convergence
from gyroidmcs.geometry.rays import STLRayTracer
from gyroidmcs.geometry.stl import sha256_file


_MANIFEST_SCHEMA = "gyroidmcs-ray-comparison-manifest-1.0"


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


def _vector3(value: Any, name: str) -> tuple[float, float, float]:
    try:
        array = np.asarray(value, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must contain three finite numbers") from exc
    if array.shape != (3,) or not np.isfinite(array).all():
        raise ValueError(f"{name} must contain three finite numbers")
    return tuple(float(item) for item in array)


def _rotation3(value: Any, name: str) -> np.ndarray:
    try:
        rotation = np.asarray(value, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite 3x3 rotation matrix") from exc
    if rotation.shape != (3, 3) or not np.isfinite(rotation).all():
        raise ValueError(f"{name} must be a finite 3x3 rotation matrix")
    if not np.allclose(rotation.T @ rotation, np.eye(3), atol=1.0e-8):
        raise ValueError(f"{name} must be orthogonal")
    if not np.isclose(np.linalg.det(rotation), 1.0, atol=1.0e-8):
        raise ValueError(f"{name} must have determinant +1")
    return rotation


def _load_manifest(path: Path) -> tuple[dict, bytes]:
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise OSError(f"cannot read comparison manifest {path}: {exc}") from exc
    try:
        document = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"comparison manifest {path} is not valid UTF-8 JSON") from exc
    if not isinstance(document, Mapping):
        raise ValueError("comparison manifest root must be a JSON object")
    if document.get("schema") != _MANIFEST_SCHEMA:
        raise ValueError(f"manifest schema must be {_MANIFEST_SCHEMA!r}")
    return dict(document), raw_bytes


def run_ray_comparison_manifest(manifest_path: str | Path) -> dict:
    """Run nested, common-random-number ray convergence from a JSON manifest.

    STL paths are resolved relative to the manifest file, making the manifest
    relocatable when its referenced geometry files are moved with it. Every
    geometry receives identical generated beam draws for matching replicate
    seeds, ray-count prefixes and ray-tracing tolerances.
    """
    path = Path(manifest_path).expanduser().resolve()
    document, raw_bytes = _load_manifest(path)

    schedule_value = document.get("ray_count_schedule")
    if not isinstance(schedule_value, list) or not schedule_value:
        raise ValueError("ray_count_schedule must be a non-empty list of positive integers")
    schedule = tuple(
        _integer(value, f"ray_count_schedule[{index}]", minimum=1)
        for index, value in enumerate(schedule_value)
    )
    if tuple(sorted(set(schedule))) != schedule:
        raise ValueError("ray_count_schedule must be strictly increasing with no duplicates")

    replicate_count = _integer(document.get("n_replicates"), "n_replicates", minimum=2)
    base_seed = _integer(document.get("base_seed"), "base_seed", minimum=0)
    confidence_level = _finite_number(
        document.get("confidence_level", 0.95), "confidence_level"
    )
    if not 0.0 < confidence_level < 1.0:
        raise ValueError("confidence_level must lie strictly between 0 and 1")
    accepted_only = document.get("accepted_only", True)
    if not isinstance(accepted_only, bool):
        raise ValueError("accepted_only must be boolean")
    locator_tolerance = _finite_number(
        document.get("locator_tolerance_mm", 1.0e-9), "locator_tolerance_mm"
    )
    dedup_tolerance = _finite_number(
        document.get("dedup_tolerance_mm", 1.0e-6), "dedup_tolerance_mm"
    )
    if locator_tolerance < 0:
        raise ValueError("locator_tolerance_mm must be non-negative")
    if dedup_tolerance <= 0:
        raise ValueError("dedup_tolerance_mm must be positive")

    beam_values = document.get("beam_configuration")
    if not isinstance(beam_values, Mapping):
        raise ValueError("beam_configuration must be a JSON object")
    beam_values = dict(beam_values)
    allowed_beam_fields = set(BeamConfig.__dataclass_fields__)
    unknown_fields = sorted(set(beam_values) - allowed_beam_fields)
    if unknown_fields:
        raise ValueError(f"unknown beam_configuration fields: {', '.join(unknown_fields)}")
    max_rays = schedule[-1]
    if "n_rays" in beam_values and _integer(
        beam_values["n_rays"], "beam_configuration.n_rays", minimum=1
    ) != max_rays:
        raise ValueError("beam_configuration.n_rays must equal max(ray_count_schedule)")
    if "seed" in beam_values and _integer(
        beam_values["seed"], "beam_configuration.seed", minimum=0
    ) != base_seed:
        raise ValueError("beam_configuration.seed must equal base_seed")
    if "tracker_z_mm" in beam_values:
        try:
            beam_values["tracker_z_mm"] = tuple(beam_values["tracker_z_mm"])
        except TypeError as exc:
            raise ValueError("beam_configuration.tracker_z_mm must contain six positions") from exc
    beam_values.update({"n_rays": max_rays, "seed": base_seed})
    try:
        beam_config = BeamConfig(**beam_values)
    except TypeError as exc:
        raise ValueError(f"invalid beam_configuration: {exc}") from exc
    beam_config.validate()

    geometry_specs = document.get("geometries")
    if not isinstance(geometry_specs, list) or len(geometry_specs) < 2:
        raise ValueError("geometries must contain at least two geometry objects")

    resolved_geometries = []
    names = []
    hashes = []
    for index, specification in enumerate(geometry_specs):
        if not isinstance(specification, Mapping):
            raise ValueError(f"geometries[{index}] must be a JSON object")
        name = specification.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"geometries[{index}].name must be a non-empty string")
        if name in names:
            raise ValueError(f"geometry names must be unique; duplicate name {name!r}")
        stl_value = specification.get("stl")
        if not isinstance(stl_value, str) or not stl_value.strip():
            raise ValueError(f"geometries[{index}].stl must be a non-empty path")
        stl_input = Path(stl_value).expanduser()
        stl_path = stl_input.resolve() if stl_input.is_absolute() else (path.parent / stl_input).resolve()
        if not stl_path.is_file():
            raise ValueError(f"geometry {name!r} STL file does not exist: {stl_path}")

        centre = _vector3(specification.get("centre_mm"), f"geometries[{index}].centre_mm")
        translation = _vector3(
            specification.get("translation_mm", (0.0, 0.0, 0.0)),
            f"geometries[{index}].translation_mm",
        )
        rotation = _rotation3(
            specification.get("rotation", np.eye(3).tolist()),
            f"geometries[{index}].rotation",
        )
        geometry_hash = sha256_file(stl_path)
        names.append(name)
        hashes.append(geometry_hash)
        resolved_geometries.append(
            {
                "name": name,
                "stl_input": stl_value,
                "stl_path": stl_path,
                "geometry_sha256": geometry_hash,
                "centre_mm": centre,
                "translation_mm": translation,
                "rotation": rotation,
            }
        )

    if len(set(hashes)) != len(hashes):
        raise ValueError("each geometry must reference an STL with a distinct SHA-256")

    geometry_results = {}
    geometry_manifest = []
    for geometry in resolved_geometries:
        tracer = STLRayTracer.from_stl(
            geometry["stl_path"],
            centre_mm=geometry["centre_mm"],
            translation_mm=geometry["translation_mm"],
            rotation=geometry["rotation"],
        )
        result = run_ray_count_convergence(
            tracer,
            beam_config,
            schedule,
            n_replicates=replicate_count,
            base_seed=base_seed,
            accepted_only=accepted_only,
            locator_tolerance_mm=locator_tolerance,
            dedup_tolerance_mm=dedup_tolerance,
            confidence_level=confidence_level,
        )
        geometry_results[geometry["name"]] = result
        geometry_manifest.append(
            {
                "name": geometry["name"],
                "stl": geometry["stl_input"],
                "geometry_sha256": geometry["geometry_sha256"],
                "centre_mm": list(geometry["centre_mm"]),
                "translation_mm": list(geometry["translation_mm"]),
                "rotation": geometry["rotation"].tolist(),
            }
        )

    comparison = compare_ray_count_convergence(
        geometry_results,
        confidence_level=confidence_level,
    )
    return {
        "schema": "gyroidmcs-ray-comparison-batch-1.0",
        "evidence_layer": "cad",
        "manifest_path": str(path),
        "manifest_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "beam_configuration": asdict(beam_config),
        "ray_count_schedule": list(schedule),
        "n_replicates": replicate_count,
        "replicate_seeds": [base_seed + index for index in range(replicate_count)],
        "accepted_only": accepted_only,
        "locator_tolerance_mm": locator_tolerance,
        "dedup_tolerance_mm": dedup_tolerance,
        "geometries": geometry_manifest,
        "geometry_results": geometry_results,
        "paired_comparison": comparison,
        "interpretation_limits": [
            "All results are straight-ray CAD geometry summaries, not MCS transport or detector measurements.",
            "Common random numbers reduce Monte Carlo variation in paired comparisons but do not remove model uncertainty.",
            "Confidence intervals describe between-seed variability only.",
            "The manifest records the beam and geometry transforms; users must also preserve the referenced STL files.",
            "This workflow does not establish material classification performance or physical facility feasibility.",
        ],
    }
