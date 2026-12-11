#!/usr/bin/env python3
"""Select and independently evaluate small sets of CAD incidence views.

Input is the JSON produced by scan_gyroid_incidence_angles.py. For each
geometry pair, a multi-view distance is the Euclidean combination of the
per-view pooled-SD-normalized W1 distances. The best view set is selected
using the training CAD ray seed only, then evaluated unchanged on the held-out
seed. This is a screening score, not classification accuracy or detector AUC.
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path


def _view_name(row: dict) -> tuple[float, float]:
    return (float(row["tilt_x_deg"]), float(row["tilt_y_deg"]))


def _combined_pair_distances(rows: list[dict], selected: tuple[int, ...]) -> dict:
    pair_names = list(rows[selected[0]]["pairwise_separation"])
    result = {}
    for pair in pair_names:
        distances = [
            float(rows[index]["pairwise_separation"][pair]["combined_distance"])
            for index in selected
        ]
        result[pair] = {
            "per_view_distances": distances,
            "combined_distance": float(sum(value * value for value in distances) ** 0.5),
        }
    return result


def _score_rows(rows: list[dict], selected: tuple[int, ...]) -> dict:
    pair_distances = _combined_pair_distances(rows, selected)
    values = {name: record["combined_distance"] for name, record in pair_distances.items()}
    bottleneck = min(values, key=values.get)
    return {
        "selected_views": [_view_name(rows[index]) for index in selected],
        "pairwise_distances": pair_distances,
        "minimum_pairwise_distance": float(values[bottleneck]),
        "mean_pairwise_distance": float(sum(values.values()) / len(values)),
        "bottleneck_pair": bottleneck,
    }


def evaluate_view_combinations(document: dict, n_views: int = 2) -> dict:
    if n_views < 1:
        raise ValueError("n_views must be at least 1")
    train = document["orientations"]["train"]
    heldout = document["orientations"]["held_out"]
    if len(train) != len(heldout) or not train:
        raise ValueError("Train and held-out orientation lists must be non-empty and aligned")
    if [_view_name(row) for row in train] != [_view_name(row) for row in heldout]:
        raise ValueError("Train and held-out orientation grids do not match")
    if n_views > len(train):
        raise ValueError("n_views exceeds the available orientation count")

    combinations = list(itertools.combinations(range(len(train)), n_views))
    train_scores = [
        _score_rows(train, indices)
        for indices in combinations
    ]
    # Deterministic tie-break: largest minimum distance, then largest mean.
    best_index = max(
        range(len(train_scores)),
        key=lambda index: (
            train_scores[index]["minimum_pairwise_distance"],
            train_scores[index]["mean_pairwise_distance"],
        ),
    )
    selected_indices = combinations[best_index]
    selected_train = train_scores[best_index]
    selected_heldout = _score_rows(heldout, selected_indices)

    normal_index = next(
        (index for index, row in enumerate(heldout)
         if _view_name(row) == (0.0, 0.0)),
        None,
    )
    if normal_index is None:
        raise ValueError("A normal-incidence (0,0) reference view is required")
    normal_heldout = _score_rows(heldout, (normal_index,))

    # Report the best one-view selection from training as a separate comparator.
    single_train_scores = [
        _score_rows(train, (index,))
        for index in range(len(train))
    ]
    best_single_index = max(
        range(len(single_train_scores)),
        key=lambda index: (
            single_train_scores[index]["minimum_pairwise_distance"],
            single_train_scores[index]["mean_pairwise_distance"],
        ),
    )
    best_single_heldout = _score_rows(heldout, (best_single_index,))

    per_pair_gain = {}
    for pair, row in selected_heldout["pairwise_distances"].items():
        base = normal_heldout["pairwise_distances"][pair]["combined_distance"]
        value = row["combined_distance"]
        per_pair_gain[pair] = {
            "normal_single_view_distance": base,
            "selected_multi_view_distance": value,
            "ratio": value / base if base > 0 else None,
        }

    baseline = normal_heldout["minimum_pairwise_distance"]
    selected = selected_heldout["minimum_pairwise_distance"]
    return {
        "n_views": n_views,
        "view_set_selection": {
            "selection_seed": document["angle_selection"]["selection_seed"],
            "held_out_seed": document["angle_selection"]["held_out_seed"],
            "selection_objective": (
                f"maximize the minimum of six pairwise Euclidean combinations "
                f"of {n_views} per-view pooled-SD-normalized W1 distances"
            ),
            "selected_views": selected_train["selected_views"],
            "training_minimum_pairwise_distance":
                selected_train["minimum_pairwise_distance"],
            "training_mean_pairwise_distance":
                selected_train["mean_pairwise_distance"],
            "held_out_minimum_pairwise_distance":
                selected_heldout["minimum_pairwise_distance"],
            "held_out_mean_pairwise_distance":
                selected_heldout["mean_pairwise_distance"],
            "held_out_bottleneck_pair": selected_heldout["bottleneck_pair"],
            "held_out_normal_incidence_only_minimum_pairwise_distance": baseline,
            "held_out_gain_over_normal_incidence": (
                selected / baseline if baseline > 0 else None
            ),
            "held_out_percent_gain_over_normal_incidence": (
                100.0 * (selected / baseline - 1.0) if baseline > 0 else None
            ),
            "held_out_best_single_view_selected_on_train":
                best_single_heldout["selected_views"],
            "held_out_best_single_view_minimum_pairwise_distance":
                best_single_heldout["minimum_pairwise_distance"],
        },
        "held_out_per_pair_gain": per_pair_gain,
        "held_out_selected_pairwise_distances":
            selected_heldout["pairwise_distances"],
        "held_out_normal_pairwise_distances":
            normal_heldout["pairwise_distances"],
        "all_train_combinations": [
            {
                "views": score["selected_views"],
                "minimum_pairwise_distance": score["minimum_pairwise_distance"],
                "mean_pairwise_distance": score["mean_pairwise_distance"],
                "bottleneck_pair": score["bottleneck_pair"],
            }
            for score in train_scores
        ],
        "interpretation_limits": [
            "This is a CAD-only view-design metric based on geometric path/chord distributions.",
            "The combined distance is a heuristic Euclidean combination, not a calibrated likelihood, classifier accuracy or AUC.",
            "The best view set is selected on one ray seed and evaluated on one held-out ray seed only.",
            "No Geant4 scattering, detector response, energy loss, measurement noise, alignment nuisance, or measured beam is included.",
            "A detector-level test is required before claiming that multi-view MCS actually improves architecture identification.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--n-views", type=int, default=2)
    args = parser.parse_args()
    document = json.loads(args.input.read_text(encoding="utf-8"))
    result = evaluate_view_combinations(document, args.n_views)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["view_set_selection"], indent=2))


if __name__ == "__main__":
    main()
