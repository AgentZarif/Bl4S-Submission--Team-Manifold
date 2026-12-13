#!/usr/bin/env python3
"""Generate a reproducible, position-balanced order for the four BL4S coupons.

The schedule uses randomized cyclic Latin-square cycles. Within every complete
four-block cycle, each specimen appears once in each of the four acquisition
positions. It balances order effects; it does not randomize sample identity or
remove the need to record timestamps and detector conditions.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

SAMPLES = ("network4", "network8", "sheet4", "sheet8")


def generate_schedule(*, n_blocks: int = 5, seed: int = 20261213) -> dict[str, Any]:
    """Return a seeded schedule with balanced specimen positions.

    At least four blocks are required for one complete balanced cycle.
    Additional cycles are independently shuffled. A partial final cycle keeps
    each specimen's count in any acquisition position within one of the others.
    """
    if isinstance(n_blocks, bool) or not isinstance(n_blocks, int) or n_blocks < 4:
        raise ValueError("n_blocks must be an integer of at least four")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")

    rng = random.Random(seed)
    base = list(SAMPLES)
    rng.shuffle(base)
    rotations = [base[offset:] + base[:offset] for offset in range(len(SAMPLES))]

    rows: list[list[str]] = []
    cycle_details: list[dict[str, Any]] = []
    while len(rows) < n_blocks:
        cycle = [row.copy() for row in rotations]
        rng.shuffle(cycle)
        selected = cycle[: min(len(cycle), n_blocks - len(rows))]
        cycle_start = len(rows) + 1
        rows.extend(selected)
        cycle_details.append(
            {
                "first_block_number": cycle_start,
                "blocks_in_cycle": len(selected),
                "complete_balanced_cycle": len(selected) == len(SAMPLES),
            }
        )

    position_counts = {
        sample: [
            sum(row[position] == sample for row in rows)
            for position in range(len(SAMPLES))
        ]
        for sample in SAMPLES
    }
    return {
        "schema": "bl4s-balanced-sample-run-order-1.0",
        "design": (
            "Seeded restricted randomization using cyclic Latin-square rotations; "
            "each complete four-block cycle places every specimen once in each "
            "acquisition position."
        ),
        "seed": seed,
        "n_blocks": n_blocks,
        "sample_ids": list(SAMPLES),
        "position_labels": ["first", "second", "third", "fourth"],
        "blocks": [
            {
                "block_id": f"block-{index + 1:02d}",
                "targets_in_order": row,
            }
            for index, row in enumerate(rows)
        ],
        "cycles": cycle_details,
        "position_counts_by_sample": position_counts,
        "limits": [
            "This balances acquisition order only; it does not correct detector drift.",
            "Retain empty-holder runs before and after each block.",
            "Freeze and archive the generated schedule before collecting labelled data.",
            "Do not reorder runs after looking at sample responses.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=int, default=5)
    parser.add_argument("--seed", type=int, default=20261213)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    try:
        schedule = generate_schedule(n_blocks=args.blocks, seed=args.seed)
    except ValueError as exc:
        parser.error(str(exc))

    payload = json.dumps(schedule, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(payload, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
        print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
