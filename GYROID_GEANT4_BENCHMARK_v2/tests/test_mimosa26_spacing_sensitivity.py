import math
import sys
import unittest
from pathlib import Path

ANALYSIS_DIR = Path(__file__).resolve().parents[1] / "analysis"
sys.path.insert(0, str(ANALYSIS_DIR))
from calculate_mimosa26_spacing_sensitivity import (
    build_material_budget_comparison,
    build_report,
    estimate_geometry,
)


class Mimosa26SpacingSensitivityTests(unittest.TestCase):
    def test_current_simulation_geometry_reproduces_0p1296_mrad_at_3p24_um(self):
        result = estimate_geometry(
            spacing_mm=25.0, target_gap_mm=50.0, per_plane_resolution_um=3.24
        )
        self.assertAlmostEqual(result["delta_theta_readout_rms_mrad"], 0.1296, places=12)
        self.assertAlmostEqual(result["upstream_intercept_at_sample_rms_um"], 3.24 * math.sqrt(7.0 / 3.0), places=12)

    def test_slope_difference_scales_inverse_linearly_with_arm_spacing(self):
        short = estimate_geometry(
            spacing_mm=20.0, target_gap_mm=50.0, per_plane_resolution_um=3.24
        )
        long = estimate_geometry(
            spacing_mm=40.0, target_gap_mm=50.0, per_plane_resolution_um=3.24
        )
        self.assertAlmostEqual(
            short["delta_theta_readout_rms_mrad"],
            2.0 * long["delta_theta_readout_rms_mrad"],
            places=12,
        )

    def test_published_spacing_reference_is_not_mislabelled_as_anemone_setting(self):
        report = build_report()
        literature = report["literature_context"]
        self.assertEqual(literature["published_eudet_type_adjacent_plane_spacing_range_mm"], [20, 150])
        self.assertIn("not a confirmed ANEMONE layout", literature["facility_note"])

    def test_published_material_budget_increase_is_recorded_as_literature_context(self):
        report = build_report()
        budget = report["literature_context"]["published_eudet_type_total_telescope_material_budget"]
        self.assertEqual(budget["20_mm_spacing"], 4.8e-3)
        self.assertEqual(budget["150_mm_spacing"], 7.0e-3)
        self.assertEqual(budget["unit"], "fraction_of_radiation_length")

    def test_150mm_spacing_gives_expected_readout_only_rms(self):
        result = estimate_geometry(
            spacing_mm=150.0, target_gap_mm=50.0, per_plane_resolution_um=3.24
        )
        self.assertAlmostEqual(result["delta_theta_readout_rms_mrad"], 0.0216, places=12)

    def test_build_report_contains_both_resolution_references_and_current_layout(self):
        report = build_report((20.0, 25.0), (3.0, 3.24), 50.0)
        self.assertEqual(len(report["scenarios"]), 4)
        current = report["current_simulation_reference"]
        self.assertAlmostEqual(current["delta_theta_readout_rms_mrad"], 0.12, places=12)

    def test_current_geant4_silicon_only_material_budget_is_reproduced(self):
        result = build_material_budget_comparison()
        current = result["current_geant4_tracker_model"]
        self.assertEqual(current["silicon_total_thickness_um"], 300.0)
        self.assertAlmostEqual(current["total_modelled_x_over_x0"], 0.00320341697811, places=13)
        self.assertEqual(current["kapton_x_over_x0"], 0.0)

    def test_published_eudet_plane_stack_includes_silicon_and_two_kapton_foils(self):
        result = build_material_budget_comparison()
        stack = result["published_eudet_type_sensor_stack_reference"]
        self.assertEqual(stack["silicon_total_thickness_um"], 324.0)
        self.assertEqual(stack["kapton_total_thickness_um"], 300.0)
        self.assertAlmostEqual(stack["single_plane_stack_x_over_x0"], 7.516850841e-4, places=12)

    def test_published_telescope_reference_excludes_dut_material(self):
        result = build_material_budget_comparison()
        scope = result["published_telescope_budget_scope"]
        self.assertTrue(scope["includes_six_mimosa26_planes_and_telescope_mechanics"])
        self.assertFalse(scope["includes_device_under_test_or_user_sample"])
        self.assertTrue(scope["dut_material_budget_is_separate"])
        self.assertTrue(
            scope["dut_material_budget_includes_user_device_and_associated_material_such_as_pcbs_and_cooling"]
        )
        self.assertEqual(scope["source_figure_budget_labels"]["sensor_plane_stack"], "epsilon_M26")
        self.assertEqual(
            scope["source_figure_budget_labels"]["device_under_test_and_associated_material"],
            "epsilon_DUT",
        )

    def test_published_full_telescope_budgets_exceed_current_model(self):
        result = build_material_budget_comparison()
        narrow, wide = result["published_eudet_type_complete_telescope_references"]
        self.assertAlmostEqual(narrow["published_total_telescope_x_over_x0"], 4.8e-3)
        self.assertAlmostEqual(wide["published_total_telescope_x_over_x0"], 7.0e-3)
        self.assertAlmostEqual(narrow["additional_x_over_x0_vs_current_geant4_model"], 0.00159658302189, places=13)
        self.assertAlmostEqual(wide["additional_x_over_x0_vs_current_geant4_model"], 0.00379658302189, places=13)
        self.assertGreater(wide["percent_more_material_than_current_model"], 100.0)

    def test_spacing_report_exposes_material_budget_comparison(self):
        report = build_report((25.0,), (3.24,), 50.0)
        self.assertIn("material_budget_comparison", report)
        self.assertEqual(
            len(report["material_budget_comparison"]["published_eudet_type_complete_telescope_references"]),
            2,
        )

    def test_material_budget_rejects_invalid_plane_count(self):
        for plane_count in (0, -1, True, 2.5, 5, 7):
            with self.subTest(plane_count=plane_count):
                with self.assertRaises(ValueError):
                    build_material_budget_comparison(plane_count=plane_count)

    def test_invalid_spacing_or_resolution_is_rejected(self):
        for spacing, resolution in ((0.0, 3.24), (25.0, -1.0), (float("nan"), 3.24)):
            with self.subTest(spacing=spacing, resolution=resolution):
                with self.assertRaises(ValueError):
                    estimate_geometry(
                        spacing_mm=spacing,
                        target_gap_mm=50.0,
                        per_plane_resolution_um=resolution,
                    )


if __name__ == "__main__":
    unittest.main()
