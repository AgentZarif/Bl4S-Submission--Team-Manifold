"""Mesh input, topology and optional ray-tracing utilities."""

from gyroidmcs.geometry.rays import (
    BeamPathBatch,
    OddIntersectionError,
    RayPath,
    STLRayTracer,
    pair_surface_intersections,
)
from gyroidmcs.geometry.stl import read_binary_stl
from gyroidmcs.geometry.topology import audit_stl, analyze_triangles

__all__ = [
    "BeamPathBatch",
    "OddIntersectionError",
    "RayPath",
    "STLRayTracer",
    "audit_stl",
    "analyze_triangles",
    "pair_surface_intersections",
    "read_binary_stl",
]
