import copy

import numpy as np
import pytest

from gyroidmcs.geometry.ray_comparison import compare_ray_count_convergence


def _result(name_hash, offset=0.0):
    seeds = [100, 101, 102]
    schedule = [10, 20]
    curve = []
    for count in schedule:
        rows = []
        for index, seed in enumerate(seeds):
            rows.append(
                {
                    "seed": seed,
                    "mean_material_path_mm": 2.0 + offset + index * 0.1 + count * 0.001,
                    "mean_chord_count": 1.0 + offset + index * 0.2,
                    "material_hit_fraction": 0.5,
                    "traced_fraction": 1.0,
                    "nominal_tracker_acceptance_fraction": 1.0,
                }
            )
        curve.append(
            {
                "requested_rays_per_replicate": count,
                "replicate_estimates": rows,
            }
        )
    return {
        "schema": "gyroidmcs-ray-count-convergence-1.0",
        "geometry_sha256": name_hash,
        "base_beam_configuration": {"profile": "uniform_disk", "n_rays": 20, "seed": 100},
        "ray_count_schedule": schedule,
        "replicate_seeds": seeds,
        "accepted_only": True,
        "locator_tolerance_mm": 1e-9,
        "dedup_tolerance_mm": 1e-6,
        "metrics": [
            "mean_material_path_mm",
            "mean_chord_count",
            "material_hit_fraction",
            "traced_fraction",
            "nominal_tracker_acceptance_fraction",
        ],
        "convergence_curve": curve,
    }


def test_paired_comparison_uses_seed_matched_differences():
    result = compare_ray_count_convergence(
        {"network4": _result("a" * 64), "sheet4": _result("b" * 64, 0.25)}
    )
    pair = result["geometry_pairs"][0]
    first_metric = pair["paired_convergence"][0]["metrics"]["mean_material_path_mm"]
    assert pair["geometry_a"] == "network4"
    assert pair["geometry_b"] == "sheet4"
    assert first_metric["geometry_a_minus_geometry_b"] == pytest.approx(-0.25)
    assert first_metric["paired_replicate_differences"] == pytest.approx([-0.25] * 3)
    assert result["n_replicates"] == 3


def test_paired_comparison_rejects_mismatched_seeds():
    a = _result("a" * 64)
    b = _result("b" * 64)
    b["replicate_seeds"] = [200, 201, 202]
    with pytest.raises(ValueError, match="replicate seeds"):
        compare_ray_count_convergence({"a": a, "b": b})


def test_paired_comparison_rejects_duplicate_geometry_hashes():
    a = _result("a" * 64)
    b = _result("a" * 64)
    with pytest.raises(ValueError, match="distinct geometry"):
        compare_ray_count_convergence({"a": a, "b": b})


def test_paired_comparison_rejects_non_finite_metrics():
    a = _result("a" * 64)
    b = _result("b" * 64)
    b["convergence_curve"][0]["replicate_estimates"][0]["mean_chord_count"] = np.nan
    with pytest.raises(ValueError, match="non-finite"):
        compare_ray_count_convergence({"a": a, "b": b})
