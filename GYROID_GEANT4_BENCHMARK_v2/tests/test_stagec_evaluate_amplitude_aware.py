import importlib.util
import sys
import unittest
from pathlib import Path

REPORTS_DIR = Path(__file__).resolve().parents[1] / 'reports'
sys.path.insert(0, str(REPORTS_DIR))
spec = importlib.util.spec_from_file_location(
    'stagec_evaluate_amplitude_aware', REPORTS_DIR / 'stagec_evaluate_amplitude_aware.py'
)
stagec = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(stagec)


class StageCFreshValidationTests(unittest.TestCase):
    def make_rows(self, sheet4_correct=10):
        rows = []
        for seed_index, seed in enumerate(stagec.VALIDATION_SEEDS):
            for geometry in stagec.candidate.GEOMETRIES:
                prediction = geometry
                if geometry == 'sheet4' and seed_index >= sheet4_correct:
                    prediction = 'network8'
                rows.append({
                    'seed': seed, 'actual': geometry, 'predicted': prediction,
                    'correct': prediction == geometry,
                    'top_minus_runner_up_score_margin': 0.1,
                    'observed_valid_cells': 128, 'observed_missing_cells': 0,
                    'complete_tracks_in_window': 18000,
                })
        return rows

    def test_perfect_predictions_pass_all_predeclared_gates(self):
        result = stagec.summarize(self.make_rows())
        self.assertEqual(result['correct'], 40)
        self.assertEqual(result['total'], 40)
        self.assertTrue(result['gate_pass'])
        self.assertTrue(all(gate['pass'] for gate in result['acceptance_gates'].values()))

    def test_sheet4_recall_below_seventy_percent_fails_gate(self):
        result = stagec.summarize(self.make_rows(sheet4_correct=6))
        self.assertEqual(result['per_class_recall']['sheet4'], 0.6)
        self.assertFalse(result['acceptance_gates']['every_class_recall']['pass'])
        self.assertFalse(result['gate_pass'])

    def test_console_summary_uses_current_gate_schema_without_authorizing_final_test(self):
        output = {
            "primary_target_minus_empty": {
                "correct": 32, "total": 40, "accuracy": 0.8,
                "balanced_accuracy": 0.8,
                "per_class_recall": {"network4": 0.8, "network8": 0.8, "sheet4": 0.8, "sheet8": 0.8},
                "gate_pass": True,
                "acceptance_gates": {"overall_accuracy": {"pass": True}},
            },
            "sensitivity_target_only": {
                "correct": 31, "total": 40, "accuracy": 0.775,
                "per_class_recall": {"network4": 0.8, "network8": 0.7, "sheet4": 0.7, "sheet8": 0.9},
            },
            "fresh_validation_gate_pass": True,
            "eligible_for_final_test_review": True,
            "final_test_automatically_dispatched": False,
        }
        summary = stagec.build_console_summary(output)
        self.assertTrue(summary["fresh_validation_gate_pass"])
        self.assertTrue(summary["eligible_for_final_test_review"])
        self.assertFalse(summary["final_test_automatically_dispatched"])
        self.assertEqual(summary["primary"]["correct"], 32)


    def test_seed_group_is_the_bootstrap_unit(self):
        result = stagec.summarize(self.make_rows())
        self.assertEqual(result['bootstrap']['resampling_unit'], 'complete seed group')
        self.assertEqual(result['bootstrap']['resamples'], 10000)
        self.assertEqual(len(result['per_seed_group_accuracy']), 10)


if __name__ == '__main__':
    unittest.main()
