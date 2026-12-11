import numpy as np
import pytest

from gyroidmcs.design.distances import empirical_wasserstein_1d, pair_separation
from gyroidmcs.design.view_selection import select_minimax_views

PAIRS = [
    "network4_vs_network8",
    "network4_vs_sheet4",
    "network4_vs_sheet8",
    "network8_vs_sheet4",
    "network8_vs_sheet8",
    "sheet4_vs_sheet8",
]


def make_row(x, y, values, seed):
    return {
        "tilt_x_deg": x,
        "tilt_y_deg": y,
        "seed": seed,
        "pairwise_separation": {
            pair: {"combined_distance": float(value)}
            for pair, value in zip(PAIRS, values)
        },
    }


def test_empirical_wasserstein_distance():
    assert empirical_wasserstein_1d([0, 1, 2], [1, 2, 3]) == pytest.approx(1.0)
    assert empirical_wasserstein_1d([0, 1], [0, 1]) == 0.0


def test_wasserstein_rejects_mismatched_or_invalid_samples():
    with pytest.raises(ValueError, match="equal sample sizes"):
        empirical_wasserstein_1d([1, 2], [1])
    with pytest.raises(ValueError, match="finite"):
        empirical_wasserstein_1d([1, np.nan], [1, 2])


def test_pair_separation_has_expected_fields_and_positive_score():
    sample_a = {"path_mm": [1, 2, 3, 4], "chord_count": [0, 0, 1, 1]}
    sample_b = {"path_mm": [2, 3, 4, 5], "chord_count": [1, 1, 2, 2]}
    result = pair_separation(sample_a, sample_b)
    assert result["path_wasserstein1_mm"] == pytest.approx(1.0)
    assert result["chord_count_wasserstein1"] == pytest.approx(1.0)
    assert result["combined_distance"] > 0


def test_minimax_selector_uses_train_scores_and_reports_heldout():
    train = [
        make_row(0, 0, [1.0, 1.0, 0.5, 1.0, 1.0, 1.0], 10),
        make_row(25, 0, [1.0, 1.0, 0.9, 1.0, 1.0, 1.0], 10),
        make_row(0, 25, [0.1, 0.1, 0.1, 0.1, 0.1, 0.1], 10),
    ]
    heldout = [
        make_row(0, 0, [0.9, 0.9, 0.4, 0.9, 0.9, 0.9], 20),
        make_row(25, 0, [0.9, 0.9, 0.8, 0.9, 0.9, 0.9], 20),
        make_row(0, 25, [0.2, 0.2, 0.2, 0.2, 0.2, 0.2], 20),
    ]
    result = select_minimax_views(train, heldout, n_views=2)
    assert result["selected_views"] == [(0.0, 0.0), (25.0, 0.0)]
    assert result["heldout_minimum_pairwise_distance"] > (
        result["heldout_normal_minimum_pairwise_distance"]
    )
    assert result["selection_seed"] == 10
    assert result["heldout_seed"] == 20


def test_minimax_selector_rejects_mismatched_grids_and_invalid_view_count():
    train = [make_row(0, 0, [1] * 6, 1), make_row(25, 0, [1] * 6, 1)]
    heldout = [make_row(0, 0, [1] * 6, 2), make_row(-25, 0, [1] * 6, 2)]
    with pytest.raises(ValueError, match="grids must match"):
        select_minimax_views(train, heldout, n_views=1)
    with pytest.raises(ValueError, match="exceeds"):
        select_minimax_views(train[:1], [heldout[0]], n_views=2)


def test_minimax_selector_rejects_reused_seed_group():
    train = [
        make_row(0, 0, [1.0] * 6, 10),
        make_row(25, 0, [1.2] * 6, 10),
    ]
    heldout = [
        make_row(0, 0, [1.1] * 6, 10),
        make_row(25, 0, [1.3] * 6, 10),
    ]
    with pytest.raises(ValueError, match="seed groups must be disjoint"):
        select_minimax_views(train, heldout, n_views=2)


def test_minimax_selector_rejects_nonfinite_distance():
    train = [
        make_row(0, 0, [1.0] * 6, 10),
        make_row(25, 0, [1.2] * 6, 10),
    ]
    heldout = [
        make_row(0, 0, [1.1] * 6, 20),
        make_row(25, 0, [1.3] * 6, 20),
    ]
    train[0]["pairwise_separation"][PAIRS[0]]["combined_distance"] = float("nan")
    with pytest.raises(ValueError, match="finite and non-negative"):
        select_minimax_views(train, heldout, n_views=2)
