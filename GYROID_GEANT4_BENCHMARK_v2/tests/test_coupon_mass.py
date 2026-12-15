import sys
import unittest
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports"
sys.path.insert(0, str(REPORTS))
import estimate_coupon_mass as estimator


class CouponMassBudgetTests(unittest.TestCase):
    def make_mesh_audit(self):
        volumes = {
            "network_4mm_submission_centered.stl": 2045.5337,
            "network_8mm_submission_centered.stl": 2045.6273,
            "sheet_4mm_submission_centered.stl": 2060.8328,
            "sheet_8mm_submission_centered.stl": 2048.7786,
        }
        return {
            "results": [
                {
                    "file": name,
                    "sha256": f"hash-{index}",
                    "signed_volume_mm3": volume,
                    "solid_fraction_of_16mm_cube": volume / 4096.0,
                }
                for index, (name, volume) in enumerate(volumes.items())
            ]
        }

    def test_nominal_alloy_coupon_mass_and_four_coupon_total(self):
        result = estimator.estimate_from_mesh_audit(self.make_mesh_audit())
        alloy = result["materials"]["alsi10mg"]
        self.assertAlmostEqual(
            alloy["coupons"]["network4"]["estimated_mass_g"], 5.461575979, places=6
        )
        self.assertAlmostEqual(
            alloy["total_four_coupon_mass_g"], 21.89609, places=4
        )

    def test_material_models_have_similar_nominal_normal_incidence_areal_X0(self):
        result = estimator.estimate_from_mesh_audit(self.make_mesh_audit())
        alloy = result["materials"]["alsi10mg"]
        alumina = result["materials"]["alumina"]
        alloy_mean = sum(
            item["nominal_radiation_lengths_X0"]
            for item in alloy["coupons"].values()
        ) / 4.0
        alumina_mean = sum(
            item["nominal_radiation_lengths_X0"]
            for item in alumina["coupons"].values()
        ) / 4.0
        self.assertLess(abs(alloy_mean - alumina_mean) / alloy_mean, 0.05)
        self.assertGreater(alloy_mean, 0.08)
        self.assertLess(alloy_mean, 0.10)

    def test_nonpositive_stl_volume_is_rejected(self):
        mesh = self.make_mesh_audit()
        mesh["results"][0]["signed_volume_mm3"] = -1.0
        with self.assertRaisesRegex(ValueError, "volume must be positive"):
            estimator.estimate_from_mesh_audit(mesh)


if __name__ == "__main__":
    unittest.main()
