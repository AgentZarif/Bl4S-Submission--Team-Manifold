import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))

from evaluate_gyroid_view_combinations import evaluate_view_combinations


PAIRS = [
    "network4_vs_network8",
    "network4_vs_sheet4",
    "network4_vs_sheet8",
    "network8_vs_sheet4",
    "network8_vs_sheet8",
    "sheet4_vs_sheet8",
]


def make_row(x, y, distances):
    return {
        "tilt_x_deg": x,
        "tilt_y_deg": y,
        "pairwise_separation": {
            pair: {"combined_distance": float(value)}
            for pair, value in zip(PAIRS, distances)
        },
    }


class ViewCombinationTests(unittest.TestCase):
    def test_selects_two_view_pair_on_train_and_evaluates_same_pair_on_test(self):
        train = [
            make_row(0, 0, [1.0, 1.0, 0.5, 1.0, 1.0, 1.0]),
            make_row(25, 0, [1.0, 1.0, 0.9, 1.0, 1.0, 1.0]),
            make_row(0, 25, [0.1, 0.1, 0.1, 0.1, 0.1, 0.1]),
        ]
        held = [
            make_row(0, 0, [0.9, 0.9, 0.4, 0.9, 0.9, 0.9]),
            make_row(25, 0, [0.9, 0.9, 0.8, 0.9, 0.9, 0.9]),
            make_row(0, 25, [0.2, 0.2, 0.2, 0.2, 0.2, 0.2]),
        ]
        document = {
            "angle_selection": {"selection_seed": 1, "held_out_seed": 2},
            "orientations": {"train": train, "held_out": held},
        }
        result = evaluate_view_combinations(document, n_views=2)
        selection = result["view_set_selection"]
        self.assertEqual(selection["selected_views"], [(0.0, 0.0), (25.0, 0.0)])
        self.assertGreater(
            selection["held_out_minimum_pairwise_distance"],
            selection["held_out_normal_incidence_only_minimum_pairwise_distance"],
        )
        self.assertAlmostEqual(
            selection["held_out_gain_over_normal_incidence"],
            selection["held_out_minimum_pairwise_distance"]
            / selection["held_out_normal_incidence_only_minimum_pairwise_distance"],
        )

    def test_requires_matching_orientation_grid(self):
        train = [make_row(0, 0, [1] * 6), make_row(25, 0, [1] * 6)]
        held = [make_row(0, 0, [1] * 6), make_row(-25, 0, [1] * 6)]
        document = {
            "angle_selection": {"selection_seed": 1, "held_out_seed": 2},
            "orientations": {"train": train, "held_out": held},
        }
        with self.assertRaises(ValueError):
            evaluate_view_combinations(document, n_views=2)

    def test_rejects_more_views_than_available(self):
        train = [make_row(0, 0, [1] * 6)]
        document = {
            "angle_selection": {"selection_seed": 1, "held_out_seed": 2},
            "orientations": {"train": train, "held_out": train},
        }
        with self.assertRaises(ValueError):
            evaluate_view_combinations(document, n_views=2)


if __name__ == "__main__":
    unittest.main()
