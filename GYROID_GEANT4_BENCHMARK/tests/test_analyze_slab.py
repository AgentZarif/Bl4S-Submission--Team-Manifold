import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np

from analysis.analyze_slab import analyze, reconstruct, read_hits


class SlabAnalysisTests(unittest.TestCase):
    def make_csv(self, path: Path, extra_kick_mrad: float) -> None:
        z = [-75, -50, -25, 25, 50, 75]
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["event", "plane", "x_mm", "y_mm", "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV"])
            for event in range(30):
                intercept_x = 0.01 * event
                intercept_y = -0.005 * event
                up_x = 0.001
                up_y = -0.0005
                down_x = up_x + extra_kick_mrad / 1000.0
                down_y = up_y
                for plane, zz in enumerate(z):
                    if plane < 3:
                        x = intercept_x + up_x * zz
                        y = intercept_y + up_y * zz
                    else:
                        # Continuous position at z=0 with a changed downstream slope.
                        x = intercept_x + down_x * zz
                        y = intercept_y + down_y * zz
                    w.writerow([event, plane, x, y, 999, 999, 2.5])

    def test_reconstruct_uses_hits_not_truth_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "target.csv"
            self.make_csv(target, 1.0)
            events = read_hits(target)
            angles, meta = reconstruct(events)
            self.assertEqual(meta["complete_six_plane_tracks"], 30)
            self.assertAlmostEqual(float(np.mean(angles[:, 0])), 1.0, places=6)
            self.assertAlmostEqual(float(np.mean(angles[:, 1])), 0.0, places=6)

    def test_end_to_end_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "target.csv"
            empty = Path(tmp) / "empty.csv"
            self.make_csv(target, 1.0)
            self.make_csv(empty, 0.0)
            result = analyze(target, empty, 2.5, 315.4)
            self.assertEqual(result["target"]["n_tracks"], 30)
            self.assertTrue(result["target_minus_empty"]["excess_sigma_x_mrad_quadrature"] >= 0.0)

    def test_incomplete_track_is_not_reconstructed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "one_missing.csv"
            self.make_csv(path, 1.0)
            with path.open(newline="", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            path.write_text("\n".join(",".join(r) for r in rows if not (r[0] == "0" and r[1] == "5")) + "\n")
            events = read_hits(path)
            angles, meta = reconstruct(events)
            self.assertEqual(meta["complete_six_plane_tracks"], 29)
            self.assertEqual(len(angles), 29)


    def test_tracks_outside_target_footprint_are_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mixed.csv"
            self.make_csv(path, 1.0)
            with path.open("a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                z = [-75, -50, -25, 25, 50, 75]
                for plane, zz in enumerate(z):
                    w.writerow([99, plane, 9.0 + 0.001*zz, 0.0, 777, 777, 2.5])
            angles, meta = reconstruct(read_hits(path), footprint_half_width_mm=8.0)
            self.assertEqual(meta["complete_six_plane_tracks"], 31)
            self.assertEqual(meta["tracks_inside_target_footprint"], 30)
            self.assertEqual(len(angles), 30)


if __name__ == "__main__":
    unittest.main()
