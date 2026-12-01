import csv
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "stageA"))
import build_spatial_maps as maps


def write_hits(path: Path, tracks, incomplete=()):
    fields = [
        "event", "plane", "x_mm", "y_mm", "target_path_mm",
        "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for event, x0, y0, tx_up, ty_up, dtx, dty in tracks:
            for plane, z in enumerate(maps.PLANE_Z_MM):
                if plane >= 5 and event in incomplete:
                    continue
                if plane <= 2:
                    x = x0 + tx_up * z
                    y = y0 + ty_up * z
                else:
                    x = x0 + tx_up * z + dtx * (z + 25.0)
                    y = y0 + ty_up * z + dty * (z + 25.0)
                writer.writerow({
                    "event": event,
                    "plane": plane,
                    "x_mm": x,
                    "y_mm": y,
                    "target_path_mm": 12345.0,  # Must not enter detector analysis.
                    "truth_tx_mrad": -999.0,
                    "truth_ty_mrad": -999.0,
                    "truth_kinetic_GeV": -999.0,
                })


class TestStageASpatialMaps(unittest.TestCase):
    def test_reconstruction_is_hit_only_and_uses_beam_contained_window(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "hits.csv"
            tracks = [
                (0, 0.0, 0.0, 0.001, -0.002, 0.0005, 0.00025),
                (1, 1.0, -1.0, -0.001, 0.001, -0.0005, 0.0005),
                (2, 7.1, 0.0, 0.0, 0.0, 0.001, 0.001),  # Outside |x| <= 7 mm.
                (3, -2.0, 2.0, 0.0, 0.0, 0.00025, -0.00025),
            ]
            write_hits(path, tracks, incomplete={3})
            result, audit = maps.reconstruct_hit_file(path, half_width_mm=7.0)

            self.assertEqual(audit["events_with_any_hit"], 4)
            self.assertEqual(audit["complete_six_plane_tracks"], 3)
            self.assertEqual(audit["tracks_inside_analysis_window"], 2)
            self.assertEqual(audit["incomplete_events_with_some_hits"], 1)
            self.assertFalse(audit["truth_columns_used"])
            self.assertFalse(audit["geant4_target_path_used"])
            self.assertEqual(result.shape, (2, 4))
            np.testing.assert_allclose(result[0], [0.0, 0.0, 0.5, 0.25], atol=1e-8)
            np.testing.assert_allclose(result[1], [1.0, -1.0, -0.5, 0.5], atol=1e-8)

    def test_map_grid_counts_and_robust_metrics(self):
        tracks = np.array([
            [-0.75, -0.75, 0.2, 0.1],
            [-0.50, -0.50, 0.4, 0.2],
            [ 0.50,  0.50, 0.6, 0.3],
            [ 0.75,  0.75, 0.8, 0.4],
        ])
        result = maps.build_map(tracks, half_width_mm=1.0, bin_width_mm=1.0)
        self.assertEqual(result["counts"], [[2, 0], [0, 2]])
        self.assertEqual(result["track_count_total"], 4)
        self.assertEqual(result["track_count_per_cell"]["nonempty_cells"], 2)
        self.assertEqual(result["track_count_per_cell"]["cells_at_least_5_tracks"], 0)
        self.assertIsNotNone(result["metrics"]["median_dx_mrad"][0][0])
        self.assertIsNone(result["metrics"]["median_dx_mrad"][0][1])
        self.assertAlmostEqual(result["metrics"]["median_dx_mrad"][0][0], 0.3)
        self.assertAlmostEqual(result["metrics"]["fraction_radial_gt_1mrad"][1][1], 0.0)

    def test_bin_width_must_tile_analysis_window(self):
        tracks = np.zeros((1, 4))
        with self.assertRaises(ValueError):
            maps.build_map(tracks, half_width_mm=7.0, bin_width_mm=3.0)

    def test_empty_map_and_descriptive_difference(self):
        target_tracks = np.array([
            [-0.5, -0.5, 1.0, 0.0],
            [-0.4, -0.4, 1.2, 0.0],
            [-0.3, -0.3, 1.4, 0.0],
        ])
        empty_tracks = np.array([
            [-0.5, -0.5, 0.2, 0.0],
            [-0.4, -0.4, 0.3, 0.0],
            [-0.3, -0.3, 0.4, 0.0],
        ])
        target = maps.build_map(target_tracks, half_width_mm=1.0, bin_width_mm=1.0)
        empty = maps.build_map(empty_tracks, half_width_mm=1.0, bin_width_mm=1.0)
        delta = maps.subtract_maps(target, empty)
        self.assertAlmostEqual(
            delta["median_dx_mrad_target_minus_empty"][0][0],
            0.8,
        )
        self.assertIn("target_minus_empty", next(iter(delta)))

    def test_analyse_pair_writes_json_and_includes_all_required_pixel_scales(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            target = root / "target.csv"
            empty = root / "empty.csv"
            tracks = [
                (i, -1.0 + 0.1 * i, 0.5 - 0.1 * i, 0.0, 0.0, 0.0002 * i, 0.0001 * i)
                for i in range(6)
            ]
            write_hits(target, tracks)
            write_hits(empty, [(i, x, y, tx, ty, 0.0, 0.0) for i, x, y, tx, ty, _, _ in tracks])
            output = root / "maps.json"
            report = maps.analyse_pair(
                target, empty, "network4", 202612101, output,
                half_width_mm=7.0, bin_widths_mm=(0.5, 1.0, 2.0, 3.5),
            )
            self.assertTrue(output.is_file())
            saved = __import__("json").loads(output.read_text(encoding="utf-8"))
            self.assertEqual(saved["schema_version"], "stageA-spatial-maps-1.0")
            self.assertEqual(set(saved["spatial_maps"].keys()), {"0.5", "1.0", "2.0", "3.5"})
            self.assertEqual(report["geometry"], "network4")
            self.assertEqual(report["seed"], 202612101)
            self.assertFalse(report["target_track_audit"]["geant4_target_path_used"])


if __name__ == "__main__":
    unittest.main()
