import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "postprocessing"))

from compare_detector_scattering_path_maps import (
    GEOMETRIES,
    NX,
    NY,
    compare_maps,
)


class TestDetectorCadComparisonCache(unittest.TestCase):
    def synthetic_tracks(self, is_target: bool) -> np.ndarray:
        rows = []
        scale = 1.25 if is_target else 1.0
        for ix in range(NX):
            for iy in range(NY):
                x = -7.5 + ix
                y = -3.5 + iy
                local = ix * 0.08 + iy * 0.035
                for k in range(6):
                    jitter = (k - 2.5) * 0.008
                    dx = scale * (local + jitter)
                    dy = scale * (0.4 * local - jitter)
                    rows.append((x, y, dx, dy))
        return np.asarray(rows, dtype=float)

    def test_hit_csvs_loaded_once_per_geometry_and_seed(self):
        seeds = [101, 102, 103]
        descriptors = (
            "mean_path_mm", "zero_path_fraction", "mean_nonzero_path_mm",
            "median_nonzero_path_mm", "q90_path_mm", "q95_path_mm", "path_std_mm",
        )
        geometry_maps = {"__audit__": {"total_common_rays": 20000}}
        for geometry in GEOMETRIES:
            values = np.add.outer(np.arange(NX, dtype=float), np.arange(NY, dtype=float))
            geometry_maps[geometry] = {
                "ray_counts": np.full((NX, NY), 100, dtype=int),
                **{name: values.copy() for name in descriptors},
            }

        def fake_reader(path: Path, target_offset_x_mm=0.0, target_offset_y_mm=0.0):
            tracks = self.synthetic_tracks("/targets/" in path.as_posix())
            tracks[:, 0] -= target_offset_x_mm
            tracks[:, 1] -= target_offset_y_mm
            audit = {
                "file": str(path),
                "sha256": "0" * 64,
                "reconstruction_columns_used": ["event", "plane", "x_mm", "y_mm"],
            }
            return tracks, audit

        metadata = {
            "configuration": {
                "momentum_GeV_c": 3.2,
                "beam_profile": "elsa_gaussian",
                "em_option": 4,
            },
            "all_runs_match_configuration": True,
            "metadata_file_count": 15,
            "metadata_files": [],
        }
        with patch(
            "compare_detector_scattering_path_maps.inspect_run_metadata",
            return_value=metadata,
        ) as metadata_reader, patch(
            "compare_detector_scattering_path_maps.read_hit_only_tracks",
            side_effect=fake_reader,
        ) as reader:
            report = compare_maps(
                Path("/synthetic/hits"),
                seeds,
                geometry_maps,
                min_cell_tracks=5,
                min_seeds_per_cell=2,
            )

        expected_loads = len(GEOMETRIES) * len(seeds) * 2
        self.assertEqual(reader.call_count, expected_loads)
        metadata_reader.assert_called_once()
        self.assertEqual(report["simulation_configuration"]["momentum_GeV_c"], 3.2)
        self.assertTrue(report["run_metadata_audit"]["all_runs_match_configuration"])
        self.assertEqual(set(report["results"]), set(GEOMETRIES))
        for geometry in GEOMETRIES:
            self.assertEqual(set(report["results"][geometry]), set(descriptors))
            for descriptor in descriptors:
                self.assertEqual(
                    set(report["results"][geometry][descriptor]),
                    {"central68_x", "central68_y", "median_radial"},
                )
                for metric_result in report["results"][geometry][descriptor].values():
                    self.assertEqual(len(metric_result["per_seed_target_minus_empty_correlations"]), 3)
                    self.assertEqual(metric_result["pooled_seed_average_target_minus_empty"]["n_cells"], 128)


if __name__ == "__main__":
    unittest.main()
