"""Train/held-out selection of small incidence-view sets."""

from __future__ import annotations

from itertools import combinations
from math import isfinite
from typing import Iterable


def _view_key(row: dict) -> tuple[float, float]:
    try:
        tilt_x = float(row["tilt_x_deg"])
        tilt_y = float(row["tilt_y_deg"])
        if not isfinite(tilt_x) or not isfinite(tilt_y):
            raise ValueError("view angles must be finite")
        return tilt_x, tilt_y
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("each view row needs finite tilt_x_deg and tilt_y_deg") from exc


def _pair_scores(rows: list[dict], selected: tuple[int, ...]) -> dict:
    pair_names = tuple(rows[selected[0]]["pairwise_separation"])
    result = {}
    for pair in pair_names:
        values = []
        for index in selected:
            try:
                value = float(rows[index]["pairwise_separation"][pair]["combined_distance"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"missing or invalid combined distance for pair {pair}") from exc
            if not isfinite(value) or value < 0:
                raise ValueError("pairwise distances must be finite and non-negative")
            values.append(value)
        result[pair] = {
            "per_view_distances": values,
            "combined_distance": float(sum(value * value for value in values) ** 0.5),
        }
    return result


def _score(rows: list[dict], selected: tuple[int, ...]) -> dict:
    pair_distances = _pair_scores(rows, selected)
    distances = {
        pair: record["combined_distance"]
        for pair, record in pair_distances.items()
    }
    bottleneck = min(distances, key=distances.get)
    return {
        "selected_views": [_view_key(rows[index]) for index in selected],
        "pairwise_distances": pair_distances,
        "minimum_pairwise_distance": float(distances[bottleneck]),
        "mean_pairwise_distance": float(sum(distances.values()) / len(distances)),
        "bottleneck_pair": bottleneck,
    }


def select_minimax_views(
    training_rows: Iterable[dict],
    heldout_rows: Iterable[dict],
    n_views: int = 2,
) -> dict:
    """Choose views on training/design scores and evaluate the frozen set.

    Each row represents one orientation and contains a mapping of geometry-pair
    names to records with a combined_distance field. The objective combines
    per-view distances in quadrature for each geometry pair, then maximizes the
    minimum distance over all pairs (a maximin design).

    IMPORTANT: this legacy score treats each candidate view as if it received
    its own full standalone exposure. It is an unbudgeted screening score and
    must not be used to claim a gain over a single view at fixed total tracks.
    For fixed total exposure, use select_budgeted_views, which allocates track
    fractions summing to one and can assign zero tracks to an unhelpful view.

    A normal-incidence row (0, 0) is required as a reference. No held-out value
    is used to select the view set.
    """
    if n_views < 1:
        raise ValueError("n_views must be at least one")
    train = list(training_rows)
    test = list(heldout_rows)
    if not train or len(train) != len(test):
        raise ValueError("training and held-out view rows must be non-empty and aligned")

    train_keys = [_view_key(row) for row in train]
    test_keys = [_view_key(row) for row in test]
    if train_keys != test_keys:
        raise ValueError("training and held-out orientation grids must match")

    train_seeds = {row.get("seed") for row in train if row.get("seed") is not None}
    heldout_seeds = {row.get("seed") for row in test if row.get("seed") is not None}
    if train_seeds and heldout_seeds and train_seeds.intersection(heldout_seeds):
        raise ValueError("training and held-out seed groups must be disjoint")

    if n_views > len(train):
        raise ValueError("n_views exceeds the number of candidate orientations")

    reference_pairs = set(train[0].get("pairwise_separation", {}))
    if not reference_pairs:
        raise ValueError("view rows must contain at least one geometry pair")
    for row in train + test:
        if set(row.get("pairwise_separation", {})) != reference_pairs:
            raise ValueError("all view rows must contain the same geometry-pair keys")

    choices = list(combinations(range(len(train)), n_views))
    train_scores = [_score(train, choice) for choice in choices]
    selected_index = max(
        range(len(train_scores)),
        key=lambda index: (
            train_scores[index]["minimum_pairwise_distance"],
            train_scores[index]["mean_pairwise_distance"],
        ),
    )
    selected_choice = choices[selected_index]
    selected_train = train_scores[selected_index]
    selected_test = _score(test, selected_choice)

    normal_index = next(
        (index for index, key in enumerate(test_keys) if key == (0.0, 0.0)),
        None,
    )
    if normal_index is None:
        raise ValueError("a normal-incidence (0, 0) reference view is required")
    normal_test = _score(test, (normal_index,))

    single_train = [_score(train, (index,)) for index in range(len(train))]
    best_single_index = max(
        range(len(single_train)),
        key=lambda index: (
            single_train[index]["minimum_pairwise_distance"],
            single_train[index]["mean_pairwise_distance"],
        ),
    )
    best_single_test = _score(test, (best_single_index,))

    selected_minimum = selected_test["minimum_pairwise_distance"]
    baseline_minimum = normal_test["minimum_pairwise_distance"]
    per_pair_gain = {}
    for pair, record in selected_test["pairwise_distances"].items():
        baseline = normal_test["pairwise_distances"][pair]["combined_distance"]
        selected = record["combined_distance"]
        per_pair_gain[pair] = {
            "normal_single_view_distance": baseline,
            "selected_multi_view_distance": selected,
            "ratio": selected / baseline if baseline > 0 else None,
        }

    return {
        "n_views": n_views,
        "selection_seed": train[0].get("seed"),
        "heldout_seed": test[0].get("seed"),
        "selected_views": selected_train["selected_views"],
        "training_minimum_pairwise_distance": selected_train["minimum_pairwise_distance"],
        "training_mean_pairwise_distance": selected_train["mean_pairwise_distance"],
        "heldout_minimum_pairwise_distance": selected_minimum,
        "heldout_mean_pairwise_distance": selected_test["mean_pairwise_distance"],
        "heldout_bottleneck_pair": selected_test["bottleneck_pair"],
        "heldout_normal_minimum_pairwise_distance": baseline_minimum,
        "heldout_gain_over_normal": (
            selected_minimum / baseline_minimum if baseline_minimum > 0 else None
        ),
        "heldout_percent_gain_over_normal": (
            100.0 * (selected_minimum / baseline_minimum - 1.0)
            if baseline_minimum > 0 else None
        ),
        "heldout_best_single_view": best_single_test["selected_views"],
        "heldout_best_single_minimum_pairwise_distance": (
            best_single_test["minimum_pairwise_distance"]
        ),
        "heldout_per_pair_gain": per_pair_gain,
        "heldout_selected_pairwise_distances": selected_test["pairwise_distances"],
        "heldout_normal_pairwise_distances": normal_test["pairwise_distances"],
        "interpretation_limits": [
            "This is a CAD/design score, not detector accuracy or ROC-AUC.",
            "The view set is selected only on training/design scores.",
            "The held-out score is valid only for an untouched independent design seed.",
            "Distances are combined heuristically in quadrature.",
            "Equal total track/exposure budgets must be enforced in any detector comparison.",
        ],
    }
