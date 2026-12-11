import unittest
import numpy as np

from analysis.gyroid_axial_moment_fingerprint import interval_moments


class AxialMomentTests(unittest.TestCase):
    def test_one_uniform_chord_matches_analytic_moments(self):
        result = interval_moments(np.array([[-2.0, 2.0]]), 0.0, 0.0, 8.0)
        self.assertAlmostEqual(result["a0_path_mm"], 4.0, places=12)
        self.assertAlmostEqual(result["a1_lever_mm2"], 32.0, places=12)
        self.assertAlmostEqual(result["a2_lever_mm3"], 256.0 + 16.0 / 3.0, places=12)
        self.assertEqual(result["chord_count"], 1)
        self.assertAlmostEqual(result["material_z_centroid_mm"], 0.0, places=12)
        self.assertAlmostEqual(result["material_z_variance_mm2"], 4.0 / 3.0, places=12)
        self.assertAlmostEqual(
            result["normalized_moment_determinant_mm2"], 4.0 / 3.0, places=12
        )

    def test_two_separated_chords_retain_multiplicity_and_depth_spread(self):
        result = interval_moments(
            np.array([[-4.0, -2.0], [2.0, 4.0]]), 0.0, 0.0, 8.0
        )
        self.assertEqual(result["chord_count"], 2)
        self.assertAlmostEqual(result["a0_path_mm"], 4.0, places=12)
        self.assertAlmostEqual(result["material_z_centroid_mm"], 0.0, places=12)
        self.assertAlmostEqual(result["material_z_variance_mm2"], 28.0 / 3.0, places=12)
        self.assertAlmostEqual(result["normalized_moment_determinant_mm2"], 28.0 / 3.0, places=12)

    def test_sloped_track_uses_path_length_not_z_length(self):
        result = interval_moments(np.array([[-2.0, 2.0]]), 0.3, 0.4, 8.0)
        self.assertAlmostEqual(result["a0_path_mm"], 4.0 * np.sqrt(1.25), places=12)
        self.assertAlmostEqual(result["material_z_centroid_mm"], 0.0, places=12)
        self.assertAlmostEqual(result["material_z_variance_mm2"], 4.0 / 3.0, places=12)

    def test_empty_ray_has_zero_path_and_no_axial_centroid(self):
        result = interval_moments(np.empty((0, 2)), 0.0, 0.0, 8.0)
        self.assertEqual(result["a0_path_mm"], 0.0)
        self.assertEqual(result["a1_lever_mm2"], 0.0)
        self.assertEqual(result["a2_lever_mm3"], 0.0)
        self.assertEqual(result["chord_count"], 0)
        self.assertIsNone(result["material_z_centroid_mm"])
        self.assertIsNone(result["normalized_moment_determinant_mm2"])

    def test_overlapping_intervals_are_rejected(self):
        with self.assertRaises(ValueError):
            interval_moments(np.array([[-3.0, 1.0], [0.0, 2.0]]), 0.0, 0.0)


if __name__ == "__main__":
    unittest.main()
