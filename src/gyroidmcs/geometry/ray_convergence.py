"""Nested multi-seed ray-count convergence for CAD path/chord summaries."""

from __future__ import annotations

from dataclasses import replace
from typing import Sequence

import numpy as np
from scipy.stats import t

from gyroidmcs.beam.profiles import BeamConfig, generate_beam
from gyroidmcs.geometry.rays import STLRayTracer


_METRICS = (
    "mean_material_path_mm",
    "mean_chord_count",
    "material_hit_fraction",
    "traced_fraction",
    "nominal_tracker_acceptance_fraction",
)


def _integer(value, name: str, *, minimum: int = 1) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise ValueError(f"{name} must be an integer")
    result = int(value)
    if result < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return result


def _finite_number(value, name: str) -> float:
    if isinstance(value, (bool, np.bool_)) or not isinstance(
        value, (int, float, np.integer, np.floating)
    ):
        raise ValueError(f"{name} must be a finite number")
    number = float(value)
    if not np.isfinite(number):
        raise ValueError(f"{name} must be a finite number")
    return number


def _aggregate_replicates(values: list[float], confidence_level: float) -> dict:
    array = np.asarray(values, dtype=float)
    if array.ndim != 1 or len(array) < 2 or not np.isfinite(array).all():
        raise ValueError("replicate estimates must contain at least two finite values")
    mean = float(np.mean(array))
    standard_deviation = float(np.std(array, ddof=1))
    standard_error = standard_deviation / np.sqrt(len(array))
    critical = float(t.ppf((1.0 + confidence_level) / 2.0, df=len(array) - 1))
    half_width = critical * standard_error
    return {
        "mean_across_replicates": mean,
        "between_seed_standard_deviation": standard_deviation,
        "standard_error_of_mean": float(standard_error),
        "confidence_level": confidence,
        "t_interval_lower": float(mean - half_width),
        "t_interval_upper": float(mean + half_width),
        "replicate_count": int(len(array)),
    }


