"""Paired comparisons of nested ray-count convergence across geometries."""

from __future__ import annotations

import re
from collections.abc import Mapping
from itertools import combinations
from typing import Any

import numpy as np
from scipy.stats import t


_SCHEMA = "gyroidmcs-ray-count-convergence-1.0"
_REQUIRED_KEYS = (
    "schema",
    "geometry_sha256",
    "base_beam_configuration",
    "ray_count_schedule",
    "replicate_seeds",
    "accepted_only",
    "locator_tolerance_mm",
    "dedup_tolerance_mm",
    "metrics",
    "convergence_curve",
)


def _finite_number(value: Any, name: str) -> float:
    if isinstance(value, (bool, np.bool_)) or not isinstance(
        value, (int, float, np.integer, np.floating)
    ):
        raise ValueError(f"{name} must be a finite number")
    number = float(value)
    if not np.isfinite(number):
        raise ValueError(f"{name} must be a finite number")
    return number


def _integer_sequence(value: Any, name: str, *, minimum: int, at_least: int) -> tuple[int, ...]:
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{name} must be a list or tuple of integers")
    if len(value) < at_least:
        raise ValueError(f"{name} must contain at least {at_least} values")
    values: list[int] = []
    for index, item in enumerate(value):
        if isinstance(item, (bool, np.bool_)) or not isinstance(item, (int, np.integer)):
            raise ValueError(f"{name}[{index}] must be an integer")
        integer = int(item)
        if integer < minimum:
            raise ValueError(f"{name}[{index}] must be at least {minimum}")
        values.append(integer)
    if len(set(values)) != len(values):
        raise ValueError(f"{name} must not contain duplicates")
    return tuple(values)


def _freeze_json_value(value: Any, context: str) -> Any:
    """Return a deterministic, comparable representation of JSON-like metadata."""
    if isinstance(value, np.generic):
        value = value.item()
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not np.isfinite(value):
            raise ValueError(f"{context} must not contain non-finite numbers")
        return value
    if isinstance(value, Mapping):
        frozen_items = []
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"{context} keys must be strings")
            frozen_items.append((key, _freeze_json_value(item, context)))
        return tuple(sorted(frozen_items))
    if isinstance(value, (list, tuple)):
        return tuple(_freeze_json_value(item, context) for item in value)
    raise ValueError(f"{context} must contain only JSON-compatible values")


