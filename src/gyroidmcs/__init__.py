"""GyroidMCS: geometry-aware multiple-scattering research tools."""

from gyroidmcs.beam.profiles import BeamConfig, BeamSample, generate_beam
from gyroidmcs.design.budget import select_budgeted_views
from gyroidmcs.design.distances import empirical_wasserstein_1d, pair_separation
from gyroidmcs.design.view_selection import select_minimax_views
from gyroidmcs.detector import (
    analyze_hit_run_manifest,
    analyze_architecture_pitch_blocks,
    scattering_width_summary,
    COVARIANCE_METRICS,
    CovarianceDifference,
    CovarianceMapSet,
    SeedCovarianceAggregate,
    aggregate_seed_covariance_differences,
    summarize_map_repeatability,
    HitSchemaError,
    TrackBatch,
    covariance_maps,
    reconstruct_hit_only_csv,
    subtract_empty_covariance_maps,
)
from gyroidmcs.geometry.ray_batch import run_ray_comparison_manifest
from gyroidmcs.geometry.ray_comparison import compare_ray_count_convergence
from gyroidmcs.geometry.ray_convergence import run_ray_count_convergence
from gyroidmcs.geometry.ray_statistics import BeamPathStatistics, summarize_beam_paths
from gyroidmcs.geometry.ray_tolerance import run_ray_tolerance_sensitivity
from gyroidmcs.geometry.rays import (
    BeamPathBatch,
    OddIntersectionError,
    RayPath,
    STLRayTracer,
    pair_surface_intersections,
)
from gyroidmcs.geometry.stl import read_binary_stl
from gyroidmcs.geometry.topology import audit_stl, analyze_triangles
from gyroidmcs.reporting.provenance import (
    ProvenanceInput,
    build_provenance_record,
    write_provenance_json,
    verify_provenance_record,
)

__version__ = "0.1.0"

__all__ = [
    "BeamConfig",
    "analyze_hit_run_manifest",
    "analyze_architecture_pitch_blocks",
    "scattering_width_summary",
    "COVARIANCE_METRICS",
    "CovarianceDifference",
    "CovarianceMapSet",
    "SeedCovarianceAggregate",
    "aggregate_seed_covariance_differences",
    "summarize_map_repeatability",
    "HitSchemaError",
    "TrackBatch",
    "covariance_maps",
    "reconstruct_hit_only_csv",
    "subtract_empty_covariance_maps",
    "BeamPathBatch",
    "BeamPathStatistics",
    "BeamSample",
    "OddIntersectionError",
    "RayPath",
    "ProvenanceInput",
    "STLRayTracer",
    "audit_stl",
    "build_provenance_record",
    "analyze_triangles",
    "empirical_wasserstein_1d",
    "generate_beam",
    "pair_separation",
    "pair_surface_intersections",
    "read_binary_stl",
    "select_budgeted_views",
    "select_minimax_views",
    "run_ray_comparison_manifest",
    "run_ray_count_convergence",
    "run_ray_tolerance_sensitivity",
    "compare_ray_count_convergence",
    "summarize_beam_paths",
    "write_provenance_json",
    "verify_provenance_record",
    "__version__",
]
