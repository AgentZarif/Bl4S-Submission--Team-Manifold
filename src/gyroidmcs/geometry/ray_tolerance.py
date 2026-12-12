"""Sensitivity analysis for VTK ray-intersection tolerances.

This module tests numerical stability of straight-ray CAD intersections. It
does not modify the STL, estimate mesh-welding topology, or model MCS physics.
"""

from __future__ import annotations

from dataclasses import asdict, replace
from typing import Sequence

import numpy as np
from scipy.stats import t

from gyroidmcs.beam.profiles import BeamConfig, generate_beam
from gyroidmcs.geometry.rays import OddIntersectionError, STLRayTracer


_METRICS = (
    "mean_material_path_mm",
    "median_material_path_mm",
    "q95_material_path_mm",
    "mean_chord_count",
    "material_hit_fraction",
    "odd_intersection_fraction",
    "valid_fraction_of_attempted_rays",
    "valid_fraction_of_generated_rays",
    "nominal_tracker_acceptance_fraction",
)


def _integer(value: int, name: str, minimum: int = 1) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise ValueError(f"{name} must be an integer")
    number = int(value)
    if number < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return number


def _aggregate(values: Sequence[float | None], confidence_level: float) -> dict:
    finite_values = []
    for index, value in enumerate(values):
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)):
            raise ValueError(f"replicate estimate {index} must be finite or None")
        number = float(value)
        if not np.isfinite(number):
            raise ValueError(f"replicate estimate {index} must be finite or None")
        finite_values.append(number)

    array = np.asarray(finite_values, dtype=float)
    summary = {
        "mean_across_replicates": None,
        "between_seed_standard_deviation": None,
        "standard_error_of_mean": None,
        "confidence_level": float(confidence_level),
        "t_interval_lower": None,
        "t_interval_upper": None,
        "replicate_count": len(array),
        "requested_replicate_count": len(values),
    }
    if len(array) == 0:
        return summary

    mean = float(np.mean(array))
    summary["mean_across_replicates"] = mean
    if len(array) < 2:
        return summary

    sd = float(np.std(array, ddof=1))
    sem = sd / np.sqrt(len(array))
    critical = float(t.ppf((1.0 + confidence_level) / 2.0, df=len(array) - 1))
    half_width = critical * sem
    summary.update(
        {
            "between_seed_standard_deviation": sd,
            "standard_error_of_mean": float(sem),
            "t_interval_lower": float(mean - half_width),
            "t_interval_upper": float(mean + half_width),
        }
    )
    return summary


def _validate_tolerance_pairs(tolerance_pairs: Sequence[Sequence[float]]) -> tuple[tuple[float, float], ...]:
    try:
        pairs = tuple(tolerance_pairs)
    except TypeError as exc:
        raise ValueError("tolerance_pairs must be a sequence of (locator, deduplication) pairs") from exc
    if not pairs:
        raise ValueError("tolerance_pairs must contain at least one pair")

    validated: list[tuple[float, float]] = []
    for index, pair in enumerate(pairs):
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError(
                f"tolerance_pairs[{index}] must contain locator and deduplication tolerances"
            )
        values = []
        for value, name in zip(pair, ("locator_tolerance_mm", "dedup_tolerance_mm")):
            if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)):
                raise ValueError(f"{name} must be a finite number")
            number = float(value)
            if not np.isfinite(number):
                raise ValueError(f"{name} must be a finite number")
            values.append(number)
        locator, dedup = values
        if locator < 0:
            raise ValueError("locator_tolerance_mm must be non-negative")
        if dedup <= 0:
            raise ValueError("dedup_tolerance_mm must be positive")
        validated.append((locator, dedup))

    if len(set(validated)) != len(validated):
        raise ValueError("tolerance_pairs must not contain duplicates")
    return tuple(validated)


