"""Fixed-total-exposure optimization for multi-view experiments.

Per-view geometry distances are treated as standardized effect-size-like
screening quantities. If independent views receive fractions f_j of a fixed
total track budget, their idealized combined score is

    D_pair = sqrt(sum_j f_j * d_pair,j**2).

This is a design heuristic, not a statistical power calculation or predicted
classification accuracy. Its assumptions must be checked against transport
simulation and measured detector data.
"""

from __future__ import annotations

from itertools import combinations
from math import isfinite
from typing import Iterable

import numpy as np
from scipy.optimize import linprog


def _orientation(row: dict) -> tuple[float, float]:
    try:
        x_angle = float(row["tilt_x_deg"])
        y_angle = float(row["tilt_y_deg"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("each view requires numeric x/y tilt angles") from exc
    if not isfinite(x_angle) or not isfinite(y_angle):
        raise ValueError("view angles must be finite")
    return x_angle, y_angle


def _validate_rows(
    training: list[dict], heldout: list[dict]
) -> tuple[list[str], list[tuple[float, float]]]:
    if not training or len(training) != len(heldout):
        raise ValueError("training and held-out rows must be non-empty and aligned")

    train_seeds = {row.get("seed") for row in training if row.get("seed") is not None}
    test_seeds = {row.get("seed") for row in heldout if row.get("seed") is not None}
    if train_seeds and test_seeds and train_seeds.intersection(test_seeds):
        raise ValueError("training and held-out seed groups must be disjoint")

    train_angles = [_orientation(row) for row in training]
    test_angles = [_orientation(row) for row in heldout]
    if train_angles != test_angles:
        raise ValueError("training and held-out orientation grids must match")

    pair_names = sorted(training[0].get("pairwise_separation", {}))
    if not pair_names:
        raise ValueError("view rows must contain at least one geometry pair")
    expected = set(pair_names)
    for row in training + heldout:
        if set(row.get("pairwise_separation", {})) != expected:
            raise ValueError("all view rows must contain identical geometry-pair keys")
        for pair in pair_names:
            try:
                distance = float(row["pairwise_separation"][pair]["combined_distance"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"invalid distance for geometry pair {pair}") from exc
            if not isfinite(distance) or distance < 0:
                raise ValueError("all pairwise distances must be finite and non-negative")
    return pair_names, train_angles


def _distance_matrix(
    rows: list[dict], pairs: list[str], indices: tuple[int, ...]
) -> np.ndarray:
    """Return pair-by-view distances for one candidate view subset."""
    return np.asarray(
        [
            [
                float(rows[index]["pairwise_separation"][pair]["combined_distance"])
                for index in indices
            ]
            for pair in pairs
        ],
        dtype=float,
    )


def _optimal_fractions(distance_matrix: np.ndarray) -> tuple[np.ndarray, float]:
    """Solve the maximin track-fraction LP for a fixed candidate view subset."""
    if distance_matrix.ndim != 2 or distance_matrix.shape[1] < 1:
        raise ValueError("distance_matrix must have shape (n_pairs, n_views)")
    if not np.isfinite(distance_matrix).all() or np.any(distance_matrix < 0):
        raise ValueError("distance matrix must be finite and non-negative")

    squared = distance_matrix**2
    n_views = squared.shape[1]
    n_pairs = squared.shape[0]

    # Variables are f_1...f_m,t. Maximize t subject to
    # sum_j f_j*d_ij^2 >= t for every geometry pair i, sum f_j = 1.
    a_ub = np.column_stack([-squared, np.ones(n_pairs)])
    b_ub = np.zeros(n_pairs)
    a_eq = np.asarray([[1.0] * n_views + [0.0]])
    b_eq = np.asarray([1.0])
    objective = np.asarray([0.0] * n_views + [-1.0])
    bounds = [(0.0, 1.0)] * n_views + [(0.0, None)]

    solution = linprog(
        objective,
        A_ub=a_ub,
        b_ub=b_ub,
        A_eq=a_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs",
    )
    if not solution.success:
        raise RuntimeError(f"exposure-allocation optimization failed: {solution.message}")

    fractions = np.asarray(solution.x[:n_views], dtype=float)
    fractions[np.abs(fractions) < 1.0e-12] = 0.0
    fractions = fractions / np.sum(fractions)
    return fractions, float(np.sqrt(max(0.0, solution.x[-1])))


def _evaluate(distance_matrix: np.ndarray, fractions: np.ndarray) -> dict:
    scores = np.sqrt((distance_matrix**2) @ fractions)
    return {
        "per_pair_distances": scores.tolist(),
        "minimum_pairwise_distance": float(np.min(scores)),
        "mean_pairwise_distance": float(np.mean(scores)),
        "bottleneck_pair_index": int(np.argmin(scores)),
    }


def select_budgeted_views(
    training_rows: Iterable[dict],
    heldout_rows: Iterable[dict],
    n_candidate_views: int = 2,
    active_tolerance: float = 1.0e-8,
) -> dict:
    """Choose a view subset and track allocation under fixed total exposure.

    The view subset and fractions are selected using training/design scores
    only. The same subset and fractions are evaluated on disjoint held-out
    seed rows. All candidate combinations of size n_candidate_views are
    considered; zero-fraction views are reported but not treated as active.

    A normal-incidence view (0,0) must be present so that the held-out result
    can be compared with an all-exposure normal-incidence baseline.
    """
    if n_candidate_views < 1:
        raise ValueError("n_candidate_views must be at least one")
    if not isfinite(active_tolerance) or active_tolerance < 0:
        raise ValueError("active_tolerance must be finite and non-negative")

    training = list(training_rows)
    heldout = list(heldout_rows)
    pairs, angles = _validate_rows(training, heldout)
    if n_candidate_views > len(training):
        raise ValueError("n_candidate_views exceeds number of orientations")

    normal_index = next(
        (index for index, angle_pair in enumerate(angles) if angle_pair == (0.0, 0.0)),
        None,
    )
    if normal_index is None:
        raise ValueError("normal-incidence (0,0) view is required as a baseline")

    candidates = []
    for indices in combinations(range(len(training)), n_candidate_views):
        train_matrix = _distance_matrix(training, pairs, indices)
        fractions, train_minimum = _optimal_fractions(train_matrix)
        train_evaluation = _evaluate(train_matrix, fractions)
        candidates.append(
            {
                "indices": indices,
                "fractions": fractions,
                "train_minimum": train_minimum,
                "train_evaluation": train_evaluation,
            }
        )

    selected = max(
        candidates,
        key=lambda item: (
            item["train_minimum"],
            item["train_evaluation"]["mean_pairwise_distance"],
        ),
    )
    indices = selected["indices"]
    fractions = selected["fractions"]

    heldout_matrix = _distance_matrix(heldout, pairs, indices)
    heldout_evaluation = _evaluate(heldout_matrix, fractions)

    baseline_matrix = _distance_matrix(heldout, pairs, (normal_index,))
    baseline = _evaluate(baseline_matrix, np.asarray([1.0]))

    per_pair = {}
    for pair_index, pair in enumerate(pairs):
        selected_score = heldout_evaluation["per_pair_distances"][pair_index]
        baseline_score = baseline["per_pair_distances"][pair_index]
        per_pair[pair] = {
            "normal_only_distance": baseline_score,
            "selected_budgeted_distance": selected_score,
            "ratio": selected_score / baseline_score if baseline_score > 0 else None,
        }

    selected_views = [
        {
            "tilt_x_deg": angles[index][0],
            "tilt_y_deg": angles[index][1],
            "track_fraction": float(fraction),
            "active": bool(fraction > active_tolerance),
        }
        for index, fraction in zip(indices, fractions)
    ]

    return {
        "objective": (
            "maximize worst geometry-pair distance using sqrt(sum_j "
            "f_j*d_ij^2), with f_j fractions of one fixed total track budget"
        ),
        "allocation_assumption": (
            "Independent view contributions whose squared standardized "
            "separation scales linearly with allocated track fraction."
        ),
        "selection_seed_groups": sorted(
            {row.get("seed") for row in training if row.get("seed") is not None}
        ),
        "heldout_seed_groups": sorted(
            {row.get("seed") for row in heldout if row.get("seed") is not None}
        ),
        "candidate_view_count": n_candidate_views,
        "selected_views": selected_views,
        "active_view_count": sum(item["active"] for item in selected_views),
        "training_minimum_pairwise_distance": selected["train_minimum"],
        "heldout_minimum_pairwise_distance": heldout_evaluation[
            "minimum_pairwise_distance"
        ],
        "heldout_mean_pairwise_distance": heldout_evaluation[
            "mean_pairwise_distance"
        ],
        "heldout_bottleneck_pair": pairs[
            heldout_evaluation["bottleneck_pair_index"]
        ],
        "heldout_normal_only_minimum_pairwise_distance": baseline[
            "minimum_pairwise_distance"
        ],
        "heldout_gain_over_normal_only": (
            heldout_evaluation["minimum_pairwise_distance"]
            / baseline["minimum_pairwise_distance"]
            if baseline["minimum_pairwise_distance"] > 0
            else None
        ),
        "heldout_per_pair": per_pair,
        "interpretation_limits": [
            "This is an allocation-aware CAD screening objective, not detector accuracy or statistical power.",
            "The squared-distance/fraction rule assumes independent view information and must be checked with a detector-level model.",
            "Track acceptance, view-dependent efficiency, mounting time and systematics are not included unless supplied in the per-view distances.",
            "A zero fraction means the nominal candidate set reduces to fewer active views.",
            "Do not claim a multi-view advantage unless its held-out fixed-budget worst-case score exceeds the single-view baseline.",
        ],
    }
