#!/usr/bin/env python3
"""Topology audit of the four submitted binary STL boundary meshes.

This is a CAD-only audit. It does not run Geant4, alter an STL, or classify
detector data. Binary STL triangle vertices are welded over a tolerance sweep;
the resulting closed 2-manifold surface components are summarized by Euler
characteristic and genus. A genus is reported only for a closed, orientable,
connected surface component.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

GEOMETRIES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}
TOLERANCES_MM = (1.0e-7, 1.0e-6, 1.0e-5, 1.0e-4)
STL_DTYPE = np.dtype([
    ("normal", "<f4", (3,)),
    ("v1", "<f4", (3,)),
    ("v2", "<f4", (3,)),
    ("v3", "<f4", (3,)),
    ("attribute", "<u2"),
])


def read_binary_stl(path: Path) -> tuple[np.ndarray, int]:
    size = path.stat().st_size
    if size < 84:
        raise ValueError(f"{path}: shorter than binary STL header")
    with path.open("rb") as handle:
        handle.seek(80)
        count_raw = handle.read(4)
    if len(count_raw) != 4:
        raise ValueError(f"{path}: missing binary STL triangle count")
    count = struct.unpack("<I", count_raw)[0]
    if count <= 0 or size != 84 + 50 * count:
        raise ValueError(f"{path}: binary STL size/count mismatch")
    mesh = np.memmap(path, dtype=STL_DTYPE, mode="r", offset=84, shape=(count,))
    triangles = np.empty((count, 3, 3), dtype=np.float64)
    triangles[:, 0, :] = mesh["v1"]
    triangles[:, 1, :] = mesh["v2"]
    triangles[:, 2, :] = mesh["v3"]
    return triangles, count


def analyze_triangles(triangles: np.ndarray, tolerance_mm: float) -> dict:
    tri = np.asarray(triangles, dtype=np.float64)
    if tri.ndim != 3 or tri.shape[1:] != (3, 3) or len(tri) == 0:
        raise ValueError("triangles must have shape (n, 3, 3)")
    if not np.isfinite(tri).all() or not np.isfinite(tolerance_mm) or tolerance_mm <= 0:
        raise ValueError("coordinates and positive tolerance must be finite")

    count = len(tri)
    raw_vertices = tri.reshape((-1, 3))
    bounds_min = raw_vertices.min(axis=0)
    bounds_max = raw_vertices.max(axis=0)

    # Welding is explicitly tolerance-dependent; all invariants are recomputed
    # independently at each tolerance rather than silently reusing one mesh.
    keys = np.rint(raw_vertices / tolerance_mm).astype(np.int64)
    unique_keys, inverse = np.unique(keys, axis=0, return_inverse=True)
    faces = inverse.reshape((-1, 3)).astype(np.int64, copy=False)
    n_vertices = len(unique_keys)

    degenerate_after_weld = int(np.count_nonzero(
        (faces[:, 0] == faces[:, 1])
        | (faces[:, 1] == faces[:, 2])
        | (faces[:, 2] == faces[:, 0])
    ))

    # Three directed edges per oriented triangle.
    directed = np.concatenate((
        faces[:, [0, 1]],
        faces[:, [1, 2]],
        faces[:, [2, 0]],
    ), axis=0)
    signs = np.where(directed[:, 0] < directed[:, 1], 1, -1).astype(np.int8)
    edges = np.sort(directed, axis=1)
    unique_edges, edge_inverse, edge_counts = np.unique(
        edges, axis=0, return_inverse=True, return_counts=True
    )
    n_edges = len(unique_edges)
    boundary_edges = int(np.count_nonzero(edge_counts == 1))
    nonmanifold_edges = int(np.count_nonzero(edge_counts > 2))
    orientation_sum = np.bincount(edge_inverse, weights=signs, minlength=n_edges)
    orientation_mismatch_edges = int(np.count_nonzero(
        (edge_counts == 2) & (orientation_sum != 0)
    ))

    # Connected components of the welded boundary surface.
    adjacency = coo_matrix(
        (
            np.ones(2 * n_edges, dtype=np.uint8),
            (
                np.concatenate((unique_edges[:, 0], unique_edges[:, 1])),
                np.concatenate((unique_edges[:, 1], unique_edges[:, 0])),
            ),
        ),
        shape=(n_vertices, n_vertices),
    ).tocsr()
    n_components, vertex_component = connected_components(
        adjacency, directed=False, return_labels=True
    )
    face_component = vertex_component[faces[:, 0]]
    edge_component = vertex_component[unique_edges[:, 0]]
    vertices_per_component = np.bincount(vertex_component, minlength=n_components)
    edges_per_component = np.bincount(edge_component, minlength=n_components)
    faces_per_component = np.bincount(face_component, minlength=n_components)

    components = []
    for component in range(n_components):
        v = int(vertices_per_component[component])
        e = int(edges_per_component[component])
        f = int(faces_per_component[component])
        chi = v - e + f
        closed_oriented = (
            boundary_edges == 0
            and nonmanifold_edges == 0
            and orientation_mismatch_edges == 0
        )
        genus = None
        genus_integral = None
        if closed_oriented and (2 - chi) >= 0 and (2 - chi) % 2 == 0:
            genus = (2 - chi) // 2
            genus_integral = True
        elif closed_oriented:
            genus_integral = False
        components.append({
            "component": component,
            "vertices": v,
            "edges": e,
            "faces": f,
            "euler_characteristic": chi,
            "genus_if_closed_orientable": genus,
            "genus_integrality_check": genus_integral,
        })

    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area2 = np.linalg.norm(cross, axis=1)
    signed_volume_mm3 = float(np.einsum(
        "ij,ij->", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])
    ) / 6.0)
    total_chi = int(n_vertices - n_edges + count)
    closed_oriented = (
        boundary_edges == 0
        and nonmanifold_edges == 0
        and orientation_mismatch_edges == 0
        and degenerate_after_weld == 0
    )
    return {
        "weld_tolerance_mm": float(tolerance_mm),
        "vertices": int(n_vertices),
        "edges": int(n_edges),
        "faces": int(count),
        "euler_characteristic_total_boundary": total_chi,
        "boundary_edges": boundary_edges,
        "nonmanifold_edges": nonmanifold_edges,
        "orientation_mismatch_edges": orientation_mismatch_edges,
        "degenerate_faces_after_weld": degenerate_after_weld,
        "surface_connected_components": int(n_components),
        "components": components,
        "bounds_min_mm": bounds_min.tolist(),
        "bounds_max_mm": bounds_max.tolist(),
        "signed_mesh_volume_mm3": signed_volume_mm3,
        "minimum_triangle_area_mm2": float(area2.min() / 2.0),
        "closed_oriented_2manifold_screen": bool(closed_oriented),
    }


def audit_file(path: Path, tolerances=TOLERANCES_MM) -> dict:
    triangles, triangle_count = read_binary_stl(path)
    results = [analyze_triangles(triangles, tol) for tol in tolerances]
    signatures = [
        (
            row["vertices"], row["edges"], row["faces"],
            row["euler_characteristic_total_boundary"],
            row["surface_connected_components"],
            tuple((c["euler_characteristic"], c["genus_if_closed_orientable"])
                  for c in row["components"]),
            row["boundary_edges"], row["nonmanifold_edges"],
            row["orientation_mismatch_edges"],
        )
        for row in results
    ]
    return {
        "file": path.name,
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "triangle_count": triangle_count,
        "tolerance_sweep": results,
        "topology_signature_stable_across_tolerance_sweep": all(
            signature == signatures[0] for signature in signatures[1:]
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--geometry-dir", type=Path, default=Path("geometry"))
    parser.add_argument("--output", type=Path, default=Path("results/topology/topology_audit.json"))
    args = parser.parse_args()

    result = {
        "schema_version": 1,
        "method": (
            "Binary-STL triangle-boundary topology: coordinate welding at four "
            "tolerances, edge incidence, orientability consistency, connected "
            "surface components, Euler characteristic and genus where defined."
        ),
        "interpretation_limits": [
            "These are invariants of the triangulated boundary surface, not direct voxelized Betti numbers of the solid and void phases.",
            "A closed orientable surface component has genus g=(2-chi)/2; genus is withheld unless edge closure and orientation screens pass.",
            "A stable mesh-boundary signature does not by itself show that a detector can infer topology.",
            "Finite sample boundaries can alter connectivity relative to an infinite periodic gyroid; this audit concerns the actual supplied finite STLs.",
        ],
        "geometries": {},
    }
    for name, filename in GEOMETRIES.items():
        path = args.geometry_dir / filename
        if not path.is_file():
            raise FileNotFoundError(path)
        result["geometries"][name] = audit_file(path)
    result["all_geometry_topology_signatures_stable"] = all(
        row["topology_signature_stable_across_tolerance_sweep"]
        for row in result["geometries"].values()
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "all_geometry_topology_signatures_stable":
            result["all_geometry_topology_signatures_stable"],
        "summary": {
            name: {
                "triangles": row["triangle_count"],
                "stable": row["topology_signature_stable_across_tolerance_sweep"],
                "surface_components": row["tolerance_sweep"][0]["surface_connected_components"],
                "euler": row["tolerance_sweep"][0]["euler_characteristic_total_boundary"],
                "genera": [
                    c["genus_if_closed_orientable"]
                    for c in row["tolerance_sweep"][0]["components"]
                ],
                "closed_oriented": row["tolerance_sweep"][0]["closed_oriented_2manifold_screen"],
            }
            for name, row in result["geometries"].items()
        },
    }, indent=2))


if __name__ == "__main__":
    main()
