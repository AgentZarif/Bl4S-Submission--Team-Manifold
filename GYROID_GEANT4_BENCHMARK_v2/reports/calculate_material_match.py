#!/usr/bin/env python3
"""Match candidate sample solid fraction to a reference Geant4 t/X0 budget.

The calculation treats a representative target as a homogeneous mixture with
solid volume fraction f over a fixed sample depth. It matches f*L/X0 for the
reference and candidate material. This is a first-order design estimate, not
a gyroid ray-by-ray transport result and not a physical coupon measurement.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path


def calculate_match(reference: dict, candidate: dict,
                    reference_solid_fraction: float = 0.5,
                    target_depth_mm: float = 16.0) -> dict:
    for label, record in (("reference", reference), ("candidate", candidate)):
        for field in ("material_mode", "material_model",
                      "material_density_g_cm3", "material_radiation_length_mm"):
            if field not in record:
                raise ValueError(f"{label} metadata missing {field}")
        if record["material_density_g_cm3"] <= 0 or record["material_radiation_length_mm"] <= 0:
            raise ValueError(f"{label} material density and radiation length must be positive")
    if not 0 < reference_solid_fraction <= 1:
        raise ValueError("reference_solid_fraction must be in (0,1]")
    if target_depth_mm <= 0:
        raise ValueError("target_depth_mm must be positive")

    ref_x0 = float(reference["material_radiation_length_mm"])
    cand_x0 = float(candidate["material_radiation_length_mm"])
    ref_density = float(reference["material_density_g_cm3"])
    cand_density = float(candidate["material_density_g_cm3"])

    reference_t_over_x0 = reference_solid_fraction * target_depth_mm / ref_x0
    candidate_fraction = reference_t_over_x0 * cand_x0 / target_depth_mm
    ref_areal_mass = reference_solid_fraction * ref_density * (target_depth_mm / 10.0)
    cand_areal_mass = candidate_fraction * cand_density * (target_depth_mm / 10.0)

    candidate_radlen_mass = cand_x0 / 10.0 * cand_density
    reference_radlen_mass = ref_x0 / 10.0 * ref_density

    report = {
        "method": "Homogeneous effective-solid-fraction estimate matching reference thickness in radiation lengths, t/X0.",
        "reference_material_mode": reference["material_mode"],
        "reference_material_model": reference["material_model"],
        "reference_density_g_cm3": ref_density,
        "reference_radiation_length_mm": ref_x0,
        "candidate_material_mode": candidate["material_mode"],
        "candidate_material_model": candidate["material_model"],
        "candidate_density_g_cm3": cand_density,
        "candidate_radiation_length_mm": cand_x0,
        "target_depth_mm": target_depth_mm,
        "reference_solid_volume_fraction": reference_solid_fraction,
        "reference_t_over_x0": reference_t_over_x0,
        "candidate_required_solid_volume_fraction": candidate_fraction,
        "candidate_fraction_percent": 100.0 * candidate_fraction,
        "reference_areal_mass_g_cm2": ref_areal_mass,
        "candidate_areal_mass_g_cm2_at_matched_t_over_x0": cand_areal_mass,
        "reference_mass_radiation_length_g_cm2": reference_radlen_mass,
        "candidate_mass_radiation_length_g_cm2": candidate_radlen_mass,
        "candidate_fraction_between_12p5_and_20_percent": bool(0.125 <= candidate_fraction <= 0.20),
        "within_physical_volume_fraction_bounds": bool(0.0 < candidate_fraction < 1.0),
        "warnings": [
            "A matched t/X0 estimate is not the same as equal areal mass.",
            "The estimate assumes homogeneous fill fraction and does not model path-by-path intersections with a gyroid.",
            "Use the logged Geant4 material properties for this material model; replace provisional density/composition with the exact approved material and measured as-built density.",
            "Printed feature resolution, shrinkage, wall thickness, open porosity and actual volume fraction must be validated for the chosen fabrication process.",
            "This calculation does not establish BL4S/DESY material approval."
        ],
    }
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--reference-solid-fraction", type=float, default=0.5)
    parser.add_argument("--target-depth-mm", type=float, default=16.0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    reference = json.loads(args.reference.read_text(encoding="utf-8"))
    candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
    report = calculate_match(reference, candidate, args.reference_solid_fraction, args.target_depth_mm)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["within_physical_volume_fraction_bounds"]:
        raise SystemExit("Candidate required solid volume fraction is outside (0,1)")


if __name__ == "__main__":
    main()
