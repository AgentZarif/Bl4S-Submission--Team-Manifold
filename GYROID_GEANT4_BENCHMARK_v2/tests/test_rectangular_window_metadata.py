import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reports"))

from evaluate_stageA_rectangular_windows import (
    CONFIG_KEYS,
    GEOMS,
    WINDOWS,
    describe_configuration,
    inspect_run_metadata,
    read_reconstruct,
    select_windows,
)


def base_configuration(momentum=3.2):
    values = {
        "geant4_version_number": 1143,
        "em_option": 4,
        "generated_events_requested": 10000,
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
    assert set(values) == set(CONFIG_KEYS)
    return values


def write_metadata_tree(root: Path, seeds=(101, 102, 103), mismatch=None):
    base = base_configuration()
    for seed in seeds:
        cases = [("empty", "empty")]
        cases.extend((geometry, geometry) for geometry in GEOMS)
        for directory, geometry in cases:
            run_dir = (
                root / "empty" / f"seed-{seed}"
                if geometry == "empty"
                else root / "targets" / directory / f"seed-{seed}"
            )
            run_dir.mkdir(parents=True, exist_ok=True)
            config = dict(base)
            if mismatch == (seed, geometry):
                config["momentum_GeV_c"] = 2.9
            metadata = {
                **config,
                "geometry": geometry,
                "seed": seed,
                "stl_path": f"/simulation/geometry/{geometry}.stl" if geometry != "empty" else "none",
            }
            (run_dir / "run_metadata.json").write_text(
                json.dumps(metadata), encoding="utf-8"
            )


class TestRectangularWindowMetadata(unittest.TestCase):
    def test_all_original_six_windows_are_preserved(self):
        self.assertEqual(len(WINDOWS), 6)
        self.assertIn((8.0, 3.0), WINDOWS)
        self.assertIn((8.0, 2.0), WINDOWS)


    def test_locked_window_returns_only_requested_crop(self):
        self.assertEqual(select_windows(8.0, 3.0), ((8.0, 3.0),))

    def test_locked_window_requires_both_dimensions(self):
        with self.assertRaises(ValueError):
            select_windows(8.0, None)
        with self.assertRaises(ValueError):
            select_windows(None, 3.0)

    def test_default_window_sweep_remains_six_windows(self):
        self.assertEqual(len(select_windows()), 6)

    def test_consistent_metadata_is_accepted_and_hashed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_metadata_tree(root)
            report = inspect_run_metadata(root, (101, 102, 103))
            self.assertTrue(report["all_runs_match_configuration"])
            self.assertEqual(report["metadata_file_count"], 15)
            self.assertEqual(report["configuration"]["momentum_GeV_c"], 3.2)
            self.assertEqual(report["configuration"]["beam_profile"], "elsa_gaussian")
            self.assertTrue(all(len(item["sha256"]) == 64 for item in report["metadata_files"]))

    def test_mixed_beam_energy_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_metadata_tree(root, mismatch=(102, "sheet4"))
            with self.assertRaisesRegex(ValueError, "momentum_GeV_c"):
                inspect_run_metadata(root, (101, 102, 103))

    def test_missing_run_metadata_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_metadata_tree(root)
            missing = root / "targets" / "sheet8" / "seed-103" / "run_metadata.json"
            missing.unlink()
            with self.assertRaises(FileNotFoundError):
                inspect_run_metadata(root, (101, 102, 103))


    def test_target_offset_registration_happens_before_largest_window_cut(self):
        import csv
        with tempfile.TemporaryDirectory() as directory:
            hit_path = Path(directory) / "hits.csv"
            with hit_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow([
                    "event", "plane", "x_mm", "y_mm", "target_path_mm",
                    "truth_tx_mrad", "truth_ty_mrad", "truth_kinetic_GeV",
                ])
                for plane in range(6):
                    writer.writerow([
                        0, plane, 8.2, 0.1,
                        "DO_NOT_READ", "DO_NOT_READ", "DO_NOT_READ", "DO_NOT_READ",
                    ])
            unregistered = read_reconstruct(hit_path)
            registered = read_reconstruct(
                hit_path, offset_x_mm=0.5, offset_y_mm=-0.25
            )
            self.assertEqual(unregistered.shape, (0, 4))
            self.assertEqual(registered.shape, (1, 4))
            self.assertAlmostEqual(registered[0, 0], 7.7, places=8)
            self.assertAlmostEqual(registered[0, 1], 0.35, places=8)

    def test_description_uses_actual_metadata(self):
        report = describe_configuration(base_configuration(momentum=2.9))
        self.assertIn("2.9 GeV/c", report)
        self.assertIn("elsa_gaussian", report)
        self.assertIn("EM Option 4", report)
        self.assertNotIn("2.5 GeV", report)


if __name__ == "__main__":
    unittest.main()
