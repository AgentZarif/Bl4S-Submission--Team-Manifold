from __future__ import annotations

import numpy as np
import pytest

from gyroidmcs.geometry.rays import pair_surface_intersections


@pytest.mark.parametrize(
    "tolerance",
    [True, False, np.bool_(True), "1e-6", float("nan"), float("inf"), 0.0, -1.0],
)
def test_pair_surface_intersections_rejects_invalid_dedup_tolerance(tolerance):
    with pytest.raises(ValueError, match="dedup_tolerance_mm"):
        pair_surface_intersections(
            [],
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 1.0),
            dedup_tolerance_mm=tolerance,
        )


def test_pair_surface_intersections_preserves_zero_path_for_no_crossings():
    path = pair_surface_intersections(
        [],
        (0.0, 0.0, 0.0),
        (0.0, 0.0, 1.0),
        dedup_tolerance_mm=1e-6,
    )
    assert path.total_path_mm == pytest.approx(0.0)
    assert path.chord_count == 0
