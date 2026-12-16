import math
import sys
import unittest
from pathlib import Path

import numpy as np

REPORT_DIR = Path(__file__).resolve().parents[1] / "reports"
sys.path.insert(0, str(REPORT_DIR))
from reproduce_material_resolution_sensitivity import (
    analytic_delta_theta_noise_sigma_mrad,
    reconstruct_w68,
)


class TestMaterialResolutionSensitivity(unittest.TestCase):
    def test_three_micrometre_hit_resolution_gives_0p12_mrad_angle_noise(self):
        self.assertAlmostEqual(
            analytic_delta_theta_noise_sigma_mrad(3.0), 0.12, places=12
        )

    def test_mimosa26_literature_reference_resolution_maps_to_0p1296_mrad(self):
        self.assertAlmostEqual(
            analytic_delta_theta_noise_sigma_mrad(3.24), 0.1296, places=12
        )

    def test_angle_noise_scales_linearly_with_hit_resolution(self):
        self.assertAlmostEqual(
            analytic_delta_theta_noise_sigma_mrad(6.0),
            2.0 * analytic_delta_theta_noise_sigma_mrad(3.0),
            places=12,
        )

    def test_reconstruction_returns_zero_width_for_identical_straight_tracks(self):
        hits = np.zeros((8, 6, 2), dtype=float)
        wx, wy, count = reconstruct_w68(hits)
        self.assertEqual(count, 8)
        self.assertEqual(wx, 0.0)
        self.assertEqual(wy, 0.0)

    def test_added_noise_is_reproducible_for_fixed_seed(self):
        hits = np.zeros((400, 6, 2), dtype=float)
        first = reconstruct_w68(hits, extra_noise_sigma_um=math.sqrt(7.0), noise_seed=1234)
        second = reconstruct_w68(hits, extra_noise_sigma_um=math.sqrt(7.0), noise_seed=1234)
        self.assertEqual(first, second)

    def test_invalid_resolution_inputs_are_rejected(self):
        for value in (0.0, -1.0, float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    analytic_delta_theta_noise_sigma_mrad(value)


if __name__ == "__main__":
    unittest.main()
