import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "reports" / "evaluate_stageB_fixed_window.py"
SPEC = importlib.util.spec_from_file_location("stageb_evaluator", SCRIPT)
stageb = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(stageb)


class StageBFixedWindowTests(unittest.TestCase):
    def test_console_summary_reads_results_from_correct_namespaces(self):
        output = {
            "training_seeds": [1, 2],
            "evaluation_seeds": [3],
            "results": {
                "position_resolved_maps": {
                    "target_minus_empty": {
                        "correct": 10,
                        "total": 12,
                        "accuracy": 10 / 12,
                        "balanced_accuracy": 0.8333333333333334,
                        "per_class_recall": {"sheet4": 1 / 3},
                        "seed_group_bootstrap_95_percent_interval_accuracy": [0.75, 1.0],
                        "within_seed_label_permutation_test": {
                            "p_value_upper_tail": 0.0003,
                        },
                    },
                },
                "global_summary_baseline": {
                    "target_minus_empty": {"correct": 6},
                },
            },
        }
        summary = stageb.build_console_summary(output, "validation")
        self.assertEqual(summary["evaluation_label"], "validation")
        self.assertEqual(summary["training_seeds"], [1, 2])
        self.assertEqual(summary["evaluation_seeds"], [3])
        self.assertEqual(summary["primary_result"]["correct"], 10)
        self.assertEqual(summary["primary_result"]["total"], 12)
        self.assertAlmostEqual(summary["primary_result"]["accuracy"], 10 / 12)
        self.assertEqual(summary["primary_result"]["per_class_recall"]["sheet4"], 1 / 3)
        self.assertEqual(summary["primary_result"]["global_summary_baseline_correct"], 6)

    def test_load_tracks_uses_only_six_hit_columns(self):
        z = stageb.Z_MM
        rows = []
        for plane, zz in enumerate(z):
            tx = 0.001 if plane < 3 else 0.002
            ty = -0.0005 if plane < 3 else -0.0010
            rows.append({
                "event": 1,
                "plane": plane,
                "x_mm": 1.25 + tx * zz,
                "y_mm": -0.75 + ty * zz,
                "target_path_mm": 9999.0,
                "truth_tx_mrad": 9999.0,
            })
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hits.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            tracks, audit = stageb.load_tracks(path)
        self.assertEqual(len(tracks), 1)
        self.assertEqual(audit["events_missing_planes"], 0)
        self.assertAlmostEqual(tracks[0, 0], 1.25, places=9)
        self.assertAlmostEqual(tracks[0, 1], -0.75, places=9)
        self.assertAlmostEqual(tracks[0, 2], 1.0, places=9)
        self.assertAlmostEqual(tracks[0, 3], -0.5, places=9)

    def test_build_map_populates_only_cells_with_minimum_tracks(self):
        rows = []
        for _ in range(7):
            rows.append((0.1, 0.1, 0.2, -0.1))
        for _ in range(4):
            rows.append((1.1, 0.1, 0.3, -0.2))
        result = stageb.build_map(np.asarray(rows, dtype=float))
        self.assertEqual(result["counts"].sum(), 11)
        self.assertTrue(np.isfinite(result["metrics"][stageb.FEATURES[0]][8, 4]))
        self.assertTrue(np.isnan(result["metrics"][stageb.FEATURES[0]][9, 4]))

    def test_train_templates_and_evaluation_are_seed_grouped(self):
        rng = np.random.default_rng(42)
        def fake_group(seed):
            empty_counts = np.full((16, 8), 30, dtype=int)
            empty_metrics = {name: np.zeros((16, 8), dtype=float) for name in stageb.FEATURES}
            empty = {
                "counts": empty_counts,
                "metrics": empty_metrics,
                "tracks": 30 * 128,
                "global_summary": np.zeros(len(stageb.FEATURES), dtype=float),
            }
            targets = {}
            for index, geometry in enumerate(stageb.GEOMETRIES):
                base = rng.normal(size=(16, 8)) + index * np.linspace(0.0, 1.0, 128).reshape(16, 8)
                metrics = {name: base + rng.normal(scale=0.01, size=(16, 8)) for name in stageb.FEATURES}
                global_values = np.full(len(stageb.FEATURES), index * 0.3, dtype=float) + rng.normal(scale=0.02, size=len(stageb.FEATURES))
                targets[geometry] = {
                    "counts": np.full((16, 8), 30, dtype=int),
                    "metrics": metrics,
                    "tracks": 30 * 128,
                    "global_summary": global_values,
                }
            return {"empty": empty, "targets": targets}
        training = {s: fake_group(s) for s in (1, 2, 3)}
        evaluation = {s: fake_group(s) for s in (10, 11)}
        result = stageb.evaluate(training, evaluation, "target_minus_empty")
        self.assertEqual(result["total"], 8)
        self.assertEqual(sum(sum(row) for row in result["confusion_matrix_actual_rows_predicted_columns"]), 8)
        self.assertEqual(len(result["per_seed_group_accuracy"]), 2)
        self.assertIn("seed_group_bootstrap_95_percent_interval_accuracy", result)
        self.assertIn("within_seed_label_permutation_test", result)

    def test_global_summary_baseline_uses_same_heldout_seed_groups(self):
        rng = np.random.default_rng(43)

        def fake_group(seed):
            empty = {
                "counts": np.full((16, 8), 30, dtype=int),
                "metrics": {name: np.zeros((16, 8), dtype=float) for name in stageb.FEATURES},
                "tracks": 30 * 128,
                "global_summary": np.zeros(len(stageb.FEATURES), dtype=float),
            }
            targets = {}
            for index, geometry in enumerate(stageb.GEOMETRIES):
                targets[geometry] = {
                    "counts": np.full((16, 8), 30, dtype=int),
                    "metrics": {name: np.zeros((16, 8), dtype=float) for name in stageb.FEATURES},
                    "tracks": 30 * 128,
                    "global_summary": np.full(len(stageb.FEATURES), index + rng.normal(scale=0.01)),
                }
            return {"empty": empty, "targets": targets}

        training = {seed: fake_group(seed) for seed in (1, 2, 3)}
        evaluation = {seed: fake_group(seed) for seed in (10, 11)}
        result = stageb.evaluate_global_summary(training, evaluation, "target_minus_empty")
        self.assertEqual(result["total"], 8)
        self.assertEqual(result["correct"], 8)
        self.assertEqual(len(result["per_seed_group_accuracy"]), 2)
        self.assertEqual(result["confusion_matrix_actual_rows_predicted_columns"], [
            [2, 0, 0, 0],
            [0, 2, 0, 0],
            [0, 0, 2, 0],
            [0, 0, 0, 2],
        ])


if __name__ == "__main__":
    unittest.main()
