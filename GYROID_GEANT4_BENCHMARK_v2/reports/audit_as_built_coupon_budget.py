#!/usr/bin/env python3
"""Audit as-built coupon areal density and normal-incidence radiation length.

Input CSV must contain one measured row for each of network4, network8,
sheet4 and sheet8. Dimensions are the measured external bounding dimensions,
and mass is the measured finished-coupon mass. This computes a whole-face
average; it does not infer local material paths in the active beam window.

Optional uncertainty columns are 1-sigma absolute uncertainties:
mass_uncertainty_g, dx_uncertainty_mm, dy_uncertainty_mm,
dz_uncertainty_mm. Omitted uncertainty columns are treated as zero only in
the numerical propagation, while the report clearly marks them as unsupplied.

This is a metrology calculation, not facility approval or proof that a part
meets the supplier's geometric/chemical specification.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
REQUIRED_COLUMNS = ("geometry", "mass_g", "dx_mm", "dy_mm", "dz_mm")
UNCERTAINTY_COLUMNS = (
    "mass_uncertainty_g",
    "dx_uncertainty_mm",
    "dy_uncertainty_mm",
    "dz_uncertainty_mm",
)


def _positive_finite(value: Any, name: str) -> float:
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not math.isfinite(numeric) or numeric <= 0.0:
        raise ValueError(f"{name} must be finite and positive")
    return numeric


def _nonnegative_finite(value: Any, name: str) -> float:
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not math.isfinite(numeric) or numeric < 0.0:
        raise ValueError(f"{name} must be finite and non-negative")
    return numeric


def read_coupon_csv(path: str | Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        fieldnames = set(reader.fieldnames or ())
        missing = set(REQUIRED_COLUMNS) - fieldnames
        if missing:
            raise ValueError(f"{path}: missing required columns {sorted(missing)}")
        present_uncertainties = set(UNCERTAINTY_COLUMNS) & fieldnames
        if present_uncertainties and present_uncertainties != set(UNCERTAINTY_COLUMNS):
            raise ValueError(
                f"{path}: supply all four uncertainty columns together or omit all of them"
            )
        uncertainty_supplied = bool(present_uncertainties)
        rows = list(reader)

    if len(rows) != len(GEOMETRIES):
        raise ValueError(
            f"Expected exactly four measured coupon rows, received {len(rows)}"
        )
    by_geometry: dict[str, dict[str, Any]] = {}
    for line_number, row in enumerate(rows, start=2):
        geometry = (row.get("geometry") or "").strip()
        if geometry not in GEOMETRIES:
            raise ValueError(
                f"{path}:{line_number}: unknown geometry {geometry!r}; "
                f"expected one of {GEOMETRIES}"
            )
        if geometry in by_geometry:
            raise ValueError(f"{path}:{line_number}: duplicate geometry {geometry}")
        item: dict[str, Any] = {"geometry": geometry}
        for column in ("mass_g", "dx_mm", "dy_mm", "dz_mm"):
            item[column] = _positive_finite(row.get(column), f"{geometry}.{column}")
        for column in UNCERTAINTY_COLUMNS:
            value = row.get(column, "")
            item[column] = (
                _nonnegative_finite(value, f"{geometry}.{column}")
                if value not in (None, "")
                else 0.0
            )
        for value_column, uncertainty_column in (
            ("mass_g", "mass_uncertainty_g"),
            ("dx_mm", "dx_uncertainty_mm"),
            ("dy_mm", "dy_uncertainty_mm"),
            ("dz_mm", "dz_uncertainty_mm"),
        ):
            if item[uncertainty_column] >= item[value_column]:
                raise ValueError(
                    f"{geometry}: {uncertainty_column} must be smaller than "
                    f"{value_column}"
                )
        by_geometry[geometry] = item

    if set(by_geometry) != set(GEOMETRIES):
        missing_geometries = sorted(set(GEOMETRIES) - set(by_geometry))
        raise ValueError(f"Missing coupon measurements for {missing_geometries}")
    return [by_geometry[name] for name in GEOMETRIES], {
        "source_csv": str(path),
        "uncertainty_columns_supplied": uncertainty_supplied,
        "uncertainty_note": (
            "The CSV contains all four 1-sigma uncertainty columns."
            if uncertainty_supplied
            else "No complete uncertainty set supplied; numerical propagated uncertainties are zero and must not be interpreted as exact measurements."
        ),
    }


def audit_measurements(
    rows: list[dict[str, Any]],
    *,
    material_name: str,
    material_density_g_cm3: float,
    radiation_length_g_cm2: float,
    material_density_relative_uncertainty: float = 0.0,
    radiation_length_relative_uncertainty: float = 0.0,
    areal_density_matching_tolerance: float = 0.02,
) -> dict[str, Any]:
    density = _positive_finite(material_density_g_cm3, "material_density_g_cm3")
    x0_mass = _positive_finite(radiation_length_g_cm2, "radiation_length_g_cm2")
    density_u = _nonnegative_finite(
        material_density_relative_uncertainty,
        "material_density_relative_uncertainty",
    )
    x0_u = _nonnegative_finite(
        radiation_length_relative_uncertainty,
        "radiation_length_relative_uncertainty",
    )
    tolerance = _nonnegative_finite(
        areal_density_matching_tolerance,
        "areal_density_matching_tolerance",
    )
    if tolerance >= 1.0:
        raise ValueError("areal_density_matching_tolerance must be below 1.0")
    if not isinstance(material_name, str) or not material_name.strip():
        raise ValueError("material_name must be a non-empty string")
    if len(rows) != 4 or {row.get("geometry") for row in rows} != set(GEOMETRIES):
        raise ValueError("rows must contain each of the four geometries exactly once")

    coupons: dict[str, Any] = {}
    areal_values: list[float] = []
    total_mass = 0.0
    for row in rows:
        geometry = row["geometry"]
        mass = _positive_finite(row["mass_g"], f"{geometry}.mass_g")
        dx = _positive_finite(row["dx_mm"], f"{geometry}.dx_mm")
        dy = _positive_finite(row["dy_mm"], f"{geometry}.dy_mm")
        dz = _positive_finite(row["dz_mm"], f"{geometry}.dz_mm")
        um = _nonnegative_finite(row.get("mass_uncertainty_g", 0.0), f"{geometry}.u_mass")
        udx = _nonnegative_finite(row.get("dx_uncertainty_mm", 0.0), f"{geometry}.u_dx")
        udy = _nonnegative_finite(row.get("dy_uncertainty_mm", 0.0), f"{geometry}.u_dy")
        udz = _nonnegative_finite(row.get("dz_uncertainty_mm", 0.0), f"{geometry}.u_dz")
        if um >= mass or udx >= dx or udy >= dy or udz >= dz:
            raise ValueError(f"{geometry}: absolute uncertainty must be smaller than its measurement")

        # 1 cm^2 = 100 mm^2; 1 cm^3 = 1000 mm^3.
        volume_cm3 = dx * dy * dz / 1000.0
        projected_area_cm2 = dx * dy / 100.0
        measured_bulk_density = mass / volume_cm3
        areal_density = mass / projected_area_cm2
        t_over_x0 = areal_density / x0_mass
        relative_areal_uncertainty = math.sqrt(
            (um / mass) ** 2 + (udx / dx) ** 2 + (udy / dy) ** 2
        )
        relative_bulk_density_uncertainty = math.sqrt(
            (um / mass) ** 2 + (udx / dx) ** 2
            + (udy / dy) ** 2 + (udz / dz) ** 2
        )
        relative_material_density_uncertainty = math.sqrt(
            relative_bulk_density_uncertainty**2 + density_u**2
        )
        relative_t_x0_uncertainty = math.sqrt(
            relative_areal_uncertainty**2 + x0_u**2
        )
        relative_density_fraction = measured_bulk_density / density
        coupons[geometry] = {
            "measured_finished_mass_g": mass,
            "measured_dimensions_mm": {"x": dx, "y": dy, "z": dz},
            "bounding_volume_cm3": volume_cm3,
            "projected_face_area_cm2": projected_area_cm2,
            "measured_bulk_density_g_cm3": measured_bulk_density,
            "measured_bulk_density_1sigma_g_cm3": (
                measured_bulk_density * relative_bulk_density_uncertainty
            ),
            "normal_incidence_areal_density_g_cm2": areal_density,
            "normal_incidence_areal_density_1sigma_g_cm2": (
                areal_density * relative_areal_uncertainty
            ),
            "normal_incidence_radiation_lengths_X0": t_over_x0,
            "normal_incidence_radiation_lengths_1sigma_X0": (
                t_over_x0 * relative_t_x0_uncertainty
            ),
            "material_density_reference_g_cm3": density,
            "coupon_relative_density_fraction_vs_solid_reference": relative_density_fraction,
            "coupon_relative_density_fraction_1sigma": (
                relative_density_fraction * relative_material_density_uncertainty
            ),
        }
        areal_values.append(areal_density)
        total_mass += mass

    areal_mean = sum(areal_values) / len(areal_values)
    relative_deviations = {
        geometry: (coupons[geometry]["normal_incidence_areal_density_g_cm2"] - areal_mean)
        / areal_mean
        for geometry in GEOMETRIES
    }
    max_abs_deviation = max(abs(value) for value in relative_deviations.values())
    return {
        "schema": "gyroid-as-built-coupon-material-budget-1.0",
        "evidence_layer": "physical_metrology_input",
        "material": {
            "name": material_name.strip(),
            "reference_density_g_cm3": density,
            "reference_radiation_length_g_cm2": x0_mass,
            "reference_density_relative_1sigma": density_u,
            "radiation_length_relative_1sigma": x0_u,
        },
        "measurement_summary": {
            "number_of_coupons": 4,
            "total_measured_mass_g": total_mass,
            "mean_normal_incidence_areal_density_g_cm2": areal_mean,
            "min_normal_incidence_areal_density_g_cm2": min(areal_values),
            "max_normal_incidence_areal_density_g_cm2": max(areal_values),
            "max_abs_relative_deviation_from_four_coupon_mean": max_abs_deviation,
            "matching_tolerance_relative": tolerance,
            "all_four_within_matching_tolerance": max_abs_deviation <= tolerance,
            "relative_deviation_by_geometry": relative_deviations,
        },
        "coupons": coupons,
        "interpretation_limits": [
            "Areal density is the whole-face average from measured mass divided by measured projected face area.",
            "This does not measure the local material budget inside the 16 x 8 mm detector-analysis window; local beam-weighted thickness requires registered CAD/CT data or an appropriate path calculation.",
            "The bounding-volume density is only a bulk density including the internal void volume; it is not the density of the solid alloy itself.",
            "The radiation-length estimate assumes the supplied material reference applies to the as-built coupon; composition, porosity, oxidation, support residues and coatings can change it.",
            "A match across four whole-face averages does not make the saturated 2 x 2 geometry a causal topology experiment.",
            "Measurement uncertainty is only as complete as the uncertainty columns supplied in the input CSV.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measurements", type=Path, required=True)
    parser.add_argument("--material-name", required=True)
    parser.add_argument("--material-density-g-cm3", type=float, required=True)
    parser.add_argument("--radiation-length-g-cm2", type=float, required=True)
    parser.add_argument("--density-relative-uncertainty", type=float, default=0.0)
    parser.add_argument("--radiation-length-relative-uncertainty", type=float, default=0.0)
    parser.add_argument("--matching-tolerance", type=float, default=0.02)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    rows, source = read_coupon_csv(args.measurements)
    report = audit_measurements(
        rows,
        material_name=args.material_name,
        material_density_g_cm3=args.material_density_g_cm3,
        radiation_length_g_cm2=args.radiation_length_g_cm2,
        material_density_relative_uncertainty=args.density_relative_uncertainty,
        radiation_length_relative_uncertainty=args.radiation_length_relative_uncertainty,
        areal_density_matching_tolerance=args.matching_tolerance,
    )
    report["input"] = source
    report["input"]["measurements_sha256"] = __import__("hashlib").sha256(
        args.measurements.read_bytes()
    ).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
