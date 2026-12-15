#!/usr/bin/env python3
"""Estimate nominal coupon mass and normal-incidence areal radiation length.

Reads the exact signed STL volumes from audit_stls.py. This is a material
budget estimate from nominal bulk density and a uniform projected footprint;
it is not as-built mass, a Monte Carlo path-length distribution, or a
facility scattering prediction.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from verify_material_radiation_lengths import build_reference

PROJECTED_AREA_MM2 = 16.0 * 16.0


def estimate_from_mesh_audit(mesh_audit: dict[str, Any]) -> dict[str, Any]:
    rows = mesh_audit.get("results")
    if not isinstance(rows, list) or len(rows) != 4:
        raise ValueError("Mesh audit must contain the four expected STL result rows")
    by_filename = {row.get("file"): row for row in rows}
    expected_files = {
        "network_4mm_submission_centered.stl": "network4",
        "network_8mm_submission_centered.stl": "network8",
        "sheet_4mm_submission_centered.stl": "sheet4",
        "sheet_8mm_submission_centered.stl": "sheet8",
    }
    if set(by_filename) != set(expected_files):
        raise ValueError("Mesh audit filenames do not match the four submission STLs")

    material_reference = build_reference()["materials"]
    output: dict[str, Any] = {
        "schema": "gyroid-coupon-nominal-mass-budget-1.0",
        "method": {
            "solid_volume_source": "signed STL mesh volume from audit_stls.py",
            "mass_formula": "solid_volume_cm3 * nominal_bulk_density_g_cm3",
            "areal_density_formula": "nominal_mass_g / (16 mm * 16 mm projected area)",
            "radiation_length_formula": "areal_density_g_cm2 / PDG-mixture X0_g_cm2",
            "projected_area_mm2": PROJECTED_AREA_MM2,
        },
        "materials": {},
        "interpretation_limits": [
            "Bulk density and alloy/ceramic composition are nominal model assumptions, not supplier-certified or measured as-built values.",
            "The model treats the CAD solid volume as fully dense material; it does not include supports, build plates, machining allowance, shrinkage or porosity.",
            "Normal-incidence areal density averages over the entire 16 x 16 mm projected footprint; it is not the distribution of individual beam-track material paths.",
            "The PDG radiation-length mixture rule is a few-percent approximation and does not replace Geant4 transport.",
            "The calculations do not estimate manufacturing service fees, minimum order charges, taxes, shipping or total procurement cost.",
        ],
    }
    for material, reference in material_reference.items():
        density = float(reference["density_g_cm3"])
        x0_mass = float(reference["pdg_approx_radiation_length_g_cm2"])
        coupons = {}
        total_mass = 0.0
        for filename, geometry in expected_files.items():
            row = by_filename[filename]
            volume_mm3 = float(row["signed_volume_mm3"])
            if volume_mm3 <= 0:
                raise ValueError(f"{filename}: STL signed volume must be positive")
            volume_cm3 = volume_mm3 / 1000.0
            mass_g = volume_cm3 * density
            areal_density_g_cm2 = mass_g / (PROJECTED_AREA_MM2 / 100.0)
            coupons[geometry] = {
                "stl_file": filename,
                "stl_sha256": row["sha256"],
                "signed_volume_mm3": volume_mm3,
                "solid_fraction": float(row["solid_fraction_of_16mm_cube"]),
                "nominal_density_g_cm3": density,
                "estimated_mass_g": mass_g,
                "normal_incidence_areal_density_g_cm2": areal_density_g_cm2,
                "nominal_radiation_lengths_X0": areal_density_g_cm2 / x0_mass,
            }
            total_mass += mass_g
        output["materials"][material] = {
            "model_name": reference["model_name"],
            "composition_mass_fraction": reference["composition_mass_fraction"],
            "nominal_density_g_cm3": density,
            "pdg_approx_radiation_length_g_cm2": x0_mass,
            "pdg_approx_radiation_length_mm": reference["pdg_approx_radiation_length_mm"],
            "coupons": coupons,
            "total_four_coupon_mass_g": total_mass,
            "four_coupon_areal_X0_range": [
                min(item["nominal_radiation_lengths_X0"] for item in coupons.values()),
                max(item["nominal_radiation_lengths_X0"] for item in coupons.values()),
            ],
        }
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mesh-audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    mesh_audit = json.loads(args.mesh_audit.read_text(encoding="utf-8"))
    result = estimate_from_mesh_audit(mesh_audit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
