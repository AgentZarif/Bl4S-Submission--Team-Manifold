"""Mesh input, topology and optional ray-tracing utilities."""

from gyroidmcs.geometry.rays import (
    BeamPathBatch,
    OddIntersectionError,
    RayPath,
    STLRayTracer,
    pair_surface_intersections,
)
from gyroidmcs.geometry.ray_batch import run_ray_comparison_manifest
from gyroidmcs.geometry.ray_convergence import run_ray_count_convergence
from gyroidmcs.geometry.ray_statistics import BeamPathStatistics, summarize_beam_paths
from gyroidmcs.geometry.ray_tolerance import run_ray_tolerance_sensitivity
from gyroidmcs.geometry.stl import read_binary_stl
from gyroidmcs.geometry.topology import audit_stl, analyze_triangles

__all__ = [
    "BeamPathBatch",
    "BeamPathStatistics",
    "OddIntersectionError",
    "RayPath",
    "STLRayTracer",
    "audit_stl",
    "analyze_triangles",
    "pair_surface_intersections",
    "read_binary_stl",
    "run_ray_comparison_manifest",
    "run_ray_count_convergence",
    "run_ray_tolerance_sensitivity",
    "summarize_beam_paths",
]