def _validate_result_record(record: Any, name: str) -> dict:
    if not isinstance(record, Mapping):
        raise ValueError(f"result for {name!r} must be a mapping")
    missing = [key for key in _REQUIRED_KEYS if key not in record]
    if missing:
        raise ValueError(f"result for {name!r} is missing required keys: {', '.join(missing)}")
    if record["schema"] != _SCHEMA:
        raise ValueError(f"result for {name!r} uses unsupported schema {record['schema']!r}")

    geometry_hash = record["geometry_sha256"]
    if not isinstance(geometry_hash, str) or re.fullmatch(r"[0-9a-fA-F]{64}", geometry_hash) is None:
        raise ValueError(f"result for {name!r} must contain a 64-character hexadecimal geometry SHA-256")

    beam_configuration = record["base_beam_configuration"]
    if not isinstance(beam_configuration, Mapping) or not beam_configuration:
        raise ValueError(f"result for {name!r} must contain a non-empty base_beam_configuration mapping")
    frozen_beam = _freeze_json_value(beam_configuration, "base_beam_configuration")

    schedule = _integer_sequence(
        record["ray_count_schedule"],
        f"result for {name!r} ray_count_schedule",
        minimum=1,
        at_least=1,
    )
    if tuple(sorted(schedule)) != schedule:
        raise ValueError(f"result for {name!r} ray_count_schedule must be strictly increasing")

    seeds = _integer_sequence(
        record["replicate_seeds"],
        f"result for {name!r} replicate_seeds",
        minimum=0,
        at_least=2,
    )

    declared_rays = record["base_beam_configuration"].get("n_rays")
    if (
        isinstance(declared_rays, (bool, np.bool_))
        or not isinstance(declared_rays, (int, np.integer))
        or int(declared_rays) != schedule[-1]
    ):
        raise ValueError(
            f"result for {name!r} base_beam_configuration.n_rays must equal "
            "the largest ray_count_schedule entry"
        )
    declared_seed = record["base_beam_configuration"].get("seed")
    if (
        isinstance(declared_seed, (bool, np.bool_))
        or not isinstance(declared_seed, (int, np.integer))
        or int(declared_seed) != seeds[0]
    ):
        raise ValueError(
            f"result for {name!r} base_beam_configuration.seed must equal "
            "the first replicate seed"
        )

    if "n_replicates" in record:
        declared_replicates = _integer_sequence(
            [record["n_replicates"]],
            f"result for {name!r} n_replicates",
            minimum=2,
            at_least=1,
        )[0]
        if declared_replicates != len(seeds):
            raise ValueError(f"result for {name!r} n_replicates does not match replicate_seeds")
    if not isinstance(record["accepted_only"], bool):
        raise ValueError(f"result for {name!r} accepted_only must be boolean")

    locator_tolerance = _finite_number(
        record["locator_tolerance_mm"], f"result for {name!r} locator_tolerance_mm"
    )
    dedup_tolerance = _finite_number(
        record["dedup_tolerance_mm"], f"result for {name!r} dedup_tolerance_mm"
    )
    if locator_tolerance < 0:
        raise ValueError(f"result for {name!r} locator_tolerance_mm must be non-negative")
    if dedup_tolerance <= 0:
        raise ValueError(f"result for {name!r} dedup_tolerance_mm must be positive")

    raw_metrics = record["metrics"]
    if not isinstance(raw_metrics, (list, tuple)) or not raw_metrics:
        raise ValueError(f"result for {name!r} metrics must be a non-empty list")
    if any(not isinstance(metric, str) or not metric.strip() for metric in raw_metrics):
        raise ValueError(f"result for {name!r} metric names must be non-empty strings")
    metrics = tuple(raw_metrics)
    if len(set(metrics)) != len(metrics):
        raise ValueError(f"result for {name!r} metrics must not contain duplicates")

    curve = record["convergence_curve"]
    if not isinstance(curve, (list, tuple)) or len(curve) != len(schedule):
        raise ValueError(f"result for {name!r} convergence_curve length must match ray_count_schedule")

    validated_curve = []
    for curve_index, (ray_count, point) in enumerate(zip(schedule, curve)):
        if not isinstance(point, Mapping):
            raise ValueError(f"result for {name!r} convergence_curve[{curve_index}] must be a mapping")
        point_count = point.get("requested_rays_per_replicate")
        if (
            isinstance(point_count, (bool, np.bool_))
            or not isinstance(point_count, (int, np.integer))
            or int(point_count) != ray_count
        ):
            raise ValueError(
                f"result for {name!r} convergence_curve[{curve_index}] does not match "
                "ray_count_schedule order"
            )
        rows = point.get("replicate_estimates")
        if not isinstance(rows, (list, tuple)) or len(rows) != len(seeds):
            raise ValueError(
                f"result for {name!r} convergence_curve[{curve_index}] replicate_estimates "
                "count does not match replicate_seeds"
            )

        validated_rows = []
        for row_index, (expected_seed, row) in enumerate(zip(seeds, rows)):
            if not isinstance(row, Mapping):
                raise ValueError(
                    f"result for {name!r} convergence_curve[{curve_index}] "
                    f"replicate_estimates[{row_index}] must be a mapping"
                )
            row_seed = row.get("seed")
            if (
                isinstance(row_seed, (bool, np.bool_))
                or not isinstance(row_seed, (int, np.integer))
                or int(row_seed) != expected_seed
            ):
                raise ValueError(
                    f"result for {name!r} replicate seed order mismatch at ray count {ray_count}: "
                    f"expected {expected_seed}, found {row.get('seed')!r}"
                )
            values = {}
            for metric in metrics:
                if metric not in row:
                    raise ValueError(
                        f"result for {name!r} replicate row is missing metric {metric!r}"
                    )
                values[metric] = _finite_number(
                    row[metric], f"result for {name!r} metric {metric!r}"
                )
            validated_rows.append(values)
        validated_curve.append(validated_rows)

    return {
        "geometry_sha256": geometry_hash.lower(),
        "beam_configuration": frozen_beam,
        "ray_count_schedule": schedule,
        "replicate_seeds": seeds,
        "accepted_only": record["accepted_only"],
        "locator_tolerance_mm": locator_tolerance,
        "dedup_tolerance_mm": dedup_tolerance,
        "metrics": metrics,
        "curve": validated_curve,
    }


