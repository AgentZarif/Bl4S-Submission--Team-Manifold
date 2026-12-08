import csv
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "postprocessing"))

from compare_detector_scattering_path_maps import (
    GEOMETRIES,
    build_geometry_path_maps,
    read_hit_only_tracks,
)
from translate_gyroid_stls import GEOMETRIES as STL_GEOMETRIES, translate_set


class TestDetectorCadPostprocessing(unittest.TestCase):
    def test_geometry_maps_use_target_relative_npz_positions_and_zero_fraction(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            count = 100
            offset_x, offset_y = 0.5, -0.5
            arrays = {
                "x_entry_mm": np.full(count, 0.2 + offset_x),
                "y_entry_mm": np.full(count, -0.2 + offset_y),
                "x_target_relative_mm": np.full(count, 0.2),
                "y_target_relative_mm": np.full(count, -0.2),
                "tx": np.zeros(count),
                "ty": np.zeros(count),
                "target_offset_x_mm": np.asarray([offset_x]),
                "target_offset_y_mm": np.asarray([offset_y]),
            }
            for geometry in GEOMETRIES:
                arrays[f"path_{geometry}_mm"] = np.r_[np.zeros(50), np.full(50, 4.0)]
            npz = root / "paths.npz"
            np.savez_compressed(npz, **arrays)

            maps, audit = build_geometry_path_maps([npz], min_cell_rays=20)
            self.assertEqual(audit["target_offset_mm"], {"x": 0.5, "y": -0.5})
            self.assertEqual(audit["total_common_rays"], 100)
            cell = (8, 3)  # x in [0,1), y in [-1,0)
            for geometry in GEOMETRIES:
                self.assertAlmostEqual(maps[geometry]["mean_path_mm"][cell], 2.0)
                self.assertAlmostEqual(maps[geometry]["zero_path_fraction"][cell], 0.5)
                self.assertEqual(maps[geometry]["ray_counts"][cell], 100)
                self.assertAlmostEqual(maps[geometry]["mean_nonzero_path_mm"][cell], 4.0)
                self.assertAlmostEqual(maps[geometry]["median_nonzero_path_mm"][cell], 4.0)
                self.assertAlmostEqual(maps[geometry]["q90_path_mm"][cell], 4.0)
                self.assertAlmostEqual(maps[geometry]["q95_path_mm"][cell], 4.0)
                self.assertAlmostEqual(maps[geometry]["path_std_mm"][cell], np.std(np.r_[np.zeros(50), np.full(50, 4.0)], ddof=1))

    def test_hit_reader_ignores_truth_and_target_path_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hits.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow([
                    "event", "plane", "x_mm", "y_mm", "target_path_mm",
                    "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV",
                ])
                for plane, z in enumerate([-75, -50, -25, 25, 50, 75]):
                    x_position = 8.2 + (0.002 * z if plane >= 3 else 0.0)
                    writer.writerow([0, plane, x_position, -0.25, "NOT_READ", "NOT_READ", "NOT_READ", "NOT_READ"])

            tracks, audit = read_hit_only_tracks(path, target_offset_x_mm=0.5, target_offset_y_mm=-0.25)
            self.assertEqual(tracks.shape, (1, 4))
            # The raw x intercept (8.2 mm) is outside the +8 mm window.
            # Registering the +0.5 mm target offset first moves it to 7.7 mm,
            # so this track must survive the target-relative window cut.
            self.assertAlmostEqual(tracks[0, 0], 7.7, places=8)
            self.assertAlmostEqual(tracks[0, 1], 0.0, places=8)
            self.assertAlmostEqual(tracks[0, 2], 2.0, places=8)
            self.assertEqual(audit["reconstruction_columns_used"], [
                "event", "plane", "x_mm", "y_mm"
            ])
            self.assertFalse(audit["truth_or_target_path_columns_read"])

    @unittest.skipUnless(importlib.util.find_spec("vtk"), "VTK required for STL translation test")
    def test_stl_translation_leaves_source_unchanged_and_shifts_bounds(self):
        import vtk

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_dir = root / "source"
            target_dir = root / "translated"
            source_dir.mkdir()
            for filename in STL_GEOMETRIES.values():
                cube = vtk.vtkCubeSource()
                cube.SetBounds(-1, 1, -2, 2, 0, 16)
                cube.Update()
                writer = vtk.vtkSTLWriter()
                writer.SetFileName(str(source_dir / filename))
                writer.SetFileTypeToBinary()
                writer.SetInputConnection(cube.GetOutputPort())
                self.assertEqual(writer.Write(), 1)

            before = {
                filename: (source_dir / filename).read_bytes()
                for filename in STL_GEOMETRIES.values()
            }
            report = translate_set(source_dir, target_dir, 0.5, -0.25)
            self.assertFalse(report["source_meshes_modified"])
            for filename in STL_GEOMETRIES.values():
                self.assertEqual((source_dir / filename).read_bytes(), before[filename])
            item = report["geometries"]["network4"]
            self.assertAlmostEqual(item["bounds_mm"]["x"][0], -0.5)
            self.assertAlmostEqual(item["bounds_mm"]["x"][1], 1.5)
            self.assertAlmostEqual(item["bounds_mm"]["y"][0], -2.25)
            self.assertAlmostEqual(item["bounds_mm"]["y"][1], 1.75)


if __name__ == "__main__":
    unittest.main()
