"""Boundary-topology audit for triangulated STL surfaces.

The reported invariants belong to the finite triangulated boundary surface.
They are not automatically the Betti numbers of the enclosed solid or its
complement. A genus is returned only for a closed, connected, orientable
surface component with an integral Euler-genus relation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import numpy.typing as npt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from gyroidmcs.geometry.stl import read_binary_stl, sha256_file

DEFAULT_WELD_TOLERANCES_MM = (1.0e-7, 1.0e-6, 1.0e-5, 1.0e-4)


def _validate_triangles(triangles: npt.ArrayLike, tolerance_mm: float) -> npt.NDArray:
    tri = np.asarray(triangles, dtype=np.float64)
    if tri.ndim != 3 or tri.shape[1:] != (3, 3) or len(tri) == 0:
        raise ValueError("triangles must be a non-empty array with shape (n, 3, 3)")
    if not np.isfinite(tri).all():
        raise ValueError("triangle coordinates must all be finite")
    if not np.isfinite(tolerance_mm) or tolerance_mm <= 0:
        raise ValueError("weld tolerance must be finite and positive")
    return tri


def analyze_triangles(triangles: npt.ArrayLike, tolerance_mm: float = 1.0e-6) -> dict:
    """Audit one triangulated surface after tolerance-dependent vertex welding.

    The weld operation maps coordinates to a tolerance-sized integer grid by
    rounding. Results can therefore depend on the stated tolerance; callers
    should use a tolerance sweep for research-grade mesh claims.
    """
    tri = _validate_triangles(triangles, tolerance_mm)
    face_count = len(tri)
    raw_vertices = tri.reshape((-1, 3))
    bounds_min = raw_vertices.min(axis=0)
    bounds_max = raw_vertices.max(axis=0)

    keys = np.rint(raw_vertices / tolerance_mm).astype(np.int64)
    _, inverse = np.unique(keys, axis=0, return_inverse=True)
    faces = inverse.reshape((-1, 3)).astype(np.int64, copy=False)
    vertex_count = int(np.max(faces)) + 1

    degenerate_faces = (
        (faces[:, 0] == faces[:, 1])
        | (faces[:, 1] == faces[:, 2])
        | (faces[:, 2] == faces[:, 0])
    )
    degenerate_count = int(np.count_nonzero(degenerate_faces))

    directed_edges = np.concatenate(
        (faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]),
        axis=0,
    )
    orientation_signs = np.where(
        directed_edges[:, 0] < directed_edges[:, 1], 1, -1
    ).astype(np.int8)
    undirected_edges = np.sort(directed_edges, axis=1)
    unique_edges, edge_inverse, edge_counts = np.unique(
        undirected_edges,
        axis=0,
        return_inverse=True,
        return_counts=True,
    )
    edge_count = int(len(unique_edges))
    boundary_count = int(np.count_nonzero(edge_counts == 1))
    nonmanifold_count = int(np.count_nonzero(edge_counts > 2))
    orientation_sums = np.bincount(
        edge_inverse, weights=orientation_signs, minlength=edge_count
    )
    orientation_mismatch = (edge_counts == 2) & (orientation_sums != 0)
    orientation_mismatch_count = int(np.count_nonzero(orientation_mismatch))

    adjacency = coo_matrix(
        (
            np.ones(2 * edge_count, dtype=np.uint8),
            (
                np.concatenate((unique_edges[:, 0], unique_edges[:, 1])),
                np.concatenate((unique_edges[:, 1], unique_edges[:, 0])),
            ),
        ),
        shape=(vertex_count, vertex_count),
    ).tocsr()
    component_count, vertex_labels = connected_components(
        adjacency, directed=False, return_labels=True
    )
    face_labels = vertex_labels[faces[:, 0]]
    edge_labels = vertex_labels[unique_edges[:, 0]]

    vertices_per_component = np.bincount(vertex_labels, minlength=component_count)
    edges_per_component = np.bincount(edge_labels, minlength=component_count)
    faces_per_component = np.bincount(face_labels, minlength=component_count)

    boundary_per_component = np.bincount(
        edge_labels[edge_counts == 1], minlength=component_count
    )
    nonmanifold_per_component = np.bincount(
        edge_labels[edge_counts > 2], minlength=component_count
    )
    orientation_bad_per_component = np.bincount(
        edge_labels[orientation_mismatch], minlength=component_count
    )

    components = []
    for component in range(component_count):
        v = int(vertices_per_component[component])
        e = int(edges_per_component[component])
        f = int(faces_per_component[component])
        chi = v - e + f
        closed_orientable = (
            boundary_per_component[component] == 0
            and nonmanifold_per_component[component] == 0
            and orientation_bad_per_component[component] == 0
            and degenerate_count == 0
        )
        genus = None
        genus_integral = None
        if closed_orientable:
            numerator = 2 - chi
            if numerator >= 0 and numerator % 2 == 0:
                genus = numerator // 2
                genus_integral = True
            else:
                genus_integral = False

        components.append(
            {
                "component": component,
                "vertices": v,
                "edges": e,
                "faces": f,
                "euler_characteristic": chi,
                "boundary_edges": int(boundary_per_component[component]),
                "nonmanifold_edges": int(nonmanifold_per_component[component]),
                "orientation_mismatch_edges": int(orientation_bad_per_component[component]),
                "closed_orientable_2manifold_screen": bool(closed_orientable),
                "genus_if_closed_orientable": genus,
                "genus_integrality_check": genus_integral,
            }
        )

    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    triangle_areas = np.linalg.norm(cross, axis=1) / 2.0
    signed_volume = float(
        np.einsum("ij,ij->", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])) / 6.0
    )
    total_euler = int(vertex_count - edge_count + face_count)
    closed_oriented = (
        boundary_count == 0
        and nonmanifold_count == 0
        and orientation_mismatch_count == 0
        and degenerate_count == 0
    )

    return {
        "weld_tolerance_mm": float(tolerance_mm),
        "vertices": vertex_count,
        "edges": edge_count,
        "faces": int(face_count),
        "euler_characteristic_total_boundary": total_euler,
        "boundary_edges": boundary_count,
        "nonmanifold_edges": nonmanifold_count,
        "orientation_mismatch_edges": orientation_mismatch_count,
        "degenerate_faces_after_weld": degenerate_count,
        "surface_connected_components": int(component_count),
        "components": components,
        "bounds_min_mm": bounds_min.tolist(),
        "bounds_max_mm": bounds_max.tolist(),
        "signed_mesh_volume_mm3": signed_volume,
        "minimum_triangle_area_mm2": float(np.min(triangle_areas)),
        "closed_oriented_2manifold_screen": bool(closed_oriented),
    }


def _topology_signature(record: dict) -> tuple:
    """Return the discrete mesh signature used by the tolerance-stability check."""
    return (
        record["vertices"],
        record["edges"],
        record["faces"],
        record["euler_characteristic_total_boundary"],
        record["surface_connected_components"],
        tuple(
            (
                component["euler_characteristic"],
                component["genus_if_closed_orientable"],
            )
            for component in record["components"]
        ),
        record["boundary_edges"],
        record["nonmanifold_edges"],
        record["orientation_mismatch_edges"],
        record["degenerate_faces_after_weld"],
    )


def audit_stl(
    path: str | Path,
    tolerances_mm: Iterable[float] = DEFAULT_WELD_TOLERANCES_MM,
) -> dict:
    """Read and audit a binary STL over a weld-tolerance sweep."""
    file_path = Path(path)
    tolerances = tuple(float(value) for value in tolerances_mm)
    if not tolerances:
        raise ValueError("at least one weld tolerance is required")
    if any(not np.isfinite(value) or value <= 0 for value in tolerances):
        raise ValueError("all weld tolerances must be finite and positive")

    triangles, face_count = read_binary_stl(file_path)
    results = [analyze_triangles(triangles, tolerance) for tolerance in tolerances]
    signatures = [_topology_signature(row) for row in results]

    return {
        "file": file_path.name,
        "path": str(file_path),
        "bytes": file_path.stat().st_size,
        "sha256": sha256_file(file_path),
        "triangle_count": face_count,
        "tolerance_sweep": results,
        "topology_signature_stable_across_tolerance_sweep": all(
            signature == signatures[0] for signature in signatures[1:]
        ),
        "interpretation_limits": [
            "Reported invariants belong to the finite triangulated boundary surface.",
            "They are not direct volumetric Betti numbers of the solid and void phases.",
            "Genus is only reported for a closed, connected, orientable surface component.",
            "A valid mesh topology does not establish detector observability.",
        ],
    }
