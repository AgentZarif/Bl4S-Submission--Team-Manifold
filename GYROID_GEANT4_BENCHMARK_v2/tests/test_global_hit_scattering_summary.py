import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "postprocessing"))

from summarize_global_hit_scattering import (
    CONFIG_KEYS,
    reconstruct_hit_only,
    summarize_angles,
    summarize_pilot,
)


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


    def write_metadata(self, path: Path, seed: int, geometry: str, momentum: float):
        configuration = {
            "geant4_version_number": 1143,
            "em_option": 4,
            "generated_events_requested": 20,
            "momentum_GeV_c": momentum,
            "material_mode": "pla",
            "material_model": "PLA_RepeatUnit_Estimate",
            "material_density_g_cm3": 1.24,
            "material_radiation_length_mm": 315.423,
            "material_radiation_length_g_cm2": 39.1124,
            "beam_profile": "elsa_gaussian",
            "beam_sigma_x_mm": 4.0,
            "beam_sigma_y_mm": 2.0,
            "beam_divergence_x_mrad_rms": 0.5,
            "beam_divergence_y_mrad_rms": 0.2,
            "tracker_active_size_x_mm": 20,
            "tracker_active_size_y_mm": 10,
            "tracker_plane_z_mm": [-75, -50, -25, 25, 50, 75],
            "tracker_plane_thickness_um": 50,
            "hit_coordinate_smearing_um": 3,
            "pla_model": "C3H4O2 repeat unit",
            "pla_density_g_cm3": 1.24,
            "pla_radiation_length_mm": 315.423,
        }
        self.assertEqual(set(configuration), set(CONFIG_KEYS))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({
                **configuration,
                "geometry": geometry,
                "seed": seed,
                "stl_path": "none" if geometry == "empty" else f"geometry/{geometry}.stl",
            }),
            encoding="utf-8",
        )

    def write_pilot_hit_file(self, path: Path, target: bool):
        z_values = [-75, -50, -25, 25, 50, 75]
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow([
                "event", "plane", "x_mm", "y_mm", "target_path_mm",
                "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV",
            ])
            for event in range(20):
                x0 = -7.5 + (event % 10) * 1.5
                y0 = -3.5 + (event // 10) * 3.5
                for plane, z in enumerate(z_values):
                    tx = (0.0015 if target else 0.0005) if plane >= 3 else 0.0
                    ty = (-0.0012 if target else -0.0004) if plane >= 3 else 0.0
                    writer.writerow([
                        event, plane, x0 + tx * z, y0 + ty * z,
                        "NOT_READ", "NOT_READ", "NOT_READ", "NOT_READ",
                    ])

    def test_pilot_summary_uses_actual_metadata_energy_and_rejects_mixed_energy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seeds = (101, 102, 103)
            for seed in seeds:
                empty_dir = root / "empty" / f"seed-{seed}"
                self.write_metadata(empty_dir / "run_metadata.json", seed, "empty", 2.9)
                self.write_pilot_hit_file(empty_dir / "hits_empty.csv", target=False)
                for geometry in ("network4", "network8", "sheet4", "sheet8"):
                    target_dir = root / "targets" / geometry / f"seed-{seed}"
                    self.write_metadata(target_dir / "run_metadata.json", seed, geometry, 2.9)
                    self.write_pilot_hit_file(target_dir / "hits_target.csv", target=True)

            report = summarize_pilot(root, seeds, 8.0)
            self.assertAlmostEqual(
                report["input_configuration"]["momentum_GeV_c"], 2.9
            )
            self.assertEqual(report["input_configuration"]["beam_profile"], "elsa_gaussian")
            self.assertTrue(report["run_metadata_audit"]["all_runs_match_configuration"])
            self.assertEqual(report["run_metadata_audit"]["metadata_file_count"], 15)

            bad_meta = root / "targets" / "sheet4" / "seed-102" / "run_metadata.json"
            bad = json.loads(bad_meta.read_text())
            bad["momentum_GeV_c"] = 3.2
            bad_meta.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "momentum_GeV_c"):
                summarize_pilot(root, seeds, 8.0)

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
