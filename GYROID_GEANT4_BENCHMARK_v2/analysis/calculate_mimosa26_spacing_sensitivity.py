#!/usr/bin/env python3
"""Analytic hit-resolution sensitivity to MIMOSA26 telescope plane spacing.

The model uses three equally spaced planes in each telescope arm and keeps the
sample gap between the innermost planes fixed. It estimates only the effect of
independent per-plane point-position errors on two straight-line slope fits.
It does not model multiple scattering in the telescope planes, alignment,
correlated residuals, sensor inefficiency or track association.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Sequence

GAUSSIAN_W68_FACTOR = 0.994457883209753
DEFAULT_SPACINGS_MM = (20.0, 25.0, 40.0, 60.0, 100.0, 150.0)
DEFAULT_RESOLUTIONS_UM = (3.0, 3.24)
DEFAULT_TARGET_GAP_MM = 50.0
SILICON_RADIATION_LENGTH_MM = 93.65
KAPTON_RADIATION_LENGTH_MM = 285.6


def build_material_budget_comparison(
    *,
    plane_count: int = 6,
    simulated_silicon_thickness_um: float = 50.0,
    reference_mimosa_silicon_thickness_um: float = 54.0,
    reference_kapton_foil_thickness_um: float = 25.0,
) -> dict:
    """Compare the model's silicon-only planes with the published EUDET stack.

    This is an X/X0 material-accounting comparison, not a spatial transport
    model. The published complete-telescope totals are geometry-dependent
    literature references, not confirmed ANEMONE measurements.
    """
    if isinstance(plane_count, bool) or not isinstance(plane_count, int) or plane_count != 6:
        raise ValueError("The published full-telescope reference comparison is defined for six planes")
    values = {
        "simulated_silicon_thickness_um": _positive_finite(
            "simulated_silicon_thickness_um", simulated_silicon_thickness_um
        ),
        "reference_mimosa_silicon_thickness_um": _positive_finite(
            "reference_mimosa_silicon_thickness_um", reference_mimosa_silicon_thickness_um
        ),
        "reference_kapton_foil_thickness_um": _positive_finite(
            "reference_kapton_foil_thickness_um", reference_kapton_foil_thickness_um
        ),
    }
    current_si_x0 = (
        plane_count * values["simulated_silicon_thickness_um"] / 1000.0
        / SILICON_RADIATION_LENGTH_MM
    )
    reference_si_x0 = (
        plane_count * values["reference_mimosa_silicon_thickness_um"] / 1000.0
        / SILICON_RADIATION_LENGTH_MM
    )
    reference_kapton_x0 = (
        plane_count * 2.0 * values["reference_kapton_foil_thickness_um"] / 1000.0
        / KAPTON_RADIATION_LENGTH_MM
    )
    reference_sensor_stack_x0 = reference_si_x0 + reference_kapton_x0

    telescope_reference = []
    for spacing_mm, total_x0 in ((20.0, 4.8e-3), (150.0, 7.0e-3)):
        support_and_other_x0 = total_x0 - reference_sensor_stack_x0
        if support_and_other_x0 < 0.0:
            raise ValueError(
                "Published telescope budget is smaller than the specified sensor stack"
            )
        telescope_reference.append({
            "adjacent_plane_spacing_mm": spacing_mm,
            "published_total_telescope_x_over_x0": total_x0,
            "reference_sensor_stack_x_over_x0": reference_sensor_stack_x0,
            "inferred_support_and_other_material_x_over_x0": support_and_other_x0,
            "additional_x_over_x0_vs_current_geant4_model": total_x0 - current_si_x0,
            "percent_more_material_than_current_model": (
                100.0 * (total_x0 / current_si_x0 - 1.0)
            ),
        })

    return {
        "unit": "fraction_of_radiation_length",
        "plane_count": plane_count,
        "radiation_lengths_mm": {
            "silicon": SILICON_RADIATION_LENGTH_MM,
            "kapton": KAPTON_RADIATION_LENGTH_MM,
        },
        "current_geant4_tracker_model": {
            "description": "six 50 um silicon planes only; no Kapton foil or support/jig material",
            "silicon_total_thickness_um": (
                plane_count * values["simulated_silicon_thickness_um"]
            ),
            "silicon_x_over_x0": current_si_x0,
            "kapton_x_over_x0": 0.0,
            "total_modelled_x_over_x0": current_si_x0,
        },
        "published_eudet_type_sensor_stack_reference": {
            "description": (
                "per plane: 54 um MIMOSA26 silicon plus one 25 um Kapton foil "
                "on each side; values are literature assumptions"
            ),
            "silicon_total_thickness_um": (
                plane_count * values["reference_mimosa_silicon_thickness_um"]
            ),
            "kapton_total_thickness_um": (
                plane_count * 2.0 * values["reference_kapton_foil_thickness_um"]
            ),
            "silicon_x_over_x0": reference_si_x0,
            "kapton_x_over_x0": reference_kapton_x0,
            "sensor_stack_total_x_over_x0": reference_sensor_stack_x0,
            "single_plane_stack_x_over_x0": reference_sensor_stack_x0 / plane_count,
        },
        "published_eudet_type_complete_telescope_references": telescope_reference,
        "published_telescope_budget_scope": {
            "includes_six_mimosa26_planes_and_telescope_mechanics": True,
            "includes_device_under_test_or_user_sample": False,
            "dut_material_budget_is_separate": True,
            "dut_material_budget_includes_user_device_and_associated_material_such_as_pcbs_and_cooling": True,
            "source_figure_budget_labels": {
                "sensor_plane_stack": "epsilon_M26",
                "device_under_test_and_associated_material": "epsilon_DUT",
            },
            "interpretation": (
                "The published 20 mm and 150 mm telescope totals exclude the DUT/user sample "
                "and its associated material budget. They must not be treated as including "
                "the gyroid specimen or its holder."
            ),
        },
        "limitations": [
            "The published 20 mm and 150 mm complete-telescope budgets are EUDET-type reference configurations, not measured ANEMONE material budgets.",
            "The paper defines the DUT material budget epsilon_DUT separately from the telescope MIMOSA26 plane budget; the telescope totals do not include the project's gyroid sample or its holder.",
            "The inferred support/other-material term is a residual from the published total minus the assumed six sensor stacks; it is not a component-by-component bill of materials.",
            "A scalar X/X0 sum does not encode the positions and orientations of foils, jigs, supports or boards; it must not be substituted as one equivalent slab in Geant4.",
            "The current simulation already transports through its six silicon planes; the omission identified here is Kapton and other telescope material, not the silicon planes themselves.",
            "No Highland angle or detector-resolution estimate is inferred from these totals. Electron transport and track-fit response require a spatial material model and facility geometry.",
            "The comparison does not establish that ANEMONE has the EUDET reference stack or spacing-dependent material budgets.",
        ],
        "source": "Jansen et al., EPJ Techniques and Instrumentation 3, 7 (2016), doi:10.1140/epjti/s40485-016-0033-2",
    }


def _positive_finite(name: str, value: float) -> float:
    result = float(value)
    if not math.isfinite(result) or result <= 0.0:
        raise ValueError(f"{name} must be finite and positive")
    return result


def _finite_sequence(name: str, values: Sequence[float]) -> tuple[float, ...]:
    result = tuple(float(v) for v in values)
    if not result or any(not math.isfinite(v) or v <= 0.0 for v in result):
        raise ValueError(f"{name} must contain finite positive values")
    if len(set(result)) != len(result):
        raise ValueError(f"{name} must not contain duplicates")
    return result


def _sxx(z: Sequence[float]) -> tuple[float, float]:
    mean = sum(z) / len(z)
    value = sum((item - mean) ** 2 for item in z)
    if value <= 0.0:
        raise ValueError("Plane coordinates must span a non-zero lever arm")
    return mean, value


def estimate_geometry(
    *,
    spacing_mm: float,
    target_gap_mm: float,
    per_plane_resolution_um: float,
) -> dict[str, float | list[float]]:
    """Estimate readout-only slope-difference and upstream-intercept errors.

    Plane coordinates are:
      upstream:   [-g/2 - 2d, -g/2 - d, -g/2]
      downstream: [+g/2, +g/2 + d, +g/2 + 2d]

    For independent equal-variance point errors, Var(slope)=sigma_hit²/Sxx.
    The two arms use disjoint hits, so their slope variances add.
    """
    d = _positive_finite("spacing_mm", spacing_mm)
    gap = _positive_finite("target_gap_mm", target_gap_mm)
    sigma_um = _positive_finite("per_plane_resolution_um", per_plane_resolution_um)
    inner = gap / 2.0
    z_up = (-inner - 2.0 * d, -inner - d, -inner)
    z_down = (inner, inner + d, inner + 2.0 * d)
    mean_up, sxx_up = _sxx(z_up)
    mean_down, sxx_down = _sxx(z_down)

    # Convert point resolution from micrometres to millimetres.
    sigma_mm = sigma_um / 1000.0
    slope_up_rad = sigma_mm / math.sqrt(sxx_up)
    slope_down_rad = sigma_mm / math.sqrt(sxx_down)
    delta_theta_rad = math.hypot(slope_up_rad, slope_down_rad)
    delta_theta_mrad = 1000.0 * delta_theta_rad
    w68_mrad = GAUSSIAN_W68_FACTOR * delta_theta_mrad

    # Upstream fitted-line intercept uncertainty evaluated at z = sample centre.
    # For a straight-line fit with equal independent point errors:
    # Var(x(z*)) = sigma² [1/n + (z* - zbar)²/Sxx].
    upstream_intercept_factor = (
        1.0 / 3.0 + mean_up**2 / sxx_up
    )
    downstream_intercept_factor = (
        1.0 / 3.0 + mean_down**2 / sxx_down
    )
    upstream_intercept_um = sigma_um * math.sqrt(upstream_intercept_factor)
    downstream_intercept_um = sigma_um * math.sqrt(downstream_intercept_factor)

    return {
        "arm_plane_spacing_mm": d,
        "target_gap_mm": gap,
        "per_plane_intrinsic_resolution_um": sigma_um,
        "upstream_plane_z_mm": list(z_up),
        "downstream_plane_z_mm": list(z_down),
        "upstream_sxx_mm2": sxx_up,
        "downstream_sxx_mm2": sxx_down,
        "upstream_slope_error_mrad": 1000.0 * slope_up_rad,
        "downstream_slope_error_mrad": 1000.0 * slope_down_rad,
        "delta_theta_readout_rms_mrad": delta_theta_mrad,
        "delta_theta_readout_gaussian_w68_mrad": w68_mrad,
        "upstream_intercept_at_sample_rms_um": upstream_intercept_um,
        "downstream_intercept_at_sample_rms_um": downstream_intercept_um,
    }


def build_report(
    spacings_mm: Sequence[float] = DEFAULT_SPACINGS_MM,
    resolutions_um: Sequence[float] = DEFAULT_RESOLUTIONS_UM,
    target_gap_mm: float = DEFAULT_TARGET_GAP_MM,
) -> dict:
    spacings = _finite_sequence("spacings_mm", spacings_mm)
    resolutions = _finite_sequence("resolutions_um", resolutions_um)
    gap = _positive_finite("target_gap_mm", target_gap_mm)
    scenarios = [
        estimate_geometry(
            spacing_mm=d,
            target_gap_mm=gap,
            per_plane_resolution_um=sigma,
        )
        for sigma in resolutions
        for d in spacings
    ]
    return {
        "schema": "mimosa26-plane-spacing-readout-sensitivity-1.0",
        "purpose": (
            "Analytic readout-only sensitivity of the two-arm slope-difference "
            "measurement to the spacing of three equally spaced planes in each arm."
        ),
        "assumptions": {
            "planes_per_arm": 3,
            "target_gap_mm": gap,
            "per_plane_point_errors": "independent, Gaussian, equal RMS in all six planes",
            "plane_material_multiple_scattering": "excluded",
            "alignment_and_correlations": "excluded",
            "resolution_references_um": list(resolutions),
            "arm_plane_spacing_range_mm": [min(spacings), max(spacings)],
        },
        "literature_context": {
            "sensor": "MIMOSA26",
            "published_intrinsic_single_point_resolution_um": "3.24 ± 0.09",
            "published_track_pointing_resolution_um": "1.83 ± 0.03 at 5 GeV and 20 mm plane spacing; not transferred to this geometry",
            "published_eudet_type_adjacent_plane_spacing_range_mm": [20, 150],
            "published_eudet_type_total_telescope_material_budget": {
                "20_mm_spacing": 4.8e-3,
                "150_mm_spacing": 7.0e-3,
                "unit": "fraction_of_radiation_length",
            },
            "source": "Jansen et al., EPJ Techniques and Instrumentation 3, 7 (2016), doi:10.1140/epjti/s40485-016-0033-2",
            "facility_note": "The BL4S ELSA feasibility prompt describes ANEMONE as six MIMOSA26 planes with a few-micrometre tracking resolution; the 20–150 mm spacing range is published for EUDET-type mechanics, not a confirmed ANEMONE layout.",
        },
        "formula": {
            "slope_variance_per_arm": "sigma_hit^2 / Sxx",
            "delta_theta_variance": "sigma_hit^2/Sxx_up + sigma_hit^2/Sxx_down",
            "three_equally_spaced_planes": "Sxx = 2*d^2 for each arm",
            "symmetric_equal_arms": "sigma_delta_theta_mrad = sigma_hit_um / d_mm",
            "upstream_intercept_variance_at_sample": "sigma_hit^2 * [1/3 + mean(z_up)^2/Sxx_up]",
        },
        "current_simulation_reference": estimate_geometry(
            spacing_mm=25.0,
            target_gap_mm=gap,
            per_plane_resolution_um=3.0,
        ),
        "material_budget_comparison": build_material_budget_comparison(),
        "scenarios": scenarios,
        "limitations": [
            "This estimates the contribution from independent point-position errors only.",
            "It excludes multiple Coulomb scattering in the six silicon planes, kapton and support material.",
            "It excludes plane alignment, tilt, correlated residuals, sensor inefficiency, dead pixels, cluster reconstruction and timing association.",
            "The published 3.24 ± 0.09 um value is an intrinsic MIMOSA26 single-point resolution from a test-beam study, not an ANEMONE calibration measurement.",
            "The published 1.83 ± 0.03 um track-pointing value applies to a different 5 GeV, 20 mm-spacing setup and is not used as a model input.",
            "The 50 mm target gap and current plane positions remain simulation assumptions pending confirmation from ELSA.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spacings-mm", type=float, nargs="+", default=list(DEFAULT_SPACINGS_MM))
    parser.add_argument("--resolutions-um", type=float, nargs="+", default=list(DEFAULT_RESOLUTIONS_UM))
    parser.add_argument("--target-gap-mm", type=float, default=DEFAULT_TARGET_GAP_MM)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = build_report(args.spacings_mm, args.resolutions_um, args.target_gap_mm)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for resolution in report["assumptions"]["resolution_references_um"]:
        print(f"Per-plane RMS: {resolution:g} um")
        for scenario in report["scenarios"]:
            if scenario["per_plane_intrinsic_resolution_um"] == resolution:
                print(
                    f"  d={scenario['arm_plane_spacing_mm']:g} mm: "
                    f"sigma_dtheta={scenario['delta_theta_readout_rms_mrad']:.5f} mrad; "
                    f"upstream x0 RMS={scenario['upstream_intercept_at_sample_rms_um']:.3f} um"
                )


if __name__ == "__main__":
    main()
