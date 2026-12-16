import sys
import unittest
from pathlib import Path

ANALYSIS_DIR = Path(__file__).resolve().parents[1] / "analysis"
sys.path.insert(0, str(ANALYSIS_DIR))

from calculate_elsa_readout_mode_sensitivity import (
    MIMOSA26_FRAME_CADENCE_HZ,
    analyze_rate,
    build_report,
)


class TestElsaReadoutModeSensitivity(unittest.TestCase):
    def test_legacy_eudet_reference_matches_poisson_occupancy(self):
        row = analyze_rate(4_000.0)
        self.assertAlmostEqual(row["mean_triggers_per_115p2us_period"], 0.4608, places=12)
        self.assertAlmostEqual(
            row["probability_two_or_more_triggers_per_period"],
            0.07855829894431687,
            places=12,
        )
        self.assertAlmostEqual(row["mean_triggers_per_double_frame_window"], 0.9216, places=12)
        self.assertAlmostEqual(
            row["probability_two_or_more_triggers_per_double_frame_window"],
            0.23543010166096512,
            places=12,
        )

    def test_frame_cadence_equivalent_is_not_a_strict_trigger_ceiling(self):
        row = analyze_rate(MIMOSA26_FRAME_CADENCE_HZ)
        self.assertAlmostEqual(row["mean_triggers_per_115p2us_period"], 1.0, places=12)
        self.assertAlmostEqual(
            row["probability_two_or_more_triggers_per_period"],
            0.26424111765711533,
            places=12,
        )
        self.assertAlmostEqual(row["mean_triggers_per_double_frame_window"], 2.0, places=12)
        self.assertAlmostEqual(
            row["probability_two_or_more_triggers_per_double_frame_window"],
            0.5939941502901619,
            places=12,
        )

    def test_elsa_aida_rate_scenarios_have_multiple_triggers_per_frame(self):
        row90 = analyze_rate(90_000.0)
        row100 = analyze_rate(100_000.0)
        row115 = analyze_rate(115_000.0)
        self.assertAlmostEqual(row90["mean_triggers_per_115p2us_period"], 10.368, places=12)
        self.assertAlmostEqual(row100["mean_triggers_per_115p2us_period"], 11.52, places=12)
        self.assertAlmostEqual(row115["mean_triggers_per_115p2us_period"], 13.248, places=12)
        self.assertAlmostEqual(row90["mean_triggers_per_double_frame_window"], 20.736, places=12)
        self.assertAlmostEqual(row100["mean_triggers_per_double_frame_window"], 23.04, places=12)
        self.assertAlmostEqual(row115["mean_triggers_per_double_frame_window"], 26.496, places=12)
        self.assertGreater(row100["probability_two_or_more_triggers_per_period"], 0.9998)
        self.assertGreater(row100["probability_two_or_more_triggers_per_double_frame_window"], 0.99999999)

    def test_custom_shutter_period_uses_generic_double_frame_window_keys(self):
        row = analyze_rate(10_000.0, shutter_period_us=100.0)
        self.assertEqual(row["minimum_busy_window_us"], 100.0)
        self.assertEqual(row["maximum_double_frame_busy_window_us"], 200.0)
        self.assertAlmostEqual(row["mean_triggers_per_double_frame_window"], 2.0, places=12)
        self.assertAlmostEqual(
            row["probability_two_or_more_triggers_per_double_frame_window"],
            0.5939941502901619,
            places=12,
        )

    def test_probability_of_next_trigger_within_25ns_tick(self):
        row = analyze_rate(100_000.0)
        self.assertAlmostEqual(
            row["probability_next_trigger_within_one_25ns_tick"],
            0.0024968776025399153,
            places=12,
        )

    def test_probabilities_are_normalized_and_bounded(self):
        for rate in (1.0, 4_000.0, MIMOSA26_FRAME_CADENCE_HZ, 100_000.0, 115_000.0):
            row = analyze_rate(rate)
            self.assertAlmostEqual(
                row["probability_zero_triggers_per_period"]
                + row["probability_one_trigger_per_period"]
                + row["probability_two_or_more_triggers_per_period"],
                1.0,
                places=12,
            )
            self.assertTrue(0.0 <= row["probability_next_trigger_within_one_25ns_tick"] <= 1.0)

    def test_invalid_values_are_rejected(self):
        for rate in (0.0, -1.0, float("nan"), float("inf")):
            with self.subTest(rate=rate):
                with self.assertRaises(ValueError):
                    analyze_rate(rate)
        for shutter, tick in ((0.0, 25.0), (115.2, 0.0), (float("nan"), 25.0)):
            with self.subTest(shutter=shutter, tick=tick):
                with self.assertRaises(ValueError):
                    analyze_rate(100_000.0, shutter_period_us=shutter, time_reference_tick_ns=tick)

    def test_reference_report_separates_eudet_and_aida_modes(self):
        report = build_report()
        rows = {row["key"]: row for row in report["scenarios"]}
        self.assertIn("legacy_eudet_high_time_resolution_reference", rows)
        self.assertIn("elsa_anemone_aida_tlu_2025_test_100khz", rows)
        self.assertEqual(rows["elsa_anemone_aida_tlu_2025_test_100khz"]["evidence_class"], "elsa_specific_2025_trigger_test")
        self.assertAlmostEqual(report["readout_reference"]["maximum_double_frame_busy_window_us"], 230.4)
        self.assertIn(
            "busy time between one and two rolling-shutter periods",
            report["readout_reference"]["busy_window_interpretation"],
        )
        self.assertTrue(any("not interchangeable" in value for value in report["interpretation_limits"]))


if __name__ == "__main__":
    unittest.main()
