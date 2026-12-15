from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "reports" / "run_bl4s_synthetic_rehearsal.py"
SPEC = importlib.util.spec_from_file_location("bl4s_synthetic_rehearsal", SCRIPT)
rehearsal = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(rehearsal)


class Bl4SSyntheticRehearsalTests(unittest.TestCase):
    def test_complete_five_block_rehearsal_runs_all_thirty_acquisitions(self):
        with tempfile.TemporaryDirectory() as directory:
            report = rehearsal.generate_rehearsal(
                directory,
                n_events=300,
                n_blocks=5,
                schedule_seed=20261213,
                data_seed=20261215,
                hit_resolution_um=3.0,
            )
            self.assertEqual(report["evidence_layer"], "synthetic")
            self.assertTrue(report["not_a_beam_measurement"])
            self.assertEqual(report["configuration"]["total_acquisitions"], 30)
            self.assertEqual(len(report["run_records"]), 30)
            self.assertEqual(len(report["raw_hit_csv_sha256"]), 30)
            self.assertEqual(report["analysis"]["n_independent_blocks"], 5)
            self.assertEqual(len(report["analysis"]["blocks"]), 5)
            self.assertTrue(all(report["quality_checks"].values()))

            for block_id, block in report["analysis"]["blocks"].items():
                self.assertEqual(set(block["targets"]), set(rehearsal.GEOMETRIES))
                self.assertEqual(block["empty_pre"]["n_tracks"], 300)
                self.assertEqual(block["empty_post"]["n_tracks"], 300)
                self.assertNotEqual(
                    block["empty_pre"]["central68_halfwidth_x_mrad"],
                    block["empty_post"]["central68_halfwidth_x_mrad"],
                )

            architecture_x = report["analysis"]["across_block_contrasts"]["architecture"]["x"]
            architecture_y = report["analysis"]["across_block_contrasts"]["architecture"]["y"]
            self.assertGreater(architecture_x["mean_mrad"], 0.05)
            self.assertGreater(architecture_y["mean_mrad"], 0.03)
            self.assertEqual(architecture_x["n_independent_blocks"], 5)
            self.assertEqual(architecture_y["n_independent_blocks"], 5)

            report_path = Path(directory) / "synthetic_rehearsal_report.json"
            self.assertTrue(report_path.is_file())
            self.assertTrue((Path(directory) / "balanced_run_schedule.json").is_file())
            self.assertEqual(len(list((Path(directory) / "raw").glob("*.csv"))), 30)

    def test_rehearsal_refuses_to_mix_with_old_raw_files(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            raw.mkdir()
            (raw / "old.csv").write_text("not part of the current run")
            with self.assertRaisesRegex(FileExistsError, "not empty"):
                rehearsal.generate_rehearsal(directory, n_events=100)

    def test_rehearsal_requires_sufficient_events(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "at least 50"):
                rehearsal.generate_rehearsal(directory, n_events=49)

    def test_rehearsal_is_deterministic_for_same_seeds(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            left = rehearsal.generate_rehearsal(
                first, n_events=100, schedule_seed=77, data_seed=88
            )
            right = rehearsal.generate_rehearsal(
                second, n_events=100, schedule_seed=77, data_seed=88
            )
            self.assertEqual(
                left["configuration"]["target_order_per_block"],
                right["configuration"]["target_order_per_block"],
            )
            self.assertEqual(
                left["analysis"]["across_block_contrasts"],
                right["analysis"]["across_block_contrasts"],
            )
            left_hashes = {
                Path(name).name: digest
                for name, digest in left["raw_hit_csv_sha256"].items()
            }
            right_hashes = {
                Path(name).name: digest
                for name, digest in right["raw_hit_csv_sha256"].items()
            }
            self.assertEqual(left_hashes, right_hashes)


if __name__ == "__main__":
    unittest.main()
