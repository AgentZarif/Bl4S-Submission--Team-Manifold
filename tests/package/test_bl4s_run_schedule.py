from __future__ import annotations

from scripts.generate_bl4s_balanced_run_schedule import SAMPLES, generate_schedule


def test_schedule_contains_each_specimen_once_per_block():
    schedule = generate_schedule(n_blocks=5, seed=1234)
    for block in schedule["blocks"]:
        assert sorted(block["targets_in_order"]) == sorted(SAMPLES)


def test_every_complete_cycle_balances_each_position():
    schedule = generate_schedule(n_blocks=8, seed=20261213)
    rows = [block["targets_in_order"] for block in schedule["blocks"]]
    for start in range(0, len(rows), 4):
        cycle = rows[start : start + 4]
        if len(cycle) == 4:
            for position in range(4):
                assert sorted(row[position] for row in cycle) == sorted(SAMPLES)


def test_partial_cycle_keeps_position_counts_balanced():
    schedule = generate_schedule(n_blocks=5, seed=99)
    for position in range(4):
        counts = [
            schedule["position_counts_by_sample"][sample][position]
            for sample in SAMPLES
        ]
        assert max(counts) - min(counts) <= 1


def test_schedule_is_reproducible_for_a_fixed_seed():
    assert generate_schedule(n_blocks=5, seed=42) == generate_schedule(
        n_blocks=5, seed=42
    )
    assert generate_schedule(n_blocks=5, seed=42) != generate_schedule(
        n_blocks=5, seed=43
    )


def test_schedule_rejects_fewer_than_four_blocks_and_boolean_inputs():
    import pytest

    with pytest.raises(ValueError, match="at least four"):
        generate_schedule(n_blocks=3)
    with pytest.raises(ValueError, match="integer"):
        generate_schedule(n_blocks=True)
    with pytest.raises(ValueError, match="seed"):
        generate_schedule(seed=True)
