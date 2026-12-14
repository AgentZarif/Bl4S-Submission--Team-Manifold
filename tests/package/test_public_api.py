from __future__ import annotations

import gyroidmcs


def test_public_root_exports_are_importable_without_vtk():
    required = (
        "BeamConfig",
        "STLRayTracer",
        "analyze_hit_run_manifest",
        "compare_ray_count_convergence",
        "run_ray_count_convergence",
        "run_ray_tolerance_sensitivity",
        "summarize_map_repeatability",
        "analyze_architecture_pitch_blocks",
        "scattering_width_summary",
        "verify_provenance_record",
    )
    for name in required:
        assert hasattr(gyroidmcs, name), name
        assert name in gyroidmcs.__all__, name
    assert callable(gyroidmcs.analyze_hit_run_manifest)
    assert callable(gyroidmcs.compare_ray_count_convergence)
    assert callable(gyroidmcs.summarize_map_repeatability)
    assert callable(gyroidmcs.analyze_architecture_pitch_blocks)
    assert callable(gyroidmcs.scattering_width_summary)
    assert callable(gyroidmcs.verify_provenance_record)
