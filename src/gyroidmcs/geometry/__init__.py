"""Mesh input and geometric audit utilities."""

from gyroidmcs.geometry.stl import read_binary_stl
from gyroidmcs.geometry.topology import audit_stl, analyze_triangles

__all__ = ["audit_stl", "analyze_triangles", "read_binary_stl"]
