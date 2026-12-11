"""Spatial path/chord statistics for straight-ray CAD beam tracing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np
import numpy.typing as npt

from gyroidmcs.beam.profiles import BeamSample
from gyroidmcs.geometry.rays import BeamPathBatch


@dataclass(frozen=True)
class BeamPathStatistics:
    """Global and spatial statistics from one independently sampled beam."""

    maps: Mapping[str, npt.NDArray[np.float64]]
    track_counts: npt.NDArray[np.int64]
    audit: dict
    global_summary: dict
    x_half_width_mm: float
    y_half_width_mm: float
    nx: int
    ny: int
    min_rays_per_cell: int


def _standard_error(values: np.ndarray) -> float:
    if len(values) < 2:
        return float("nan")
    return float(np.std(values, ddof=1) / np.sqrt(len(values)))


def summarize_beam_paths(
    beam: BeamSample,
    paths: BeamPathBatch,
    *,
    x_half_width_mm: float = 8.0,
    y_half_width_mm: float = 4.0,
    nx: int = 16,
    ny: int = 8,
    min_rays_per_cell: int = 10,
) -> BeamPathStatistics:
    """Calculate global summaries and spatial maps for a traced beam.

    Zero-material rays are retained with path length 0 and chord count 0.
    Rays excluded by the tracker-acceptance mask have NaN path length and
    chord count -1 and are never counted as zero-material rays.

    Standard errors describe Monte Carlo sampling variability for the sampled
    ray ensemble. They do not represent detector, material or Geant4 model
    uncertainty. Spatial cells are descriptive bins, not independent
    inferential samples.
    """
    x = np.asarray(beam.x_entry_mm, dtype=float)
    y = np.asarray(beam.y_entry_mm, dtype=float)
    traced = np.asarray(paths.traced_mask, dtype=bool)
    lengths = np.asarray(paths.path_lengths_mm, dtype=float)
    chords = np.asarray(paths.chord_counts, dtype=np.int64)

    if any(array.ndim != 1 for array in (x, y, traced, lengths, chords)):
        raise ValueError("beam and path arrays must all be one-dimensional")
    if not (len(x) == len(y) == len(traced) == len(lengths) == len(chords)):
        raise ValueError("beam and path arrays must have equal lengths")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("beam target-entry coordinates must be finite")
    if not np.isfinite([x_half_width_mm, y_half_width_mm]).all():
        raise ValueError("map half-widths must be finite")
    if x_half_width_mm <= 0 or y_half_width_mm <= 0:
        raise ValueError("map half-widths must be positive")
    if nx <= 0 or ny <= 0:
        raise ValueError("nx and ny must be positive")
    if isinstance(min_rays_per_cell, bool) or not isinstance(
        min_rays_per_cell, (int, np.integer)
    ):
        raise ValueError("min_rays_per_cell must be an integer")
    if min_rays_per_cell < 1:
        raise ValueError("min_rays_per_cell must be positive")

    if np.any(~np.isfinite(lengths[traced])) or np.any(lengths[traced] < 0):
        raise ValueError("traced rays must have finite non-negative material path lengths")
    if np.any(chords[traced] < 0):
        raise ValueError("traced rays must have non-negative chord counts")
    if np.any(np.isfinite(lengths[~traced])) or np.any(chords[~traced] != -1):
        raise ValueError(
            "untraced rays must be represented by NaN path length and chord count -1"
        )
    zero_path = traced & (lengths == 0.0)
    positive_path = traced & (lengths > 0.0)
    if np.any(chords[zero_path] != 0):
        raise ValueError("zero-material rays must have zero chords")
    if np.any(chords[positive_path] < 1):
        raise ValueError("positive material paths must contain at least one chord")

    global_lengths = lengths[traced]
    global_chords = chords[traced].astype(float)
    global_hit = global_lengths > 0.0
    global_summary = {
        "input_rays": int(len(x)),
        "traced_rays": int(np.count_nonzero(traced)),
        "untraced_rays": int(np.count_nonzero(~traced)),
        "material_hit_rays": int(np.count_nonzero(global_hit)),
        "zero_material_rays": int(np.count_nonzero(~global_hit)),
        "material_hit_fraction": (
            float(np.mean(global_hit)) if len(global_hit) else float("nan")
        ),
        "mean_material_path_mm": (
            float(np.mean(global_lengths)) if len(global_lengths) else float("nan")
        ),
        "sem_material_path_mm": _standard_error(global_lengths),
        "median_material_path_mm": (
            float(np.median(global_lengths)) if len(global_lengths) else float("nan")
        ),
        "path_q25_mm": (
            float(np.quantile(global_lengths, 0.25)) if len(global_lengths) else float("nan")
        ),
        "path_q75_mm": (
            float(np.quantile(global_lengths, 0.75)) if len(global_lengths) else float("nan")
        ),
        "mean_chord_count": (
            float(np.mean(global_chords)) if len(global_chords) else float("nan")
        ),
        "sem_chord_count": _standard_error(global_chords),
        "mean_chord_count_given_material_hit": (
            float(np.mean(global_chords[global_hit]))
            if np.any(global_hit) else float("nan")
        ),
        "sem_chord_count_given_material_hit": _standard_error(
            global_chords[global_hit]
        ),
        "uncertainty_scope": (
            "Monte Carlo ray-sampling variability only; excludes geometry, "
            "mesh, detector, material and transport-model uncertainty."
        ),
    }

    maps = {
        "mean_path_mm": np.full((nx, ny), np.nan, dtype=float),
        "sem_path_mm": np.full((nx, ny), np.nan, dtype=float),
        "mean_chord_count": np.full((nx, ny), np.nan, dtype=float),
        "sem_chord_count": np.full((nx, ny), np.nan, dtype=float),
        "material_hit_fraction": np.full((nx, ny), np.nan, dtype=float),
    }
    counts = np.zeros((nx, ny), dtype=np.int64)

    ix = np.floor(
        (x + x_half_width_mm) * nx / (2.0 * x_half_width_mm)
    ).astype(int)
    iy = np.floor(
        (y + y_half_width_mm) * ny / (2.0 * y_half_width_mm)
    ).astype(int)
    inside = (
        traced
        & (x >= -x_half_width_mm)
        & (x < x_half_width_mm)
        & (y >= -y_half_width_mm)
        & (y < y_half_width_mm)
        & (ix >= 0)
        & (ix < nx)
        & (iy >= 0)
        & (iy < ny)
    )

    for cell_x, cell_y in np.ndindex((nx, ny)):
        selected = inside & (ix == cell_x) & (iy == cell_y)
        count = int(np.count_nonzero(selected))
        counts[cell_x, cell_y] = count
        if count < min_rays_per_cell:
            continue

        cell_lengths = lengths[selected]
        cell_chords = chords[selected].astype(float)
        maps["mean_path_mm"][cell_x, cell_y] = float(np.mean(cell_lengths))
        maps["sem_path_mm"][cell_x, cell_y] = _standard_error(cell_lengths)
        maps["mean_chord_count"][cell_x, cell_y] = float(np.mean(cell_chords))
        maps["sem_chord_count"][cell_x, cell_y] = _standard_error(cell_chords)
        maps["material_hit_fraction"][cell_x, cell_y] = float(
            np.mean(cell_lengths > 0.0)
        )

    maps["rays_per_cell"] = counts.astype(float)

    audit = {
        "geometry_sha256": paths.source_sha256,
        "map_grid": {
            "nx": int(nx),
            "ny": int(ny),
            "x_half_width_mm": float(x_half_width_mm),
            "y_half_width_mm": float(y_half_width_mm),
            "cell_width_x_mm": float(2.0 * x_half_width_mm / nx),
            "cell_width_y_mm": float(2.0 * y_half_width_mm / ny),
        },
        "min_rays_per_cell": int(min_rays_per_cell),
        "traced_rays_inside_map": int(np.count_nonzero(inside)),
        "traced_rays_outside_map": int(np.count_nonzero(traced & ~inside)),
        "untraced_rays": int(np.count_nonzero(~traced)),
        "cells_meeting_occupancy_threshold": int(
            np.count_nonzero(counts >= min_rays_per_cell)
        ),
        "cells_below_occupancy_threshold": int(
            np.count_nonzero(counts < min_rays_per_cell)
        ),
        "zero_material_paths_included_in_statistics": True,
        "untraced_rays_excluded_from_statistics": True,
        "spatial_cells_are_inferentially_independent": False,
        "ray_ensemble_uncertainty_is_model_uncertainty": False,
    }

    return BeamPathStatistics(
        maps=maps,
        track_counts=counts,
        audit=audit,
        global_summary=global_summary,
        x_half_width_mm=float(x_half_width_mm),
        y_half_width_mm=float(y_half_width_mm),
        nx=int(nx),
        ny=int(ny),
        min_rays_per_cell=int(min_rays_per_cell),
    )
