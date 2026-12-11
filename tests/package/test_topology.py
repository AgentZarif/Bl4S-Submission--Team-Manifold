from __future__ import annotations

import struct
from pathlib import Path

import numpy as np
import pytest

from gyroidmcs.geometry.stl import read_binary_stl
from gyroidmcs.geometry.topology import analyze_triangles, audit_stl


def tetrahedron_faces(offset=(0.0, 0.0, 0.0)):
    a = np.array([0.0, 0.0, 0.0]) + offset
    b = np.array([1.0, 0.0, 0.0]) + offset
    c = np.array([0.0, 1.0, 0.0]) + offset
    d = np.array([0.0, 0.0, 1.0]) + offset
    return np.array(
        [
            [a, c, b],
            [a, b, d],
            [a, d, c],
            [b, c, d],
        ],
        dtype=float,
    )


def write_binary_stl(path: Path, triangles: np.ndarray) -> None:
    with path.open("wb") as handle:
        handle.write(b"GyroidMCS synthetic test mesh".ljust(80, b"\0"))
        handle.write(struct.pack("<I", len(triangles)))
        for triangle in triangles:
            flat = np.asarray(triangle, dtype=np.float32).reshape(-1)
            record = [0.0, 0.0, 1.0, *flat.tolist(), 0]
            handle.write(struct.pack("<12fH", *record))


def test_tetrahedron_is_closed_oriented_sphere():
    result = analyze_triangles(tetrahedron_faces(), 1.0e-7)
    assert result["closed_oriented_2manifold_screen"] is True
    assert result["vertices"] == 4
    assert result["edges"] == 6
    assert result["faces"] == 4
    assert result["euler_characteristic_total_boundary"] == 2
    assert result["surface_connected_components"] == 1
    assert result["components"][0]["genus_if_closed_orientable"] == 0


def test_two_disjoint_tetrahedra_are_two_components():
    triangles = np.concatenate(
        [tetrahedron_faces(), tetrahedron_faces(offset=(3.0, 0.0, 0.0))]
    )
    result = analyze_triangles(triangles, 1.0e-7)
    assert result["closed_oriented_2manifold_screen"] is True
    assert result["surface_connected_components"] == 2
    assert result["euler_characteristic_total_boundary"] == 4
    assert [row["genus_if_closed_orientable"] for row in result["components"]] == [0, 0]


def test_reversed_face_is_flagged_as_orientation_mismatch():
    triangles = tetrahedron_faces()
    triangles[0] = triangles[0][::-1]
    result = analyze_triangles(triangles, 1.0e-7)
    assert result["orientation_mismatch_edges"] > 0
    assert result["closed_oriented_2manifold_screen"] is False
    assert result["components"][0]["genus_if_closed_orientable"] is None


def test_two_surfaces_are_not_merged_across_real_gap():
    triangles = np.concatenate(
        [tetrahedron_faces(), tetrahedron_faces(offset=(1.003, 0.0, 0.0))]
    )
    result = analyze_triangles(triangles, 1.0e-5)
    assert result["surface_connected_components"] == 2


def test_invalid_triangle_arrays_are_rejected():
    with pytest.raises(ValueError, match="shape"):
        analyze_triangles(np.zeros((2, 3)), 1.0e-6)
    with pytest.raises(ValueError, match="finite"):
        analyze_triangles(np.full((1, 3, 3), np.nan), 1.0e-6)
    with pytest.raises(ValueError, match="positive"):
        analyze_triangles(tetrahedron_faces(), 0.0)


def test_binary_stl_round_trip_and_audit(tmp_path):
    mesh_path = tmp_path / "tetra.stl"
    write_binary_stl(mesh_path, tetrahedron_faces())
    triangles, count = read_binary_stl(mesh_path)
    assert count == 4
    assert triangles.shape == (4, 3, 3)

    result = audit_stl(mesh_path, (1.0e-7, 1.0e-6))
    assert result["triangle_count"] == 4
    assert len(result["sha256"]) == 64
    assert result["topology_signature_stable_across_tolerance_sweep"] is True


def test_binary_stl_size_mismatch_is_rejected(tmp_path):
    mesh_path = tmp_path / "truncated.stl"
    mesh_path.write_bytes(b"x" * 100)
    with pytest.raises(ValueError, match="size/count mismatch"):
        read_binary_stl(mesh_path)
