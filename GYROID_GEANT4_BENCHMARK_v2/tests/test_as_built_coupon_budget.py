import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path

REPORT = Path(__file__).resolve().parents[1] / "reports" / "audit_as_built_coupon_budget.py"
SPEC = importlib.util.spec_from_file_location("as_built_budget", REPORT)
audit = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(audit)


class AsBuiltCouponBudgetTests(unittest.TestCase):
    def rows(self):
        masses = {
            "network4": 5.461574979,
            "network8": 5.461824891,
            "sheet4": 5.502423576,
            "sheet8": 5.470238862,
        }
        return [
            {
                "geometry": geometry,
                "mass_g": mass,
                "dx_mm": 16.0,
                "dy_mm": 16.0,
                "dz_mm": 16.0,
            }
            for geometry, mass in masses.items()
        ]

    def test_asbuilt_mass_and_dimensions_reproduce_nominal_alloy_material_budget(self):
        result = audit.audit_measurements(
            self.rows(),
            material_name="nominal AlSi10Mg",
            material_density_g_cm3=2.67,
            radiation_length_g_cm2=24.0363756147,
            areal_density_matching_tolerance=0.02,
        )
        self.assertEqual(result["evidence_layer"], "physical_metrology_input")
        self.assertAlmostEqual(
            result["measurement_summary"]["total_measured_mass_g"],
            21.896062308,
            places=7,
        )
        self.assertAlmostEqual(
            result["coupons"]["network4"]["normal_incidence_areal_density_g_cm2"],
            2.1334277262,
            places=8,
        )
        self.assertAlmostEqual(
            result["coupons"]["network4"]["normal_incidence_radiation_lengths_X0"],
            0.08875829536,
            places=9,
        )
        self.assertAlmostEqual(
            result["coupons"]["network4"]["coupon_relative_density_fraction_vs_solid_reference"],
            0.4993978759765625,
            places=12,
        )
        self.assertTrue(
            result["measurement_summary"]["all_four_within_matching_tolerance"]
        )

    def test_uncertainty_propagation_includes_mass_dimensions_and_material_x0(self):
        rows = self.rows()
        for row in rows:
            row.update({
                "mass_uncertainty_g": 0.01,
                "dx_uncertainty_mm": 0.05,
                "dy_uncertainty_mm": 0.05,
                "dz_uncertainty_mm": 0.05,
            })
        result = audit.audit_measurements(
            rows,
            material_name="nominal AlSi10Mg",
            material_density_g_cm3=2.67,
            radiation_length_g_cm2=24.0363756147,
            material_density_relative_uncertainty=0.005,
            radiation_length_relative_uncertainty=0.01,
        )
        coupon = result["coupons"]["network4"]
        self.assertGreater(coupon["normal_incidence_areal_density_1sigma_g_cm2"], 0)
        self.assertGreater(coupon["normal_incidence_radiation_lengths_1sigma_X0"], 0)
        self.assertGreater(coupon["coupon_relative_density_fraction_1sigma"], 0)

    def test_missing_duplicate_or_unknown_geometry_is_rejected(self):
        rows = self.rows()
        with self.assertRaisesRegex(ValueError, "exactly once"):
            audit.audit_measurements(
                rows[:-1],
                material_name="alloy",
                material_density_g_cm3=2.67,
                radiation_length_g_cm2=24.0,
            )
        duplicate = self.rows()
        duplicate[-1]["geometry"] = "network4"
        with self.assertRaisesRegex(ValueError, "exactly once"):
            audit.audit_measurements(
                duplicate,
                material_name="alloy",
                material_density_g_cm3=2.67,
                radiation_length_g_cm2=24.0,
            )

    def test_invalid_mass_or_dimensions_are_rejected(self):
        rows = self.rows()
        rows[0]["mass_g"] = 0.0
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            audit.audit_measurements(
                rows,
                material_name="alloy",
                material_density_g_cm3=2.67,
                radiation_length_g_cm2=24.0,
            )

    def test_csv_reader_requires_all_uncertainty_columns_or_none(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(
                    stream,
                    fieldnames=["geometry", "mass_g", "dx_mm", "dy_mm", "dz_mm",
                                "mass_uncertainty_g"],
                )
                writer.writeheader()
                for row in self.rows():
                    writer.writerow(row)
            with self.assertRaisesRegex(ValueError, "all four uncertainty columns"):
                audit.read_coupon_csv(path)

    def test_csv_reader_rejects_duplicate_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "measurements.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(self.rows()[0]))
                writer.writeheader()
                rows = self.rows()
                rows[3]["geometry"] = "network4"
                writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, "duplicate geometry"):
                audit.read_coupon_csv(path)


if __name__ == "__main__":
    unittest.main()
