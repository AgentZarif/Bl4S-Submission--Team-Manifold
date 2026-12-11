"""Spatial covariance observables from reconstructed hit-only tracks."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np
import numpy.typing as npt

from gyroidmcs.detector.reconstruction import TrackBatch

COVARIANCE_METRICS = (
    "var_dx_exit_mm2",
    "cov_dx_exit_dtheta_x_mm_mrad",
    "var_dtheta_x_mrad2",
    "var_dy_exit_mm2",
    "cov_dy_exit_dtheta_y_mm_mrad",
    "var_dtheta_y_mrad2",
)


@dataclass(frozen=True)
class CovarianceMapSet:
    """Per-cell covariance maps and track counts."""

    maps: Mapping[str, npt.NDArray[np.float64]]
    track_counts: npt.NDArray[np.int64]
    x_half_width_mm: float
    y_half_width_mm: float
    nx: int
    ny: int
    min_tracks_per_cell: int


@dataclass(frozen=True)
class CovarianceDifference:
    """Target-minus-empty covariance maps with a shared validity mask."""

    maps: Mapping[str, npt.NDArray[np.float64]]
    valid_mask: npt.NDArray[np.bool_]
    target_counts: npt.NDArray[np.int64]
    empty_counts: npt.NDArray[np.int64]
    audit: dict


def covariance_maps(
    tracks: TrackBatch | npt.ArrayLike,
    *,
    x_half_width_mm: float = 8.0,
    y_half_width_mm: float = 4.0,
    nx: int = 16,
    ny: int = 8,
    min_tracks_per_cell: int = 10,
) -> CovarianceMapSet:
    """Compute per-cell sample variances and position-angle covariances.

    Input feature columns must follow TrackBatch's documented six-feature
    order. Only reconstructed positions/displacements/angles enter these
    observables. The routine has no access to CAD path or truth columns.
    """
    features = (
        tracks.features
        if isinstance(tracks, TrackBatch)
        else np.asarray(tracks, dtype=float)
    )
    features = np.asarray(features, dtype=float)
    if features.ndim != 2 or features.shape[1] != 6:
        raise ValueError("tracks must have shape (n, 6)")
    if not np.isfinite(features).all():
        raise ValueError("track features must be finite")
    if not np.isfinite([x_half_width_mm, y_half_width_mm]).all():
        raise ValueError("analysis-window half-widths must be finite")
    if x_half_width_mm <= 0 or y_half_width_mm <= 0:
        raise ValueError("analysis-window half-widths must be positive")
    if nx <= 0 or ny <= 0:
        raise ValueError("nx and ny must be positive")
    if min_tracks_per_cell < 2:
        raise ValueError("min_tracks_per_cell must be at least 2")

    maps = {
        name: np.full((nx, ny), np.nan, dtype=float)
        for name in COVARIANCE_METRICS
    }
    counts = np.zeros((nx, ny), dtype=np.int64)

    if len(features) == 0:
        return CovarianceMapSet(
            maps=maps,
            track_counts=counts,
            x_half_width_mm=float(x_half_width_mm),
            y_half_width_mm=float(y_half_width_mm),
            nx=int(nx),
            ny=int(ny),
            min_tracks_per_cell=int(min_tracks_per_cell),
        )

    x0 = features[:, 0]
    y0 = features[:, 1]
    ix = np.floor((x0 + x_half_width_mm) * nx / (2.0 * x_half_width_mm)).astype(int)
    iy = np.floor((y0 + y_half_width_mm) * ny / (2.0 * y_half_width_mm)).astype(int)
    inside = (
        (x0 >= -x_half_width_mm)
        & (x0 < x_half_width_mm)
        & (y0 >= -y_half_width_mm)
        & (y0 < y_half_width_mm)
        & (ix >= 0)
        & (ix < nx)
        & (iy >= 0)
        & (iy < ny)
    )
    features = features[inside]
    ix = ix[inside]
    iy = iy[inside]

    for i in range(nx):
        for j in range(ny):
            selected = features[(ix == i) & (iy == j)]
            count = len(selected)
            counts[i, j] = count
            if count < min_tracks_per_cell:
                continue

            dx = selected[:, 2]
            dy = selected[:, 3]
            dtheta_x = selected[:, 4]
            dtheta_y = selected[:, 5]

            maps["var_dx_exit_mm2"][i, j] = float(np.var(dx, ddof=1))
            maps["cov_dx_exit_dtheta_x_mm_mrad"][i, j] = float(
                np.cov(dx, dtheta_x, ddof=1)[0, 1]
            )
            maps["var_dtheta_x_mrad2"][i, j] = float(
                np.var(dtheta_x, ddof=1)
            )
            maps["var_dy_exit_mm2"][i, j] = float(np.var(dy, ddof=1))
            maps["cov_dy_exit_dtheta_y_mm_mrad"][i, j] = float(
                np.cov(dy, dtheta_y, ddof=1)[0, 1]
            )
            maps["var_dtheta_y_mrad2"][i, j] = float(
                np.var(dtheta_y, ddof=1)
            )

    return CovarianceMapSet(
        maps=maps,
        track_counts=counts,
        x_half_width_mm=float(x_half_width_mm),
        y_half_width_mm=float(y_half_width_mm),
        nx=int(nx),
        ny=int(ny),
        min_tracks_per_cell=int(min_tracks_per_cell),
    )


def subtract_empty_covariance_maps(
    target: CovarianceMapSet,
    empty: CovarianceMapSet,
    *,
    min_tracks_in_each_sample: int | None = None,
) -> CovarianceDifference:
    """Subtract matched empty maps using cells meeting both occupancy limits."""
    settings = (
        target.x_half_width_mm == empty.x_half_width_mm
        and target.y_half_width_mm == empty.y_half_width_mm
        and target.nx == empty.nx
        and target.ny == empty.ny
    )
    if not settings:
        raise ValueError("target and empty covariance-map grids must match")

    required = (
        min_tracks_in_each_sample
        if min_tracks_in_each_sample is not None
        else max(target.min_tracks_per_cell, empty.min_tracks_per_cell)
    )
    if required < 2:
        raise ValueError("min_tracks_in_each_sample must be at least 2")

    valid = (
        (target.track_counts >= required)
        & (empty.track_counts >= required)
    )
    difference = {}
    for metric in COVARIANCE_METRICS:
        target_map = np.asarray(target.maps[metric], dtype=float)
        empty_map = np.asarray(empty.maps[metric], dtype=float)
        if target_map.shape != (target.nx, target.ny) or empty_map.shape != (
            target.nx,
            target.ny,
        ):
            raise ValueError(f"{metric}: map shape does not match grid metadata")
        metric_valid = valid & np.isfinite(target_map) & np.isfinite(empty_map)
        output = np.full((target.nx, target.ny), np.nan, dtype=float)
        output[metric_valid] = target_map[metric_valid] - empty_map[metric_valid]
        difference[metric] = output

    return CovarianceDifference(
        maps=difference,
        valid_mask=valid,
        target_counts=target.track_counts.copy(),
        empty_counts=empty.track_counts.copy(),
        audit={
            "min_tracks_in_each_sample": int(required),
            "valid_cell_count": int(np.count_nonzero(valid)),
            "total_target_tracks_in_grid": int(np.sum(target.track_counts)),
            "total_empty_tracks_in_grid": int(np.sum(empty.track_counts)),
            "aggregation": "target sample covariance minus matched empty sample covariance",
            "input_evidence": "reconstructed detector hits only",
        },
    )



@dataclass(frozen=True)
class SeedCovarianceAggregate:
    """Equal-seed aggregate maps and seed-cluster bootstrap intervals."""

    mean_maps: Mapping[str, npt.NDArray[np.float64]]
    median_maps: Mapping[str, npt.NDArray[np.float64]]
    ci_lower_maps: Mapping[str, npt.NDArray[np.float64]]
    ci_upper_maps: Mapping[str, npt.NDArray[np.float64]]
    seed_counts: Mapping[str, npt.NDArray[np.int64]]
    seed_labels: tuple[str, ...]
    confidence_level: float
    bootstrap_replicates: int
    bootstrap_seed: int
    audit: dict


def aggregate_seed_covariance_differences(
    seed_differences: Mapping[str, CovarianceDifference],
    *,
    bootstrap_replicates: int = 2000,
    confidence_level: float = 0.95,
    seed: int = 20261211,
) -> SeedCovarianceAggregate:
    """Aggregate per-seed target-minus-empty maps with seed-cluster intervals.

    Each mapping entry must represent one independent run/seed group. The
    bootstrap resamples whole seed-level maps, not spatial cells or individual
    tracks. For a given cell, only seed maps with finite values and a true
    validity mask contribute. At least two contributing seed groups are
    required for a percentile interval; otherwise its limits remain NaN.

    Means and medians give each seed group equal weight. This avoids letting a
    high-statistics seed dominate merely because it happened to yield more
    accepted tracks. The resulting intervals quantify between-seed variation
    only and do not include calibration, detector-response or model uncertainty.
    """
    if len(seed_differences) < 2:
        raise ValueError("at least two independent seed groups are required")
    if bootstrap_replicates < 100:
        raise ValueError("bootstrap_replicates must be at least 100")
    if not np.isfinite(confidence_level) or not 0.0 < confidence_level < 1.0:
        raise ValueError("confidence_level must lie strictly between 0 and 1")

    raw_labels = list(seed_differences.keys())
    if any(not isinstance(label, str) or not label.strip() for label in raw_labels):
        raise ValueError("seed labels must be non-empty strings")
    labels = tuple(sorted(raw_labels))
    ordered = [seed_differences[label] for label in labels]
    first = ordered[0]
    grid_shape = np.asarray(first.valid_mask).shape
    if len(grid_shape) != 2 or np.asarray(first.valid_mask).dtype != np.bool_:
        raise ValueError("each seed difference must contain a 2D boolean valid_mask")

    for label, difference in zip(labels, ordered):
        valid = np.asarray(difference.valid_mask)
        if valid.shape != grid_shape or valid.dtype != np.bool_:
            raise ValueError(f"seed {label}: inconsistent valid_mask shape or dtype")
        if np.asarray(difference.target_counts).shape != grid_shape:
            raise ValueError(f"seed {label}: target count grid shape mismatch")
        if np.asarray(difference.empty_counts).shape != grid_shape:
            raise ValueError(f"seed {label}: empty count grid shape mismatch")
        for metric in COVARIANCE_METRICS:
            if metric not in difference.maps:
                raise ValueError(f"seed {label}: missing covariance metric {metric}")
            if np.asarray(difference.maps[metric]).shape != grid_shape:
                raise ValueError(f"seed {label}: {metric} grid shape mismatch")

    rng = np.random.default_rng(seed)
    # One shared cluster-resample matrix is used for every spatial cell and
    # metric, so the bootstrap samples whole seed maps rather than independent
    # cell-wise fragments.
    bootstrap_indices = rng.integers(
        0,
        len(ordered),
        size=(bootstrap_replicates, len(ordered)),
    )
    alpha = (1.0 - confidence_level) / 2.0
    mean_maps: dict[str, npt.NDArray[np.float64]] = {}
    median_maps: dict[str, npt.NDArray[np.float64]] = {}
    lower_maps: dict[str, npt.NDArray[np.float64]] = {}
    upper_maps: dict[str, npt.NDArray[np.float64]] = {}
    seed_counts: dict[str, npt.NDArray[np.int64]] = {}

    for metric in COVARIANCE_METRICS:
        layers = []
        for difference in ordered:
            values = np.asarray(difference.maps[metric], dtype=float).copy()
            values[~np.asarray(difference.valid_mask, dtype=bool)] = np.nan
            values[~np.isfinite(values)] = np.nan
            layers.append(values)
        stack = np.stack(layers, axis=0)

        counts = np.sum(np.isfinite(stack), axis=0).astype(np.int64)
        sums = np.nansum(stack, axis=0)
        means = np.full(grid_shape, np.nan, dtype=float)
        medians = np.full(grid_shape, np.nan, dtype=float)
        lower = np.full(grid_shape, np.nan, dtype=float)
        upper = np.full(grid_shape, np.nan, dtype=float)

        for ix, iy in np.ndindex(grid_shape):
            n_valid = int(counts[ix, iy])
            if n_valid == 0:
                continue
            values = stack[:, ix, iy]
            values = values[np.isfinite(values)]
            means[ix, iy] = float(sums[ix, iy] / n_valid)
            medians[ix, iy] = float(np.median(values))
            if n_valid >= 2:
                sampled_seed_maps = stack[bootstrap_indices, ix, iy]
                sampled_counts = np.sum(np.isfinite(sampled_seed_maps), axis=1)
                sampled_sums = np.nansum(sampled_seed_maps, axis=1)
                valid_replicates = sampled_counts > 0
                bootstrap_means = (
                    sampled_sums[valid_replicates]
                    / sampled_counts[valid_replicates]
                )
                lower[ix, iy] = float(np.quantile(bootstrap_means, alpha))
                upper[ix, iy] = float(np.quantile(bootstrap_means, 1.0 - alpha))

        mean_maps[metric] = means
        median_maps[metric] = medians
        lower_maps[metric] = lower
        upper_maps[metric] = upper
        seed_counts[metric] = counts

    return SeedCovarianceAggregate(
        mean_maps=mean_maps,
        median_maps=median_maps,
        ci_lower_maps=lower_maps,
        ci_upper_maps=upper_maps,
        seed_counts=seed_counts,
        seed_labels=labels,
        confidence_level=float(confidence_level),
        bootstrap_replicates=int(bootstrap_replicates),
        bootstrap_seed=int(seed),
        audit={
            "resampling_unit": "whole independent seed/run group",
            "shared_resample_indices_across_all_cells_and_metrics": True,
            "seed_groups_are_equal_weight": True,
            "spatial_cells_resampled_as_independent": False,
            "tracks_resampled_individually": False,
            "minimum_seed_groups_for_interval": 2,
            "interval_method": "percentile bootstrap of per-cell seed-level map values using shared whole-map resamples",
            "uncertainty_scope": (
                "between-seed variability only; excludes detector calibration, "
                "response-model and physical-model uncertainties"
            ),
            "note": (
                "Intervals based on very few seed groups are exploratory and "
                "should not be interpreted as precise population coverage."
            ),
        },
    )
