#!/usr/bin/env python3
"""Reproduce ideal ELSA analysis-window and six-plane empty-beam containment.

This is a geometric phase-space calculation, not a detector-efficiency model
or a target-run acceptance calculation. Inputs match the current ELSA-like
Geant4 material-pilot configuration and remain unconfirmed facility settings.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Sequence

from scipy.integrate import quad
from scipy.special import ndtr

SOURCE_Z_MM = -100.0
SAMPLE_Z_MM = 0.0
TRACKER_PLANE_Z_MM = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)
SOURCE_SIGMA_X_MM = 4.0
SOURCE_SIGMA_Y_MM = 2.0
SLOPE_SIGMA_X_MRAD = 0.5
SLOPE_SIGMA_Y_MRAD = 0.2
TRACKER_HALF_X_MM = 10.0
TRACKER_HALF_Y_MM = 5.0
ANALYSIS_HALF_X_MM = 8.0
ANALYSIS_HALF_Y_MM = 4.0
DEFAULT_OFFSETS_MM = (0.0, 0.5, 1.0, 1.5, 2.0)
_GAUSSIAN_INTEGRAL_LIMIT = 8.0


def _finite(name: str, value: float) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def _positive(name: str, value: float) -> float:
    result = _finite(name, value)
    if result <= 0.0:
        raise ValueError(f"{name} must be positive")
    return result


def _normal_interval_probability(lower: float, upper: float, sigma: float) -> float:
    """Probability that N(0, sigma²) lies in [lower, upper]."""
    if upper <= lower:
        return 0.0
    probability = float(ndtr(upper / sigma) - ndtr(lower / sigma))
    return min(1.0, max(0.0, probability))


def analysis_window_axis_acceptance(
    *,
    offset_mm: float,
    half_width_mm: float,
    source_sigma_mm: float,
    slope_sigma_mrad: float,
    source_z_mm: float = SOURCE_Z_MM,
    window_z_mm: float = SAMPLE_Z_MM,
) -> float:
    """Probability that the incoming track intercept is within one window axis.

    Source position and angular slope are independent Gaussian variables.
    Their propagated position at window_z_mm is Gaussian with variance
    sigma_source² + (delta_z * sigma_slope)².
    """
    offset = _finite("offset_mm", offset_mm)
    half_width = _positive("half_width_mm", half_width_mm)
    source_sigma = _positive("source_sigma_mm", source_sigma_mm)
    slope_sigma = _finite("slope_sigma_mrad", slope_sigma_mrad)
    if slope_sigma < 0.0:
        raise ValueError("slope_sigma_mrad cannot be negative")
    delta_z = _finite("window_z_mm", window_z_mm) - _finite("source_z_mm", source_z_mm)
    sigma_slope = slope_sigma * 1.0e-3
    sigma_at_window = math.hypot(source_sigma, delta_z * sigma_slope)
    return _normal_interval_probability(
        -half_width - offset, half_width - offset, sigma_at_window
    )


def six_plane_axis_acceptance(
    *,
    offset_mm: float,
    active_half_width_mm: float,
    source_sigma_mm: float,
    slope_sigma_mrad: float,
    source_z_mm: float = SOURCE_Z_MM,
    tracker_plane_z_mm: Sequence[float] = TRACKER_PLANE_Z_MM,
) -> float:
    """Probability a straight track passes one axis of every tracker plane.

    For a straight trajectory, all intermediate plane positions are between
    the first and last positions. It is therefore sufficient to require that
    both endpoint positions pass the rectangular active-area cut. The
    integration analytically averages over Gaussian source position and the
    two signs of the Gaussian angular slope.
    """
    offset = _finite("offset_mm", offset_mm)
    active_half_width = _positive("active_half_width_mm", active_half_width_mm)
    source_sigma = _positive("source_sigma_mm", source_sigma_mm)
    slope_sigma = _finite("slope_sigma_mrad", slope_sigma_mrad)
    if slope_sigma < 0.0:
        raise ValueError("slope_sigma_mrad cannot be negative")
    source_z = _finite("source_z_mm", source_z_mm)
    planes = tuple(_finite("tracker plane z", z) for z in tracker_plane_z_mm)
    if len(planes) < 2:
        raise ValueError("At least two tracker planes are required")
    if tuple(sorted(planes)) != planes or len(set(planes)) != len(planes):
        raise ValueError("Tracker plane z positions must be unique and sorted")
    if planes[0] <= source_z:
        raise ValueError("All tracker planes must be downstream of the source")

    first_distance = planes[0] - source_z
    last_distance = planes[-1] - source_z
    slope_sigma_rad = slope_sigma * 1.0e-3
    if slope_sigma_rad == 0.0:
        return _normal_interval_probability(
            -active_half_width - offset,
            active_half_width - offset,
            source_sigma,
        )

    # Beyond this |slope|, the endpoint source-position intervals cannot overlap.
    critical_u = (
        2.0 * active_half_width
        / ((last_distance - first_distance) * slope_sigma_rad)
    )
    upper_u = min(_GAUSSIAN_INTEGRAL_LIMIT, critical_u)

    def integrand(u: float) -> float:
        first_shift = first_distance * slope_sigma_rad * u
        last_shift = last_distance * slope_sigma_rad * u
        positive_slope = _normal_interval_probability(
            -active_half_width - offset - first_shift,
            active_half_width - offset - last_shift,
            source_sigma,
        )
        negative_slope = _normal_interval_probability(
            -active_half_width - offset + last_shift,
            active_half_width - offset + first_shift,
            source_sigma,
        )
        density = math.exp(-0.5 * u * u) / math.sqrt(2.0 * math.pi)
        return density * (positive_slope + negative_slope)

    probability, _ = quad(
        integrand,
        0.0,
        upper_u,
        epsabs=1.0e-13,
        epsrel=1.0e-13,
        limit=200,
    )
    return min(1.0, max(0.0, float(probability)))


def build_acceptance_report(
    offsets_mm: Sequence[float] = DEFAULT_OFFSETS_MM,
) -> dict[str, Any]:
    """Build the centred references and offset sensitivity table."""
    offsets = tuple(_finite("offset_mm", value) for value in offsets_mm)
    if not offsets or any(value < 0.0 for value in offsets):
        raise ValueError("At least one non-negative centroid offset is required")

    sigma_x_at_sample = math.hypot(
        SOURCE_SIGMA_X_MM,
        (SAMPLE_Z_MM - SOURCE_Z_MM) * SLOPE_SIGMA_X_MRAD * 1.0e-3,
    )
    sigma_y_at_sample = math.hypot(
        SOURCE_SIGMA_Y_MM,
        (SAMPLE_Z_MM - SOURCE_Z_MM) * SLOPE_SIGMA_Y_MRAD * 1.0e-3,
    )

    def analysis_probability(dx: float, dy: float) -> float:
        px = analysis_window_axis_acceptance(
            offset_mm=dx,
            half_width_mm=ANALYSIS_HALF_X_MM,
            source_sigma_mm=SOURCE_SIGMA_X_MM,
            slope_sigma_mrad=SLOPE_SIGMA_X_MRAD,
        )
        py = analysis_window_axis_acceptance(
            offset_mm=dy,
            half_width_mm=ANALYSIS_HALF_Y_MM,
            source_sigma_mm=SOURCE_SIGMA_Y_MM,
            slope_sigma_mrad=SLOPE_SIGMA_Y_MRAD,
        )
        return px * py

    def six_plane_probability(dx: float, dy: float) -> float:
        px = six_plane_axis_acceptance(
            offset_mm=dx,
            active_half_width_mm=TRACKER_HALF_X_MM,
            source_sigma_mm=SOURCE_SIGMA_X_MM,
            slope_sigma_mrad=SLOPE_SIGMA_X_MRAD,
        )
        py = six_plane_axis_acceptance(
            offset_mm=dy,
            active_half_width_mm=TRACKER_HALF_Y_MM,
            source_sigma_mm=SOURCE_SIGMA_Y_MM,
            slope_sigma_mrad=SLOPE_SIGMA_Y_MRAD,
        )
        return px * py

    centered_analysis = analysis_probability(0.0, 0.0)
    centered_six_plane = six_plane_probability(0.0, 0.0)
    scenarios: list[dict[str, Any]] = []
    for d in offsets:
        scenarios.append(
            {
                "offset_mm": d,
                "analysis_window_percent": {
                    "x_only": round(100.0 * analysis_probability(d, 0.0), 6),
                    "y_only": round(100.0 * analysis_probability(0.0, d), 6),
                    "x_and_y": round(100.0 * analysis_probability(d, d), 6),
                },
                "six_plane_empty_beam_percent": {
                    "x_only": round(100.0 * six_plane_probability(d, 0.0), 6),
                    "y_only": round(100.0 * six_plane_probability(0.0, d), 6),
                    "x_and_y": round(100.0 * six_plane_probability(d, d), 6),
                },
            }
        )

    px0 = six_plane_axis_acceptance(
        offset_mm=0.0,
        active_half_width_mm=TRACKER_HALF_X_MM,
        source_sigma_mm=SOURCE_SIGMA_X_MM,
        slope_sigma_mrad=SLOPE_SIGMA_X_MRAD,
    )
    py0 = six_plane_axis_acceptance(
        offset_mm=0.0,
        active_half_width_mm=TRACKER_HALF_Y_MM,
        source_sigma_mm=SOURCE_SIGMA_Y_MM,
        slope_sigma_mrad=SLOPE_SIGMA_Y_MRAD,
    )
    return {
        "schema": "elsa-beam-aperture-analytic-1.0",
        "model": {
            "source_z_mm": SOURCE_Z_MM,
            "sample_z_mm": SAMPLE_Z_MM,
            "source_position_sigma_mm": {
                "x": SOURCE_SIGMA_X_MM,
                "y": SOURCE_SIGMA_Y_MM,
            },
            "slope_sigma_mrad_rms": {
                "x": SLOPE_SIGMA_X_MRAD,
                "y": SLOPE_SIGMA_Y_MRAD,
            },
            "propagated_sample_position_sigma_mm": {
                "x": round(sigma_x_at_sample, 9),
                "y": round(sigma_y_at_sample, 9),
            },
            "tracker_plane_z_mm": list(TRACKER_PLANE_Z_MM),
            "tracker_active_size_mm": {
                "x": 2.0 * TRACKER_HALF_X_MM,
                "y": 2.0 * TRACKER_HALF_Y_MM,
            },
            "analysis_window_size_mm": {
                "x": 2.0 * ANALYSIS_HALF_X_MM,
                "y": 2.0 * ANALYSIS_HALF_Y_MM,
            },
        },
        "centered_reference": {
            "analysis_window_percent": round(100.0 * centered_analysis, 6),
            "six_plane_empty_beam_percent": round(100.0 * centered_six_plane, 6),
            "six_plane_x_axis_percent": round(100.0 * px0, 6),
            "six_plane_y_axis_percent": round(100.0 * py0, 6),
        },
        "offset_scenarios": scenarios,
        "limitations": [
            "Beam widths and divergences are Geant4 scenario inputs, not measured ELSA settings.",
            "Six-plane acceptance is for a straight, unscattered empty-beam trajectory only.",
            "This is geometric containment, not sensor efficiency, reconstruction efficiency, or target-run acceptance.",
            "Non-Gaussian beam structure, detector inefficiencies, dead regions, hit smearing, readout association and reconstruction losses are excluded.",
            "Centroid offsets are illustrative scenarios, not measured alignment errors or tolerances.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reproduce ideal ELSA analysis-window and six-plane empty-beam containment."
    )
    parser.add_argument(
        "--offsets",
        type=float,
        nargs="+",
        default=list(DEFAULT_OFFSETS_MM),
        help="Non-negative centroid offset magnitudes in mm (default: 0 0.5 1 1.5 2).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional JSON output path; omit to print the report to stdout.",
    )
    args = parser.parse_args()
    report = build_acceptance_report(args.offsets)
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
