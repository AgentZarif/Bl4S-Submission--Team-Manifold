import sys
import unittest
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports"
sys.path.insert(0, str(REPORTS))
import verify_material_radiation_lengths as audit


class RadiationLengthReferenceTests(unittest.TestCase):
    def test_nominal_alsi10mg_reference_is_reproducible(self):
        result = audit.build_reference()["materials"]["alsi10mg"]
        self.assertAlmostEqual(
            result["pdg_approx_radiation_length_g_cm2"],
            24.0363756147,
            places=8,
        )
        self.assertAlmostEqual(
            result["pdg_approx_radiation_length_mm"],
            90.0238787068,
            places=8,
        )

    def test_alumina_reference_uses_stoichiometric_mass_fractions(self):
        result = audit.build_reference()["materials"]["alumina"]
        composition = result["composition_mass_fraction"]
        self.assertAlmostEqual(composition["Al"] + composition["O"], 1.0, places=12)
        self.assertAlmostEqual(composition["pdg_approx_radiation_length_mm"], 92.7316752232, places=8)

    def test_comparison_passes_consistent_geant4_metadata(self):
        reference = audit.build_reference()["materials"]
        report = {
            "results": {
                name: {
                    "material_mode": name,
                    "geant4_material_density_g_cm3": item["density_g_cm3"],
                    "geant4_material_radiation_length_mm": item["pdg_approx_radiation_length_mm"] * 1.01,
                }
                for name, item in reference.items()
            }
        }
        result = audit.compare_geant4(report, tolerance=0.05)
        self.assertTrue(result["overall_pass"])
        self.assertTrue(all(item["pass"] for item in result["comparisons"].values()))

    def test_comparison_rejects_wrong_density_or_radiation_length(self):
        reference = audit.build_reference()["materials"]
        report = {
            "results": {
                name: {
                    "material_mode": name,
                    "geant4_material_density_g_cm3": item["density_g_cm3"],
                    "geant4_material_radiation_length_mm": item["pdg_approx_radiation_length_mm"],
                }
                for name, item in reference.items()
            }
        }
        report["results"]["alsi10mg"]["geant4_material_radiation_length_mm"] *= 1.10
        result = audit.compare_geant4(report, tolerance=0.05)
        self.assertFalse(result["overall_pass"])
        self.assertFalse(result["comparisons"]["alsi10mg"]["pass"])
        self.assertTrue(result["comparisons"]["alumina"]["pass"])

    def test_elemental_radiation_length_rejects_unknown_symbols(self):
        with self.assertRaisesRegex(ValueError, "Unsupported element"):
            audit.elemental_radiation_length_g_cm2("Xx")


if __name__ == "__main__":
    unittest.main()
