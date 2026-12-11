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