def run_ray_count_convergence(
    tracer: STLRayTracer,
    beam_config: BeamConfig,
    ray_counts: Sequence[int],
    *,
    n_replicates: int = 5,
    base_seed: int = 202612801,
    accepted_only: bool = True,
    locator_tolerance_mm: float = 1.0e-9,
    dedup_tolerance_mm: float = 1.0e-6,
    confidence_level: float = 0.95,
) -> dict:
    """Trace nested ray prefixes over independent beam seeds and report convergence.

    For each replicate, a single max-size beam is generated and traced once.
    Every requested ray count uses a prefix of that same replicate, so the
    estimates are nested and do not regenerate independent samples at every
    point. Independent replicate seeds are base_seed, base_seed+1, ...

    To compare several geometries with common random numbers, call this
    function for each tracer using the same BeamConfig, ray_counts, replicate
    count and base_seed. The same beam phase-space draws will then be reused
    across geometries.

    Untraced rays are excluded from path/chord means but retained in the
    traced-fraction/acceptance metrics. Valid zero-material rays remain in the
    path and chord means with both observables equal to zero.

    Confidence intervals are Student-t intervals over independent replicate
    estimates. They quantify between-seed Monte Carlo variability only; they
    are not uncertainty intervals for mesh, material, detector or transport
    physics.
    """
    counts = tuple(_integer(value, "ray_counts entry") for value in ray_counts)
    if not counts:
        raise ValueError("ray_counts must contain at least one count")
    if tuple(sorted(set(counts))) != counts:
        raise ValueError("ray_counts must be strictly increasing with no duplicates")

    replicates = _integer(n_replicates, "n_replicates", minimum=2)
    seed = _integer(base_seed, "base_seed", minimum=0)
    confidence = _finite_number(confidence_level, "confidence_level")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence_level must lie strictly between 0 and 1")
    locator_tolerance = _finite_number(locator_tolerance_mm, "locator_tolerance_mm")
    dedup_tolerance = _finite_number(dedup_tolerance_mm, "dedup_tolerance_mm")
    if locator_tolerance < 0:
        raise ValueError("locator_tolerance_mm must be non-negative")
    if dedup_tolerance <= 0:
        raise ValueError("dedup_tolerance_mm must be positive")
    if not isinstance(accepted_only, bool):
        raise ValueError("accepted_only must be boolean")
    if not isinstance(beam_config, BeamConfig):
        raise TypeError("beam_config must be a BeamConfig")
    beam_config.validate()
    if not isinstance(tracer, STLRayTracer):
        raise TypeError("tracer must be an STLRayTracer")

    max_rays = counts[-1]
    replicate_seeds = tuple(seed + index for index in range(replicates))
    per_count: list[dict] = []

    replicate_records: dict[int, list[dict]] = {
        ray_count: [] for ray_count in counts
    }
    for replicate_index, replicate_seed in enumerate(replicate_seeds):
        config = replace(
            beam_config,
            n_rays=max_rays,
            seed=replicate_seed,
        )
        beam = generate_beam(config)
        path_batch = tracer.trace_beam(
            beam,
            accepted_only=accepted_only,
            locator_tolerance_mm=locator_tolerance,
            dedup_tolerance_mm=dedup_tolerance,
        )

        for ray_count in counts:
            traced_mask = path_batch.traced_mask[:ray_count]
            lengths = path_batch.path_lengths_mm[:ray_count][traced_mask]
            chords = path_batch.chord_counts[:ray_count][traced_mask]
            if len(lengths) == 0:
                raise RuntimeError(
                    f"replicate seed {replicate_seed}: no rays were traced "
                    f"at requested prefix length {ray_count}"
                )
            if not np.isfinite(lengths).all() or np.any(lengths < 0):
                raise RuntimeError("traced path lengths must be finite and non-negative")
            if np.any(chords < 0):
                raise RuntimeError("traced chord counts must be non-negative")

            material_hit = lengths > 0.0
            row = {
                "replicate": replicate_index,
                "seed": int(replicate_seed),
                "requested_rays": int(ray_count),
                "traced_rays": int(np.count_nonzero(traced_mask)),
                "untraced_rays": int(ray_count - np.count_nonzero(traced_mask)),
                "mean_material_path_mm": float(np.mean(lengths)),
                "within_replicate_path_sd_mm": (
                    float(np.std(lengths, ddof=1)) if len(lengths) >= 2 else None
                ),
                "mean_chord_count": float(np.mean(chords)),
                "material_hit_fraction": float(np.mean(material_hit)),
                "traced_fraction": float(np.mean(traced_mask)),
                "nominal_tracker_acceptance_fraction": float(
                    np.mean(beam.nominal_tracker_acceptance[:ray_count])
                ),
            }
            replicate_records[ray_count].append(row)

    previous_means: dict[str, float] = {}
    for ray_count in counts:
        replicate_rows = replicate_records[ray_count]
        aggregates = {}
        for metric in _METRICS:
            aggregates[metric] = _aggregate_replicates(
                [row[metric] for row in replicate_rows],
                confidence,
            )
            current_mean = aggregates[metric]["mean_across_replicates"]
            if metric in previous_means:
                previous = previous_means[metric]
                aggregates[metric]["change_from_previous_count"] = current_mean - previous
                aggregates[metric]["relative_change_from_previous_count"] = (
                    (current_mean - previous) / abs(previous)
                    if abs(previous) > 1.0e-15
                    else None
                )
            else:
                aggregates[metric]["change_from_previous_count"] = None
                aggregates[metric]["relative_change_from_previous_count"] = None
            previous_means[metric] = current_mean

        per_count.append(
            {
                "requested_rays_per_replicate": int(ray_count),
                "replicate_estimates": replicate_rows,
                "aggregate": aggregates,
            }
        )

    base_beam_configuration = {
        **beam_config.__dict__,
        "n_rays": max_rays,
        "seed": seed,
    }

    return {
        "schema": "gyroidmcs-ray-count-convergence-1.0",
        "geometry_sha256": tracer.source_sha256,
        "ray_counts_nested": True,
        "same_max_size_beam_prefixes_within_replicate": True,
        "common_random_numbers_across_geometries": (
            "Use identical beam configuration, ray_counts, n_replicates and "
            "base_seed for each geometry tracer."
        ),
        "base_beam_configuration": base_beam_configuration,
        "ray_count_schedule": list(counts),
        "replicate_seeds": list(replicate_seeds),
        "n_replicates": int(replicates),
        "accepted_only": bool(accepted_only),
        "locator_tolerance_mm": locator_tolerance,
        "dedup_tolerance_mm": dedup_tolerance,
        "confidence_level": float(confidence_level),
        "metrics": list(_METRICS),
        "convergence_curve": per_count,
        "interpretation_limits": [
            "This is straight-ray CAD geometry analysis; it does not run MCS transport.",
            "Zero-material rays are included in path and chord summaries as zeros.",
            "Tracker-rejected/untraced rays are excluded from path/chord means but reported in acceptance and traced fractions.",
            "Nested prefixes are correlated across ray counts by design.",
            "Confidence intervals are Student-t intervals over independent seed replicates and quantify Monte Carlo sampling variability only.",
            "Mesh discretization, material, beam model, detector response and physical-model uncertainties are not included.",
            "No universal convergence threshold is imposed; the user must define a tolerance appropriate to the research observable.",
        ],
    }