def compare_ray_count_convergence(
    results: Mapping[str, dict],
    *,
    confidence_level: float = 0.95,
) -> dict:
    """Compare geometry convergence results using paired replicate-seed deltas.

    Each input must be the output of :func:`run_ray_count_convergence`.
    The function validates the full nested result structure, then computes
    geometry-A minus geometry-B differences at each ray-count prefix.

    Pairing is appropriate only when the source runs were actually generated
    with common random numbers (same beam phase-space draws for matching
    replicate seeds). Matching metadata is checked here, but the caller
    remains responsible for using the same beam-generation implementation.
    """
    if not isinstance(results, Mapping) or len(results) < 2:
        raise ValueError("results must map at least two geometry names to convergence results")
    if (
        isinstance(confidence_level, (bool, np.bool_))
        or not isinstance(confidence_level, (int, float, np.integer, np.floating))
        or not np.isfinite(confidence_level)
        or not 0.0 < float(confidence_level) < 1.0
    ):
        raise ValueError("confidence_level must lie strictly between 0 and 1")

    names = tuple(results)
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError("geometry names must be non-empty strings")

    validated = {
        name: _validate_result_record(results[name], name)
        for name in names
    }
    first = validated[names[0]]
    signature = (
        first["beam_configuration"],
        first["ray_count_schedule"],
        first["replicate_seeds"],
        first["accepted_only"],
        first["locator_tolerance_mm"],
        first["dedup_tolerance_mm"],
        first["metrics"],
    )

    geometry_hashes = [record["geometry_sha256"] for record in validated.values()]
    if len(set(geometry_hashes)) != len(geometry_hashes):
        raise ValueError("each geometry result must have a distinct geometry SHA-256")

    for name, record in validated.items():
        candidate_signature = (
            record["beam_configuration"],
            record["ray_count_schedule"],
            record["replicate_seeds"],
            record["accepted_only"],
            record["locator_tolerance_mm"],
            record["dedup_tolerance_mm"],
            record["metrics"],
        )
        if candidate_signature != signature:
            raise ValueError(
                f"result for {name!r} does not share the ray schedule, replicate seeds, "
                "beam configuration, acceptance, tolerances and metrics"
            )

    metrics = first["metrics"]
    schedule = first["ray_count_schedule"]
    seeds = first["replicate_seeds"]

    geometry_pairs = []
    for name_a, name_b in combinations(names, 2):
        record_a = validated[name_a]
        record_b = validated[name_b]
        points = []
        for count_index, ray_count in enumerate(schedule):
            metric_differences = {}
            for metric in metrics:
                deltas = np.asarray(
                    [
                        row_a[metric] - row_b[metric]
                        for row_a, row_b in zip(
                            record_a["curve"][count_index],
                            record_b["curve"][count_index],
                        )
                    ],
                    dtype=float,
                )
                mean = float(np.mean(deltas))
                sd = float(np.std(deltas, ddof=1))
                sem = sd / np.sqrt(len(deltas))
                critical = float(
                    t.ppf((1.0 + float(confidence_level)) / 2.0, df=len(deltas) - 1)
                )
                half_width = critical * sem
                metric_differences[metric] = {
                    "geometry_a_minus_geometry_b": mean,
                    "paired_between_seed_sd": sd,
                    "paired_standard_error": float(sem),
                    "confidence_level": float(confidence_level),
                    "t_interval_lower": float(mean - half_width),
                    "t_interval_upper": float(mean + half_width),
                    "paired_replicate_differences": deltas.tolist(),
                }

            points.append(
                {
                    "requested_rays_per_replicate": int(ray_count),
                    "metrics": metric_differences,
                }
            )

        geometry_pairs.append(
            {
                "geometry_a": name_a,
                "geometry_a_sha256": record_a["geometry_sha256"],
                "geometry_b": name_b,
                "geometry_b_sha256": record_b["geometry_sha256"],
                "paired_convergence": points,
            }
        )

    return {
        "schema": "gyroidmcs-paired-ray-convergence-comparison-1.0",
        "geometry_names": list(names),
        "ray_count_schedule": list(schedule),
        "replicate_seeds": list(seeds),
        "n_replicates": len(seeds),
        "confidence_level": float(confidence_level),
        "pairing": "Paired by replicate seed; requires common random numbers across geometries.",
        "uncertainty_scope": (
            "Student-t intervals quantify between-seed variability of paired differences only."
        ),
        "interpretation_limits": [
            "This compares straight-ray CAD geometry summaries, not MCS transport or detector performance.",
            "Pairing reduces variation from shared beam phase-space draws but does not remove geometry or model uncertainty.",
            "The caller must ensure that each input was generated with identical beam draws for matching replicate seeds.",
            "A confidence interval containing zero is not proof of equivalence.",
        ],
        "geometry_pairs": geometry_pairs,
    }
