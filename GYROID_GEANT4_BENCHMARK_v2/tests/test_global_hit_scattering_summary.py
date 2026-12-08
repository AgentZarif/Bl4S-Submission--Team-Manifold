import csv
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "postprocessing"))

from summarize_global_hit_scattering import reconstruct_hit_only, summarize_angles


class TestGlobalHitScatteringSummary(unittest.TestCase):
    def write_tracks(self, path: Path, x_offset: float = 0.0, down_kick_x: float = 2.0):
        z = [-75, -50, -25, 25, 50, 75]
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow([
                "event", "plane", "x_mm", "y_mm", "target_path_mm",
                "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV",
            ])
            for event in range(20):
                for plane, zp in enumerate(z):
                    tx = down_kick_x * 1.0e-3 if plane >= 3 else 0.0
                    ty = -1.0e-3 if plane >= 3 else 0.0
                    x = x_offset + tx * zp
                    y = ty * zp
                    writer.writerow([
                        event, plane, x, y, "DO_NOT_READ", "DO_NOT_READ",
                        "DO_NOT_READ", "DO_NOT_READ",
                    ])

    def test_hit_reader_uses_only_hit_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hits.csv"
            self.write_tracks(path)
            tracks, audit = reconstruct_hit_only(path)
            self.assertEqual(tracks.shape, (20, 4))
            np.testing.assert_allclose(tracks[:, 2], 2.0, atol=1e-8)
            np.testing.assert_allclose(tracks[:, 3], -1.0, atol=1e-8)
            self.assertEqual(
                audit["reconstruction_columns_used"],
                ["event", "plane", "x_mm", "y_mm"],
            )
            self.assertFalse(audit["target_path_and_truth_columns_read"])

    def test_analysis_window_applied_to_reconstructed_upstream_intercept(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hits.csv"
            self.write_tracks(path, x_offset=8.5)
            tracks, audit = reconstruct_hit_only(path, footprint_half_width_mm=8.0)
            self.assertEqual(tracks.shape, (0, 4))
            self.assertEqual(audit["complete_six_plane_tracks"], 20)
            self.assertEqual(audit["tracks_inside_footprint"], 0)

    def test_global_angle_summary_has_width_and_tail_observables(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hits.csv"
            self.write_tracks(path)
            tracks, _ = reconstruct_hit_only(path)
            metrics = summarize_angles(tracks)
            self.assertEqual(metrics["n_tracks"], 20)
            self.assertAlmostEqual(metrics["central68_halfwidth_x_mrad"], 0.0, places=7)
            self.assertAlmostEqual(metrics["central68_halfwidth_y_mrad"], 0.0, places=7)
            self.assertIn("radial_q95_mrad", metrics)
            self.assertIn("fraction_radial_gt_2mrad", metrics)


if __name__ == "__main__":
    unittest.main()
