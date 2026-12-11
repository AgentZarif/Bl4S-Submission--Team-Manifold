#!/usr/bin/env python3
"""Replay the gyroid angle-scan artifact using fixed-total-exposure allocation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from gyroidmcs.design.budget import select_budgeted_views


def _equal_fraction_pair(
    training_rows: list[dict],
    heldout_rows: list[dict],
    angles: tuple[tuple[float, float], tuple[float, float]],
) -> dict:
    train_angles = [(row["tilt_x_deg"], row["tilt_y_deg"]) for row in training_rows]
    indices = [train_angles.index(angle) for angle in angles]
    if len(set(indices)) != 2:
        raise ValueError("the equal-fraction comparison requires two distinct views")

    pairs = sorted(training_rows[0]["pairwise_separation"])
    fractions = np.asarray([0.5, 0.5])
    heldout_scores = {}
    baseline_scores = {}
    normal_index = train_angles.index((0.0, 0.0))

    for pair in pairs:
        per_view = np.asarray(
            [
                float(heldout_rows[index]["pairwise_separation"][pair]["combined_distance"])
                for index in indices
            ]
        )
        heldout_scores[pair] = float(np.sqrt(np.sum(fractions * per_view**2)))
        baseline_scores[pair] = float(
            heldout_rows[normal_index]["pairwise_separation"][pair]["combined_distance"]
        )

    return {
        "views": [list(angle) for angle in angles],
        "fractions": fractions.tolist(),
        "heldout_per_pair": {
            pair: {
                "equal_budget_two_view_distance": heldout_scores[pair],
                "normal_only_distance": baseline_scores[pair],
                "ratio": (
                    heldout_scores[pair] / baseline_scores[pair]
                    if baseline_scores[pair] > 0 else None
                ),
            }
            for pair in pairs
        },
        "heldout_minimum_pairwise_distance": min(heldout_scores.values()),
        "heldout_mean_pairwise_distance": float(np.mean(list(heldout_scores.values()))),
        "heldout_normal_only_minimum_pairwise_distance": min(baseline_scores.values()),
        "heldout_gain_over_normal_only": (
            min(heldout_scores.values()) / min(baseline_scores.values())
            if min(baseline_scores.values()) > 0 else None
        ),
        "interpretation": (
            "Equal 50/50 split of one fixed total track budget. This remains a "
            "CAD heuristic, not detector performance."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--candidate-views", type=int, default=2)
    args = parser.parse_args()

    document = json.loads(args.input.read_text(encoding="utf-8"))
    training = document["orientations"]["train"]
    heldout = document["orientations"]["held_out"]

    budgeted = select_budgeted_views(
        training,
        heldout,
        n_candidate_views=args.candidate_views,
    )
    normal_plus_25 = _equal_fraction_pair(
        training,
        heldout,
        ((0.0, 0.0), (25.0, 0.0)),
    )
    normal_plus_minus_25 = _equal_fraction_pair(
        training,
        heldout,
        ((0.0, 0.0), (-25.0, 0.0)),
    )

    result = {
        "schema": "gyroidmcs-budgeted-angle-design-1.0",
        "source_selection_seed": document["angle_selection"]["selection_seed"],
        "source_heldout_seed": document["angle_selection"]["held_out_seed"],
        "source_angle_scan": str(args.input),
        "budgeted_optimized_allocation": budgeted,
        "fixed_equal_split_normal_plus_25x": normal_plus_25,
        "fixed_equal_split_normal_minus_25x": normal_plus_minus_25,
        "important_correction": (
            "The previous sqrt(sum_j d_j^2) combination implicitly treated every "
            "view as if it received a full independent exposure. Under a fixed "
            "total track budget, view fractions must be included. This report "
            "supersedes the earlier unbudgeted two-view percentage claim."
        ),
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "selected_views": budgeted["selected_views"],
        "active_view_count": budgeted["active_view_count"],
        "heldout_minimum": budgeted["heldout_minimum_pairwise_distance"],
        "normal_only_minimum": budgeted[
            "heldout_normal_only_minimum_pairwise_distance"
        ],
        "gain": budgeted["heldout_gain_over_normal_only"],
        "normal_plus_25_equal_split_gain": normal_plus_25[
            "heldout_gain_over_normal_only"
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
