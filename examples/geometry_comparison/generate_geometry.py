#!/usr/bin/env python3
"""Generate two deterministic closed binary-STL box meshes using only stdlib."""

from __future__ import annotations

import argparse
import hashlib
import math
import struct
from pathlib import Path


def _box_triangles(z_min: float, z_max: float):
    vertices = (
        (-1.0, -1.0, z_min),
        (1.0, -1.0, z_min),
        (1.0, 1.0, z_min),
        (-1.0, 1.0, z_min),
        (-1.0, -1.0, z_max),
        (1.0, -1.0, z_max),
        (1.0, 1.0, z_max),
        (-1.0, 1.0, z_max),
    )
    faces = (
        (0, 2, 1), (0, 3, 2),  # -z
        (4, 5, 6), (4, 6, 7),  # +z
        (1, 2, 6), (1, 6, 5),  # +x
        (0, 4, 7), (0, 7, 3),  # -x
        (3, 7, 6), (3, 6, 2),  # +y
        (0, 1, 5), (0, 5, 4),  # -y
    )
    return vertices, faces


def write_binary_box(path: Path, *, z_min_mm: float, z_max_mm: float) -> str:
    """Write a 2 mm by 2 mm by (z_max-z_min) mm closed box."""
    if not z_min_mm < z_max_mm:
        raise ValueError("z_min_mm must be smaller than z_max_mm")
    vertices, faces = _box_triangles(z_min_mm, z_max_mm)
    payload = bytearray(b"GyroidMCS analytic box; not a physical sample".ljust(80, b"\0"))
    payload.extend(struct.pack("<I", len(faces)))
    for face in faces:
        a, b, c = (vertices[index] for index in face)
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        norm = math.sqrt(sum(value * value for value in normal))
        if norm == 0.0:
            raise ValueError("degenerate triangle in analytic box")
        normal = tuple(value / norm for value in normal)
        values = (*normal, *a, *b, *c)
        payload.extend(struct.pack("<12fH", *values, 0))
    path.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-directory",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="directory in which the two STL files are written",
    )
    args = parser.parse_args()
    args.output_directory.mkdir(parents=True, exist_ok=True)
    outputs = (
        ("thin_box.stl", -1.0, 1.0),
        ("thick_box.stl", -1.5, 1.5),
    )
    for filename, z_min, z_max in outputs:
        digest = write_binary_box(
            args.output_directory / filename,
            z_min_mm=z_min,
            z_max_mm=z_max,
        )
        print(f"{filename}  sha256={digest}")
    print("Both meshes are analytic CAD boxes; no material physics is represented.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