def _trace_one_replicate(
    tracer: STLRayTracer,
    beam,
    locator_tolerance_mm: float,
    dedup_tolerance_mm: float,
    *,
    accepted_only: bool,
    max_failed_indices: int = 50,
) -> dict:
    x = np.asarray(beam.x_entry_mm, dtype=float)
    y = np.asarray(beam.y_entry_mm, dtype=float)
    tx = np.asarray(beam.tx, dtype=float)
    ty = np.asarray(beam.ty, dtype=float)
    acceptance = np.asarray(beam.nominal_tracker_acceptance, dtype=bool)
    if not (x.ndim == y.ndim == tx.ndim == ty.ndim == acceptance.ndim == 1):
        raise ValueError("beam arrays must all be one-dimensional")
    if not (len(x) == len(y) == len(tx) == len(ty) == len(acceptance)):
        raise ValueError("beam arrays must have equal lengths")
    if not all(np.isfinite(array).all() for array in (x, y, tx, ty)):
        raise ValueError("beam coordinates and slopes must be finite")

    try:
        z_entry = float(beam.configuration["target_entry_z_mm"])
        z_exit = float(beam.configuration["target_exit_z_mm"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("beam configuration must include target entry and exit z positions") from exc
    if not np.isfinite([z_entry, z_exit]).all() or z_exit <= z_entry:
        raise ValueError("beam target z planes must be finite and downstream ordered")

    attempted = acceptance if accepted_only else np.ones(len(x), dtype=bool)
    indices = np.flatnonzero(attempted)
    if len(indices) == 0:
        raise RuntimeError("no rays satisfy the requested tracing/acceptance policy")

    dz = z_exit - z_entry
    path_lengths: list[float] = []
    chord_counts: list[int] = []
    failed_indices: list[int] = []
    failed_count = 0

    for index in indices:
        start = (float(x[index]), float(y[index]), z_entry)
        end = (
            float(x[index] + tx[index] * dz),
            float(y[index] + ty[index] * dz),
            z_exit,
        )
        try:
            path = tracer.trace_segment(
                start,
                end,
                locator_tolerance_mm=locator_tolerance_mm,
                dedup_tolerance_mm=dedup_tolerance_mm,
            )
        except OddIntersectionError:
            failed_count += 1
            if len(failed_indices) < max_failed_indices:
                failed_indices.append(int(index))
            continue

        if not np.isfinite(path.total_path_mm) or path.total_path_mm < 0:
            raise RuntimeError(f"ray {index}: tracer returned an invalid material path")
        if path.chord_count < 0:
            raise RuntimeError(f"ray {index}: tracer returned a negative chord count")
        path_lengths.append(float(path.total_path_mm))
        chord_counts.append(int(path.chord_count))

    attempted_count = int(len(indices))
    valid_count = len(path_lengths)
    paths = np.asarray(path_lengths, dtype=float)
    chords = np.asarray(chord_counts, dtype=float)
    if valid_count:
        mean_path = float(np.mean(paths))
        median_path = float(np.median(paths))
        q95_path = float(np.quantile(paths, 0.95))
        mean_chords = float(np.mean(chords))
        material_hit_fraction = float(np.mean(paths > 0.0))
    else:
        # All attempted rays failed intersection validation. Preserve the
        # failure counts; path/chord observables are undefined, not zero.
        mean_path = median_path = q95_path = mean_chords = material_hit_fraction = None

    return {
        "generated_rays": int(len(x)),
        "nominally_accepted_rays": int(np.count_nonzero(acceptance)),
        "attempted_rays": attempted_count,
        "valid_rays": int(valid_count),
        "odd_intersection_failures": int(failed_count),
        "first_failed_ray_indices": failed_indices,
        "failed_ray_index_list_truncated": failed_count > len(failed_indices),
        "mean_material_path_mm": mean_path,
        "median_material_path_mm": median_path,
        "q95_material_path_mm": q95_path,
        "mean_chord_count": mean_chords,
        "material_hit_fraction": material_hit_fraction,
        "odd_intersection_fraction": float(failed_count / attempted_count),
        "valid_fraction_of_attempted_rays": float(valid_count / attempted_count),
        "valid_fraction_of_generated_rays": float(valid_count / len(x)),
        "nominal_tracker_acceptance_fraction": float(np.mean(acceptance)),
    }


def run_ray_tolerance_sensitivity(
    tracer: STLRayTracer,
    beam_config: BeamConfig,
    tolerance_pairs: Sequence[Sequence[float]],
    *,
    n_replicates: int = 3,
    base_seed: int = 202612901,
    accepted_only: bool = True,
    confidence_level: float = 0.95,
) -> dict:
    """Measure ray-summary stability over locator/deduplication tolerances.

    Every tolerance pair is evaluated on the same generated beam within each
    seed replicate. Independent seed replicates quantify between-seed
    variability. Odd-intersection failures are counted and reported rather
    than silently dropping a ray or aborting the entire scan.

    The first tolerance pair is the reference for paired per-seed differences.
    The researcher must inspect both path/chord changes and failure fractions;
    the smallest tolerance is not automatically the correct tolerance.

    This is straight-ray CAD sensitivity analysis. It does not alter the STL,
    compute topology under vertex welding, simulate MCS transport, or quantify
    detector/measurement uncertainty.
    """
    pairs = _validate_tolerance_pairs(tolerance_pairs)
    replicates = _integer(n_replicates, "n_replicates", minimum=2)
    seed = _integer(base_seed, "base_seed", minimum=0)
    if not isinstance(accepted_only, bool):
        raise ValueError("accepted_only must be boolean")
    if (
        isinstance(confidence_level, bool)
        or not isinstance(confidence_level, (int, float, np.integer, np.floating))
        or not np.isfinite(confidence_level)
        or not 0.0 < float(confidence_level) < 1.0
    ):
        raise ValueError("confidence_level must lie strictly between 0 and 1")

    if not isinstance(beam_config, BeamConfig):
        raise TypeError("beam_config must be a BeamConfig")
    beam_config.validate()

    replicate_seeds = tuple(seed + index for index in range(replicates))
    per_pair: list[dict] = []
    values_by_pair: list[dict[str, list[float | None]]] = [
        {metric: [] for metric in _METRICS} for _ in pairs
    ]

    for replicate_index, replicate_seed in enumerate(replicate_seeds):
        config = replace(beam_config, seed=replicate_seed)
        beam = generate_beam(config)
        replicate_records = []

        for pair_index, (locator_tolerance, dedup_tolerance) in enumerate(pairs):
            record = _trace_one_replicate(
                tracer,
                beam,
                locator_tolerance,
                dedup_tolerance,
                accepted_only=accepted_only,
            )
            record.update(
                {
                    "replicate": int(replicate_index),
                    "seed": int(replicate_seed),
                    "locator_tolerance_mm": float(locator_tolerance),
                    "dedup_tolerance_mm": float(dedup_tolerance),
                }
            )
            replicate_records.append(record)
            for metric in _METRICS:
                value = record[metric]
                values_by_pair[pair_index][metric].append(
                    None if value is None else float(value)
                )

        per_pair.append(
            {
                "replicate": int(replicate_index),
                "seed": int(replicate_seed),
                "tolerance_results": replicate_records,
            }
        )

    summaries = []
    for pair_index, pair in enumerate(pairs):
        metrics = {
            metric: _aggregate(values_by_pair[pair_index][metric], float(confidence_level))
            for metric in _METRICS
        }
        summaries.append(
            {
                "locator_tolerance_mm": float(pair[0]),
                "dedup_tolerance_mm": float(pair[1]),
                "aggregate": metrics,
            }
        )

    reference_values = values_by_pair[0]
    paired_comparisons = []
    for pair_index in range(1, len(pairs)):
        pair_differences = {}
        for metric in _METRICS:
            candidate_values = values_by_pair[pair_index][metric]
            reference_metric_values = reference_values[metric]
            deltas = [
                None if candidate is None or reference is None else candidate - reference
                for candidate, reference in zip(candidate_values, reference_metric_values)
            ]
            pair_differences[metric] = {
                **_aggregate(deltas, float(confidence_level)),
                "paired_differences_by_seed": deltas,
                "sign_convention": "candidate tolerance pair minus first/reference tolerance pair",
            }
        paired_comparisons.append(
            {
                "reference_tolerance_pair_index": 0,
                "candidate_tolerance_pair_index": int(pair_index),
                "reference_locator_tolerance_mm": float(pairs[0][0]),
                "reference_dedup_tolerance_mm": float(pairs[0][1]),
                "candidate_locator_tolerance_mm": float(pairs[pair_index][0]),
                "candidate_dedup_tolerance_mm": float(pairs[pair_index][1]),
                "metrics": pair_differences,
            }
        )

    beam_configuration = asdict(beam_config)
    beam_configuration["seed"] = seed

    return {
        "schema": "gyroidmcs-ray-tolerance-sensitivity-1.0",
        "geometry_sha256": tracer.source_sha256,
        "geometry_source": str(tracer.source_path),
        "geometry_transform": {
            "rotation": np.asarray(tracer.rotation, dtype=float).tolist(),
            "centre_mm": np.asarray(tracer.centre_mm, dtype=float).tolist(),
            "translation_mm": np.asarray(tracer.translation_mm, dtype=float).tolist(),
        },
        "beam_configuration": beam_configuration,
        "ray_count_per_replicate": int(beam_config.n_rays),
        "replicate_seeds": list(replicate_seeds),
        "n_replicates": int(replicates),
        "accepted_only": accepted_only,
        "tolerance_pairs": [
            {
                "index": int(index),
                "locator_tolerance_mm": float(pair[0]),
                "dedup_tolerance_mm": float(pair[1]),
            }
            for index, pair in enumerate(pairs)
        ],
        "metrics": list(_METRICS),
        "per_tolerance_summary": summaries,
        "paired_comparisons_to_first_tolerance": paired_comparisons,
        "replicate_records": per_pair,
        "interpretation_limits": [
            "Each tolerance pair is evaluated on identical beam draws within a replicate seed.",
            "Paired intervals quantify between-seed variation of the difference, not uncertainty from all possible rays.",
            "Odd-intersection failures are counted; a reported path summary uses only valid traced rays.",
            "A small failure fraction does not prove every ray is correct; inspect failed ray IDs and path-summary stability.",
            "The smallest tolerance is not automatically best: compare deduplication behavior and numerical stability.",
            "The tolerance scan does not weld mesh vertices or test solid/void topology.",
            "This is straight-ray CAD analysis, not MCS transport or detector-level validation.",
            "Material, beam-model, detector-response, alignment and physical-model uncertainties are excluded.",
        ],
    }
