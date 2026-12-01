import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from crosscheck_path_lengths import evaluate_path_agreement


class TestPathAgreementGate(unittest.TestCase):
    def test_eventwise_q95_is_reported_but_not_a_failure_gate(self):
        # All tracks have physically plausible, correlated path lengths. A small
        # subset has larger straight-ray vs curved-Geant4 discrepancies.
        g4 = np.concatenate([np.zeros(10), np.tile(np.arange(1.0, 10.0), 10)])
        ray = g4.copy()
        ray[20:25] += 0.35
        ray[25:30] -= 0.35
        result = evaluate_path_agreement(
            g4, ray, odd_intersection_count=0, inconsistent_path_count=0,
            max_zero_mismatch_fraction=0.02,
            min_overall_correlation=0.995,
            min_nonzero_correlation=0.99,
            max_absolute_mean_bias_mm=0.05,
        )
        self.assertGreater(result["absolute_difference_q95_mm"], 0.20)
        self.assertTrue(result["pass"])
        self.assertTrue(all(result["gate_checks"].values()))

    def test_zero_material_path_mismatch_is_a_failure(self):
        g4 = np.array([0.0, 0.0] + [float(x) for x in range(1, 21)])
        ray = g4.copy()
        ray[:2] = [0.0, 3.0]
        result = evaluate_path_agreement(
            g4, ray, odd_intersection_count=0, inconsistent_path_count=0,
            max_zero_mismatch_fraction=0.02,
            min_overall_correlation=0.90,
            min_nonzero_correlation=0.90,
            max_absolute_mean_bias_mm=0.20,
        )
        self.assertFalse(result["gate_checks"]["zero_material_path_mismatch_within_limit"])
        self.assertFalse(result["pass"])

    def test_mean_path_bias_is_a_failure(self):
        g4 = np.linspace(1.0, 20.0, 100)
        ray = g4 + 0.10
        result = evaluate_path_agreement(
            g4, ray, odd_intersection_count=0, inconsistent_path_count=0,
            max_zero_mismatch_fraction=0.02,
            min_overall_correlation=0.995,
            min_nonzero_correlation=0.99,
            max_absolute_mean_bias_mm=0.05,
        )
        self.assertFalse(result["gate_checks"]["mean_signed_path_bias_within_limit"])
        self.assertFalse(result["pass"])


if __name__ == "__main__":
    unittest.main()
