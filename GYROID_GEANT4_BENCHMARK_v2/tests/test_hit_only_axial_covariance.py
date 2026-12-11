import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "postprocessing"))

from compare_hit_only_axial_covariance import (
    GEOMETRIES,
    build_cad_descriptor_maps,
    covariance_maps,
    reconstruct_hit_only_position_angle,
)


class TestHitOnlyAxialCovariance(unittest.TestCase):
    def test_reconstruction_reads_only_hit_columns_and_fits_exit_state(self):
        z = np.array([-75.0, -50.0, -25.0, 25.0, 50.0, 75.0])
        rows = ["event,plane,x_mm,y_mm,target_path_mm,truth_tx_mrad"]
        for event in range(4):
            x0 = -1.5 + 0.2 * event
            y0 = 0.5 - 0.1 * event
            tx_up = 0.001 * (event + 1)
            ty_up = -0.0005 * (event + 1)
            dtx = 0.15 * (event + 1)  # mrad
            dty = -0.08 * (event + 1)  # mrad
            dx_exit = 0.03 * (event + 1)
            dy_exit = -0.02 * (event + 1)
            for plane, zz in enumerate(z):
                if plane < 3:
                    xx = x0 + tx_up * zz
                    yy = y0 + ty_up * zz
                else:
                    x_exit = x0 + tx_up * 8.0 + dx_exit
                    y_exit = y0 + ty_up * 8.0 + dy_exit
                    xx = x_exit + (tx_up + dtx / 1000.0) * (zz - 8.0)
                    yy = y_exit + (ty_up + dty / 1000.0) * (zz - 8.0)
                rows.append(
                    f"{event},{plane},{xx:.12g},{yy:.12g},999,888"
                )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hits.csv"
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            features, audit = reconstruct_hit_only_position_angle(path)

        self.assertEqual(features.shape, (4, 6))
        self.assertEqual(audit["columns_read"], ["event", "plane", "x_mm", "y_mm"])
        self.assertIn("target_path_mm", audit["columns_excluded"])
        self.assertIn("truth_tx_mrad", audit["columns_excluded"])
        np.testing.assert_allclose(features[:, 0], [-1.5, -1.3, -1.1, -0.9], atol=1e-9)
        np.testing.assert_allclose(features[:, 1], [0.5, 0.4, 0.3, 0.2], atol=1e-9)
        np.testing.assert_allclose(features[:, 2], [0.03, 0.06, 0.09, 0.12], atol=1e-9)
        np.testing.assert_allclose(features[:, 3], [-0.02, -0.04, -0.06, -0.08], atol=1e-9)
        np.testing.assert_allclose(features[:, 4], [0.15, 0.30, 0.45, 0.60], atol=1e-9)
        np.testing.assert_allclose(features[:, 5], [-0.08, -0.16, -0.24, -0.32], atol=1e-9)

    def test_covariance_entries_match_known_synthetic_sample(self):
        rows = []
        for k in range(4):
            rows.append((
                -0.5, 0.5,
                float(k), float(2 * k),
                float(2 * k), float(-3 * k),
            ))
        maps, counts = covariance_maps(np.asarray(rows), min_tracks=4)
        self.assertEqual(counts[7, 4], 4)
        self.assertAlmostEqual(maps["var_dxexit_mm2"][7, 4], 5.0 / 3.0)
        self.assertAlmostEqual(
            maps["cov_dxexit_dtheta_x_mm_mrad"][7, 4], 10.0 / 3.0
        )
        self.assertAlmostEqual(maps["var_dtheta_x_mrad2"][7, 4], 20.0 / 3.0)
        self.assertAlmostEqual(maps["var_dyexit_mm2"][7, 4], 20.0 / 3.0)
        self.assertAlmostEqual(
            maps["cov_dyexit_dtheta_y_mm_mrad"][7, 4], -10.0
        )
        self.assertAlmostEqual(maps["var_dtheta_y_mrad2"][7, 4], 15.0)

    def test_cad_descriptor_maps_use_center_plane_coordinates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "moments.npz"
            x = np.array([-0.5, -0.4, 0.5, 0.6])
            y = np.array([-0.5, -0.4, 0.5, 0.6])
            arrays = {
                "x_target_center_mm": x,
                "y_target_center_mm": y,
            }
            for geometry in GEOMETRIES:
                arrays[f"{geometry}_a0_path_mm"] = np.array([1., 3., 5., 7.])
                arrays[f"{geometry}_a1_lever_mm2"] = np.array([2., 4., 6., 8.])
                arrays[f"{geometry}_a2_lever_mm3"] = np.array([3., 5., 7., 9.])
                arrays[f"{geometry}_chord_count"] = np.array([1., 3., 5., 7.])
                arrays[f"{geometry}_normalized_moment_determinant_mm2"] = np.array(
                    [4., 6., 8., 10.]
                )
            np.savez_compressed(path, **arrays)
            maps, audit = build_cad_descriptor_maps(path, min_rays=2)
        self.assertEqual(audit["rays"], 4)
        self.assertEqual(maps["network4"]["a0_path_mm"].shape, (16, 8))
        self.assertAlmostEqual(maps["network4"]["a0_path_mm"][7, 3], 2.0)
        self.assertAlmostEqual(maps["network4"]["a0_path_mm"][8, 4], 6.0)


if __name__ == "__main__":
    unittest.main()
