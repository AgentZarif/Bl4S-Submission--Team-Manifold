#!/usr/bin/env python3
"""Independently cross-check Geant4 radiation lengths against a PDG mixture rule.

The elemental approximation is
  X0 = 716.4 A / [Z (Z+1) ln(287/sqrt(Z))] g cm^-2
and compounds use 1/X0 = sum_i w_i/X0_i.
The formula is a few-percent approximation to detailed Tsai radiation lengths;
this script uses a 5% screening tolerance and is not a precision substitute
for Geant4 or a certified material datasheet.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

ELEMENTS = {
    "Al": {"atomic_weight_g_mol": 26.9815385, "atomic_number": 13},
    "Si": {"atomic_weight_g_mol": 28.085, "atomic_number": 14},
    "Mg": {"atomic_weight_g_mol": 24.305, "atomic_number": 12},
    "O": {"atomic_weight_g_mol": 15.999, "atomic_number": 8},
}
MATERIALS = {
    "alsi10mg": {
        "composition_mass_fraction": {"Al": 0.900, "Si": 0.097, "Mg": 0.003},
        "density_g_cm3": 2.67,
        "model_name": "AlSi10Mg_Nominal",
    },
    "alumina": {
        "composition_mass_fraction": {
            "Al": 2.0 * ELEMENTS["Al"]["atomic_weight_g_mol"]
            / (2.0 * ELEMENTS["Al"]["atomic_weight_g_mol"]
               + 3.0 * ELEMENTS["O"]["atomic_weight_g_mol"]),
            "O": 3.0 * ELEMENTS["O"]["atomic_weight_g_mol"]
            / (2.0 * ELEMENTS["Al"]["atomic_weight_g_mol"]
               + 3.0 * ELEMENTS["O"]["atomic_weight_g_mol"]),
        },
        "density_g_cm3": 3.04,
        "model_name": "Al2O3_DLP_Sintered_Approx",
    },
}


def elemental_radiation_length_g_cm2(symbol: str) -> float:
    try:
        element = ELEMENTS[symbol]
    except KeyError as exc:
        raise ValueError(f"Unsupported element in PDG reference: {symbol}") from exc
    a = float(element["atomic_weight_g_mol"])
    z = int(element["atomic_number"])
    return 716.4 * a / (z * (z + 1) * math.log(287.0 / math.sqrt(z)))


def mixture_radiation_length_g_cm2(composition: dict[str, float]) -> float:
    if not composition or any(weight < 0 for weight in composition.values()):
        raise ValueError("Composition must contain non-negative mass fractions")
    total = sum(composition.values())
    if not math.isclose(total, 1.0, rel_tol=0.0, abs_tol=1.0e-9):
        raise ValueError(f"Mass fractions must sum to one; got {total}")
    inverse = sum(
        weight / elemental_radiation_length_g_cm2(symbol)
        for symbol, weight in composition.items()
    )
    return 1.0 / inverse


def build_reference() -> dict[str, Any]:
    output: dict[str, Any] = {
        "schema": "gyroid-pdg-radiation-length-crosscheck-1.0",
        "method": {
            "elemental_formula": "716.4*A/[Z*(Z+1)*ln(287/sqrt(Z))] g cm^-2",
            "mixture_rule": "1/X0_mix = sum_i w_i/X0_i",
            "reference_quality": "few-percent approximate elemental fit",
            "screening_relative_tolerance": 0.05,
            "units": {
                "mass_radiation_length": "g cm^-2",
                "length_radiation_length": "mm",
            },
        },
        "materials": {},
        "limitations": [
            "PDG elemental formula is an approximate fit, not a precision Tsai calculation.",
            "Mixture/compound radiation length is estimated with the mass-fraction mixture rule.",
            "The AlSi10Mg composition and density are nominal model assumptions, not supplier-certified or measured coupon properties.",
            "The alumina composition is stoichiometric Al2O3 but the specified density is an effective porous-wall model density.",
            "Agreement with this check validates only the approximate radiation-length input, not the complete multiple-scattering or detector-response simulation.",
        ],
    }
    for name, spec in MATERIALS.items():
        x0_mass = mixture_radiation_length_g_cm2(spec["composition_mass_fraction"])
        density = float(spec["density_g_cm3"])
        output["materials"][name] = {
            "model_name": spec["model_name"],
            "composition_mass_fraction": spec["composition_mass_fraction"],
            "density_g_cm3": density,
            "pdg_approx_radiation_length_g_cm2": x0_mass,
            "pdg_approx_radiation_length_mm": 10.0 * x0_mass / density,
        }
    return output


def compare_geant4(report: dict[str, Any], tolerance: float = 0.05) -> dict[str, Any]:
    results = report.get("results", {})
    references = build_reference()["materials"]
    comparisons = {}
    for material, reference in references.items():
        if material not in results:
            raise ValueError(f"Material pilot report is missing {material}")
        actual = results[material]
        if actual.get("material_mode") != material:
            raise ValueError(f"{material}: material_mode metadata mismatch")
        actual_model = actual.get("geant4_material_model")
        expected_model = reference["model_name"]
        if actual_model is not None and actual_model != expected_model:
            raise ValueError(
                f"{material}: Geant4 model {actual_model!r} != expected {expected_model!r}"
            )
        density = float(actual["geant4_material_density_g_cm3"])
        x0_mm = float(actual["geant4_material_radiation_length_mm"])
        expected_density = float(reference["density_g_cm3"])
        expected_x0 = float(reference["pdg_approx_radiation_length_mm"])
        density_rel = abs(density - expected_density) / expected_density
        x0_rel = abs(x0_mm - expected_x0) / expected_x0
        comparisons[material] = {
            "geant4_density_g_cm3": density,
            "reference_density_g_cm3": expected_density,
            "relative_density_difference": density_rel,
            "geant4_radiation_length_mm": x0_mm,
            "pdg_approx_radiation_length_mm": expected_x0,
            "relative_radiation_length_difference": x0_rel,
            "pass": density_rel <= tolerance and x0_rel <= tolerance,
        }
    return {
        "schema": "gyroid-pdg-radiation-length-comparison-1.0",
        "relative_tolerance": tolerance,
        "comparisons": comparisons,
        "overall_pass": all(item["pass"] for item in comparisons.values()),
        "limitations": build_reference()["limitations"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--material-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--relative-tolerance", type=float, default=0.05)
    args = parser.parse_args()
    if not math.isfinite(args.relative_tolerance) or not 0 < args.relative_tolerance < 0.5:
        raise SystemExit("--relative-tolerance must be between 0 and 0.5")
    source = json.loads(args.material_report.read_text(encoding="utf-8"))
    result = {
        "reference": build_reference(),
        "geant4_comparison": compare_geant4(source, args.relative_tolerance),
        "source_material_report": str(args.material_report),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not result["geant4_comparison"]["overall_pass"]:
        raise SystemExit("Geant4 radiation-length cross-check failed")


if __name__ == "__main__":
    main()
