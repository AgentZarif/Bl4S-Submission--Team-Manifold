import pytest

from gyroidmcs.design.budget import select_budgeted_views


PAIR_NAMES = ["A_vs_B", "A_vs_C"]


def row(x_angle, y_angle, distances, seed):
    return {
        "tilt_x_deg": x_angle,
        "tilt_y_deg": y_angle,
        "seed": seed,
        "pairwise_separation": {
            name: {"combined_distance": float(value)}
            for name, value in zip(PAIR_NAMES, distances)
        },
    }


def test_budget_optimizer_splits_fixed_exposure_to_protect_two_pairs():
    train = [
        row(0, 0, [1.0, 3.0], 1),
        row(25, 0, [3.0, 1.0], 1),
        row(0, 25, [0.4, 0.4], 1),
    ]
    heldout = [
        row(0, 0, [1.0, 3.0], 2),
        row(25, 0, [3.0, 1.0], 2),
        row(0, 25, [0.4, 0.4], 2),
    ]
    result = select_budgeted_views(train, heldout, n_candidate_views=2)
    assert result["selected_views"][0]["tilt_x_deg"] == 0.0
    assert result["selected_views"][1]["tilt_x_deg"] == 25.0
    assert result["selected_views"][0]["track_fraction"] == pytest.approx(0.5)
    assert result["selected_views"][1]["track_fraction"] == pytest.approx(0.5)
    assert result["heldout_minimum_pairwise_distance"] == pytest.approx(5.0**0.5)
    assert result["heldout_gain_over_normal_only"] > 1.0


def test_budget_optimizer_can_allocate_all_exposure_to_normal_view():
    train = [
        row(0, 0, [3.0, 3.0], 11),
        row(25, 0, [1.0, 1.0], 11),
    ]
    heldout = [
        row(0, 0, [3.0, 3.0], 12),
        row(25, 0, [1.0, 1.0], 12),
    ]
    result = select_budgeted_views(train, heldout, n_candidate_views=2)
    assert result["active_view_count"] == 1
    assert result["selected_views"][0]["track_fraction"] == pytest.approx(1.0)
    assert result["selected_views"][1]["track_fraction"] == pytest.approx(0.0)
    assert result["heldout_gain_over_normal_only"] == pytest.approx(1.0)


def test_budget_optimizer_rejects_seed_overlap():
    train = [row(0, 0, [1, 2], 5), row(25, 0, [2, 1], 5)]
    heldout = [row(0, 0, [1, 2], 5), row(25, 0, [2, 1], 5)]
    with pytest.raises(ValueError, match="seed groups must be disjoint"):
        select_budgeted_views(train, heldout, n_candidate_views=2)


def test_budget_optimizer_requires_normal_reference_and_matching_grid():
    train = [row(15, 0, [1, 2], 1), row(25, 0, [2, 1], 1)]
    heldout = [row(15, 0, [1, 2], 2), row(25, 0, [2, 1], 2)]
    with pytest.raises(ValueError, match="normal-incidence"):
        select_budgeted_views(train, heldout, n_candidate_views=2)


def test_budget_optimizer_rejects_nonfinite_distances():
    train = [row(0, 0, [1, 2], 1), row(25, 0, [2, 1], 1)]
    heldout = [row(0, 0, [1, 2], 2), row(25, 0, [2, 1], 2)]
    train[0]["pairwise_separation"]["A_vs_B"]["combined_distance"] = float("nan")
    with pytest.raises(ValueError, match="finite and non-negative"):
        select_budgeted_views(train, heldout, n_candidate_views=2)
