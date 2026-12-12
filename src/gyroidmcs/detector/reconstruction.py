"""Hit-only six-plane track reconstruction without truth/CAD fields."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import numpy.typing as npt

from gyroidmcs.geometry.stl import sha256_file

RECONSTRUCTION_COLUMNS = ("event", "plane", "x_mm", "y_mm")
EXCLUDED_COLUMNS = (
    "target_path_mm",
    "truth_tx_mrad",
    "truth_ty_mrad",
    "truth_kinetic_GeV",
)


class HitSchemaError(ValueError):
    """Raised when a detector-hit CSV does not match the declared schema."""


@dataclass(frozen=True)
class TrackBatch:
    """Reconstructed incoming positions, exit displacements and angle changes.

    Feature columns are:
      0 x0_mm, 1 y0_mm,
      2 delta_x_exit_mm, 3 delta_y_exit_mm,
      4 delta_theta_x_mrad, 5 delta_theta_y_mrad.
    """

    features: npt.NDArray[np.float64]
    event_ids: tuple[str, ...]
    audit: dict


def _fit_line(z_mm: np.ndarray, values_mm: np.ndarray) -> tuple[float, float]:
    """Return least-squares slope (mm/mm) and intercept (mm)."""
    if z_mm.ndim != 1 or values_mm.ndim != 1 or len(z_mm) != len(values_mm):
        raise ValueError("line-fit vectors must be one-dimensional and equal length")
    z0 = z_mm - float(np.mean(z_mm))
    denominator = float(np.dot(z0, z0))
    if denominator <= 0:
        raise ValueError("tracker z positions must have nonzero variance")
    mean_y = float(np.mean(values_mm))
    slope = float(np.dot(z0, values_mm - mean_y) / denominator)
    intercept = mean_y - slope * float(np.mean(z_mm))
    return slope, intercept


def reconstruct_hit_only_csv(
    path: str | Path,
    *,
    plane_z_mm: tuple[float, ...] = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0),
    target_exit_z_mm: float = 8.0,
    x_half_width_mm: float = 8.0,
    y_half_width_mm: float = 4.0,
    target_offset_x_mm: float = 0.0,
    target_offset_y_mm: float = 0.0,
    duplicate_policy: Literal["error", "first"] = "error",
) -> TrackBatch:
    """Reconstruct incoming/exit position and angle changes from hit CSV data.

    Only event, plane, x_mm and y_mm are used. Any additional columns present
    in the CSV—including truth and CAD path fields—are ignored. The default
    duplicate policy is strict; callers must explicitly request "first" to
    retain the first row of a duplicated event/plane pair.
    """
    file_path = Path(path)
    if len(plane_z_mm) != 6 or len(set(plane_z_mm)) != 6:
        raise ValueError("exactly six distinct tracker z positions are required")
    z = np.asarray(plane_z_mm, dtype=float)
    if not np.isfinite(z).all():
        raise ValueError("tracker z positions must be finite")
    if np.any(np.diff(z) <= 0):
        raise ValueError("tracker z positions must be strictly increasing")
    numeric_config = np.asarray(
        [
            target_exit_z_mm,
            x_half_width_mm,
            y_half_width_mm,
            target_offset_x_mm,
            target_offset_y_mm,
        ],
        dtype=float,
    )
    if not np.isfinite(numeric_config).all():
        raise ValueError("target plane, window and registration values must be finite")
    if x_half_width_mm <= 0 or y_half_width_mm <= 0:
        raise ValueError("analysis-window half-widths must be positive")
    if not (z[2] < target_exit_z_mm < z[3]):
        raise ValueError(
            "the first three tracker planes must be upstream and the last three downstream"
        )
    if duplicate_policy not in {"error", "first"}:
        raise ValueError("duplicate_policy must be 'error' or 'first'")

    events: dict[str, dict[int, tuple[float, float]]] = {}
    total_rows = 0
    out_of_range_planes = 0
    duplicate_rows = 0

    with file_path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration as exc:
            raise HitSchemaError(f"{file_path}: empty CSV") from exc

        if len(header) != len(set(header)):
            raise HitSchemaError(f"{file_path}: duplicate column names")
        missing = [column for column in RECONSTRUCTION_COLUMNS if column not in header]
        if missing:
            raise HitSchemaError(f"{file_path}: missing required columns {missing}")
        indices = {column: header.index(column) for column in RECONSTRUCTION_COLUMNS}

        for line_number, row in enumerate(reader, start=2):
            total_rows += 1
            if len(row) < len(header):
                raise HitSchemaError(
                    f"{file_path}:{line_number}: row has fewer fields than its header"
                )
            event_id = row[indices["event"]].strip()
            if not event_id:
                raise HitSchemaError(f"{file_path}:{line_number}: empty event identifier")
            try:
                plane = int(row[indices["plane"]])
            except ValueError as exc:
                raise HitSchemaError(
                    f"{file_path}:{line_number}: plane must be an integer"
                ) from exc

            if not 0 <= plane < 6:
                out_of_range_planes += 1
                continue

            try:
                x_value = float(row[indices["x_mm"]])
                y_value = float(row[indices["y_mm"]])
            except ValueError as exc:
                raise HitSchemaError(
                    f"{file_path}:{line_number}: x_mm and y_mm must be numeric"
                ) from exc
            if not np.isfinite([x_value, y_value]).all():
                raise HitSchemaError(
                    f"{file_path}:{line_number}: x_mm and y_mm must be finite"
                )

            hits = events.setdefault(event_id, {})
            if plane in hits:
                duplicate_rows += 1
                if duplicate_policy == "error":
                    raise HitSchemaError(
                        f"{file_path}:{line_number}: duplicate event/plane "
                        f"({event_id}, {plane})"
                    )
                continue
            hits[plane] = (x_value, y_value)

    features: list[tuple[float, float, float, float, float, float]] = []
    retained_event_ids: list[str] = []
    incomplete_events = 0
    complete_tracks = 0
    outside_window_tracks = 0

    for event_id, hits in events.items():
        if set(hits) != set(range(6)):
            incomplete_events += 1
            continue

        complete_tracks += 1
        x = np.asarray([hits[index][0] for index in range(6)], dtype=float)
        y = np.asarray([hits[index][1] for index in range(6)], dtype=float)

        slope_x_up, intercept_x_up = _fit_line(z[:3], x[:3])
        slope_y_up, intercept_y_up = _fit_line(z[:3], y[:3])
        slope_x_down, intercept_x_down = _fit_line(z[3:], x[3:])
        slope_y_down, intercept_y_down = _fit_line(z[3:], y[3:])

        x0 = intercept_x_up - target_offset_x_mm
        y0 = intercept_y_up - target_offset_y_mm
        if abs(x0) > x_half_width_mm or abs(y0) > y_half_width_mm:
            outside_window_tracks += 1
            continue

        delta_x_exit = (
            intercept_x_down + slope_x_down * target_exit_z_mm
            - intercept_x_up - slope_x_up * target_exit_z_mm
        )
        delta_y_exit = (
            intercept_y_down + slope_y_down * target_exit_z_mm
            - intercept_y_up - slope_y_up * target_exit_z_mm
        )
        delta_theta_x = (slope_x_down - slope_x_up) * 1000.0
        delta_theta_y = (slope_y_down - slope_y_up) * 1000.0

        features.append(
            (
                float(x0),
                float(y0),
                float(delta_x_exit),
                float(delta_y_exit),
                float(delta_theta_x),
                float(delta_theta_y),
            )
        )
        retained_event_ids.append(event_id)

    feature_array = np.asarray(features, dtype=float).reshape((-1, 6))
    if not np.isfinite(feature_array).all():
        raise RuntimeError("reconstruction produced non-finite features")

    return TrackBatch(
        features=feature_array,
        event_ids=tuple(retained_event_ids),
        audit={
            "file": str(file_path),
            "sha256": sha256_file(file_path),
            "csv_rows_read": total_rows,
            "events_with_any_valid_plane": len(events),
            "complete_six_plane_tracks": complete_tracks,
            "complete_tracks_outside_analysis_window": outside_window_tracks,
            "incomplete_events_skipped": incomplete_events,
            "tracks_retained_in_analysis_window": int(len(feature_array)),
            "duplicate_event_plane_rows": duplicate_rows,
            "duplicate_policy": duplicate_policy,
            "out_of_range_plane_rows_ignored": out_of_range_planes,
            "columns_used": list(RECONSTRUCTION_COLUMNS),
            "truth_and_cad_columns_used": False,
            "ignored_known_truth_or_path_columns": [
                name for name in EXCLUDED_COLUMNS if name in header
            ],
            "fit_method": "ordinary_least_squares",
            "outlier_rejection_applied": False,
            "feature_columns": [
                "x0_mm",
                "y0_mm",
                "delta_x_exit_mm",
                "delta_y_exit_mm",
                "delta_theta_x_mrad",
                "delta_theta_y_mrad",
            ],
            "tracker_plane_z_mm": [float(value) for value in plane_z_mm],
            "target_exit_z_mm": float(target_exit_z_mm),
            "target_registration_offset_mm": {
                "x": float(target_offset_x_mm),
                "y": float(target_offset_y_mm),
            },
            "analysis_window_half_width_mm": {
                "x": float(x_half_width_mm),
                "y": float(y_half_width_mm),
            },
        },
    )
