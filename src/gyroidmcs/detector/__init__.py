"""Hit-only detector-data analysis."""

from gyroidmcs.detector.batch import analyze_hit_run_manifest
from gyroidmcs.detector.factorial import (
    analyze_architecture_pitch_blocks,
    scattering_width_summary,
)
from gyroidmcs.detector.observables import (
    COVARIANCE_METRICS,
    CovarianceDifference,
    CovarianceMapSet,
    SeedCovarianceAggregate,
    aggregate_seed_covariance_differences,
    covariance_maps,
    subtract_empty_covariance_maps,
)
from gyroidmcs.detector.repeatability import summarize_map_repeatability
from gyroidmcs.detector.reconstruction import (
    EXCLUDED_COLUMNS,
    RECONSTRUCTION_COLUMNS,
    HitSchemaError,
    TrackBatch,
    reconstruct_hit_only_csv,
)

__all__ = [
    "analyze_hit_run_manifest",
    "analyze_architecture_pitch_blocks",
    "scattering_width_summary",
    "COVARIANCE_METRICS",
    "CovarianceDifference",
    "CovarianceMapSet",
    "SeedCovarianceAggregate",
    "aggregate_seed_covariance_differences",
    "summarize_map_repeatability",
    "EXCLUDED_COLUMNS",
    "RECONSTRUCTION_COLUMNS",
    "HitSchemaError",
    "TrackBatch",
    "covariance_maps",
    "reconstruct_hit_only_csv",
    "subtract_empty_covariance_maps",
]
