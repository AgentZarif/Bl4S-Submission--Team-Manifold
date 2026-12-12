"""Paired comparisons of nested ray-count convergence across geometries."""

from __future__ import annotations

from itertools import combinations
from typing import Mapping

import numpy as np
from scipy.stats import t


def compare_ray_count_convergence(
    results: Mapping[str, dict],
    *,
    confidence_level: float = 0.95,
) -> dict:
    """Compare geometry convergence results using paired replicate-seed deltas.

    Each input must be the output of :func:`run_ray_count_convergence`.
    The function requires identical ray-count schedules, replicate seeds,
    beam configurations, acceptance settings and ray tolerances. It then
    computes paired geometry-A minus geometry-B differences for every metric
    and ray count.

    Pairing is appropriate only when the source runs were actually generated
    with common random numbers (same beam phase-space draws for matching
    replicate seeds). Matching metadata is checked here, but the caller is
    responsible for having used the same beam-generation implementation.
    """
    if not isinstance(results, Mapping) or len(results) < 2:
        raise ValueError("results must map at least two geometry names to convergence results")
    if not np.isfinite(confidence_level) or not 0.0 < confidence_level < 1.0:
        raise ValueError("confidence_level must lie strictly between 0 and 1")

    names = tuple(results)
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError("geometry names must be non-empty strings")

    first = results[names[0]]
    required = (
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
    if not isinstance(first, dict) or any(key not in first for key in required):
        raise ValueError("each result must be a complete ray-count convergence record")
    if first["schema"] != "gyroidmcs-ray-count-convergence-1.0":
        raise ValueError("unsupported ray-count convergence schema")

    def _compatibility_signature(record: dict) -> tuple:
        if not isinstance(record, dict) or any(key not in record for key in required):
            raise ValueError("each result must be a complete ray-count convergence record")
        if record["schema"] != first["schema"]:
            raise ValueError("all results must use the same convergence schema")
        return (
            tuple(record["ray_count_schedule"]),
            tuple(record["replicate_seeds"]),
            tuple(sorted(record["base_beam_configuration"].items())),
            bool(record["accepted_only"]),
            float(record["locator_tolerance_mm"]),
            float(record["dedup_tolerance_mm"]),
            tuple(record["metrics"]),
        )

    reference_signature = _compatibility_signature(first)
    if len(set(record.get("geometry_sha256") for record in results.values())) != len(results):
        raise ValueError("each geometry result must have a distinct geometry SHA-256")

    for name, record in results.items():
        if _compatibility_signature(record) != reference_signature:
            raise ValueError(
                f"result for {name!r} does not share the ray schedule, replicate seeds, "
                "beam configuration, acceptance, tolerances and metrics"
            )
        if len(record["convergence_curve"]) != len(first["convergence_curve"]):
            raise ValueError(f"result for {name!r} has an inconsistent convergence curve")

    metrics = tuple(first["metrics"])
    schedule = tuple(first["ray_count_schedule"])
    seeds = tuple(first["replicate_seeds"])
    if len(seeds) < 2:
        raise ValueError("paired comparisons require at least two independent replicate seeds")

    geometry_pairs = []
    for name_a, name_b in combinations(names, 2):
        record_a = results[name_a]
        record_b = results[name_b]
        points = []
        for index, ray_count in enumerate(schedule):
            point_a = record_a["convergence_curve"][index]
            point_b = record_b["convergence_curve"][index]
            if point_a.get("requested_rays_per_replicate") != ray_count or point_b.get(
                "requested_rays_per_replicate"
            ) != ray_count:
                raise ValueError("convergence curve order does not match ray_count_schedule")
            rows_a = point_a.get("replicate_estimates", [])
            rows_b = point_b.get("replicate_estimates", [])
            if len(rows_a) != len(seeds) or len(rows_b) != len(seeds):
                raise ValueError("replicate estimate count does not match replicate_seeds")

            metric_differences = {}
            for metric in metrics:
                values = []
                for expected_seed, row_a, row_b in zip(seeds, rows_a, rows_b):
                    if row_a.get("seed") != expected_seed or row_b.get("seed") != expected_seed:
                        raise ValueError("replicate rows are not aligned by the declared seed order")
                    value_a = float(row_a[metric])
                    value_b = float(row_b[metric])
                    if not np.isfinite([value_a, value_b]).all():
                        raise ValueError(f"metric {metric!r} contains a non-finite replicate value")
                    values.append(value_a - value_b)

                delta = np.asarray(values, dtype=float)
                mean = float(np.mean(delta))
                sd = float(np.std(delta, ddof=1))
                sem = sd / np.sqrt(len(delta))
                critical = float(t.ppf((1.0 + confidence_level) / 2.0, df=len(delta) - 1))
                half_width = critical * sem
                metric_differences[metric] = {
                    "geometry_a_minus_geometry_b": mean,
                    "paired_between_seed_sd": sd,
                    "paired_standard_error": float(sem),
                    "confidence_level": float(confidence_level),
                    "t_interval_lower": float(mean - half_width),
                    "t_interval_upper": float(mean + half_width),
                    "paired_replicate_differences": delta.tolist(),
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
