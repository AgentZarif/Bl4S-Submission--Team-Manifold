import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
from calculate_material_match import calculate_match


class TestMaterialMatch(unittest.TestCase):
    def test_same_material_returns_same_fill_fraction(self):
        material = {
            "material_mode": "pla",
            "material_model": "PLA test",
            "material_density_g_cm3": 1.24,
            "material_radiation_length_mm": 315.4,
        }
        report = calculate_match(material, material, 0.5, 16.0)
        self.assertAlmostEqual(report["candidate_required_solid_volume_fraction"], 0.5)
        self.assertAlmostEqual(report["reference_t_over_x0"], 8.0 / 315.4)

    def test_reference_t_over_x0_is_matched(self):
        reference = {
            "material_mode": "pla",
            "material_model": "PLA reference",
            "material_density_g_cm3": 1.24,
            "material_radiation_length_mm": 315.4,
        }
        candidate = {
            "material_mode": "alumina",
            "material_model": "Al2O3 candidate",
            "material_density_g_cm3": 3.04,
            "material_radiation_length_mm": 92.0,
        }
        report = calculate_match(reference, candidate, 0.5, 16.0)
        candidate_t_over_x0 = (
            report["candidate_required_solid_volume_fraction"] * 16.0 / 92.0
        )
        self.assertAlmostEqual(candidate_t_over_x0, report["reference_t_over_x0"])
        self.assertNotAlmostEqual(
            report["candidate_areal_mass_g_cm2_at_matched_t_over_x0"],
            report["reference_areal_mass_g_cm2"],
        )

    def test_invalid_radiation_length_is_rejected(self):
        reference = {
            "material_mode": "pla",
            "material_model": "PLA",
            "material_density_g_cm3": 1.24,
            "material_radiation_length_mm": 0.0,
        }
        with self.assertRaises(ValueError):
            calculate_match(reference, reference)

    def test_candidate_fraction_out_of_bounds_is_reported(self):
        reference = {
            "material_mode": "ref",
            "material_model": "Reference",
            "material_density_g_cm3": 1.0,
            "material_radiation_length_mm": 1000.0,
        }
        candidate = {
            "material_mode": "candidate",
            "material_model": "Candidate",
            "material_density_g_cm3": 1.0,
            "material_radiation_length_mm": 3000.0,
        }
        report = calculate_match(reference, candidate, 0.5, 16.0)
        self.assertFalse(report["within_physical_volume_fraction_bounds"])


if __name__ == "__main__":
    unittest.main()
