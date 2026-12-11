"""Binary STL input helpers with strict file-integrity checks."""

from __future__ import annotations

import hashlib
import struct
from pathlib import Path

import numpy as np
import numpy.typing as npt

_STL_TRIANGLE_DTYPE = np.dtype(
    [
        ("normal", "<f4", (3,)),
        ("v1", "<f4", (3,)),
        ("v2", "<f4", (3,)),
        ("v3", "<f4", (3,)),
        ("attribute", "<u2"),
    ]
)


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    """Return the SHA-256 digest of a file without loading it all into memory."""
    file_path = Path(path)
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_binary_stl(path: str | Path) -> tuple[npt.NDArray[np.float64], int]:
    """Read a binary STL and return triangles with shape (n, 3, 3).

    The file size must exactly match the binary STL header's triangle count.
    ASCII STL and malformed/truncated binary files are rejected explicitly.
    """
    file_path = Path(path)
    size = file_path.stat().st_size
    if size < 84:
        raise ValueError(f"{file_path}: shorter than an 80-byte header and triangle count")

    with file_path.open("rb") as handle:
        handle.seek(80)
        count_raw = handle.read(4)

    if len(count_raw) != 4:
        raise ValueError(f"{file_path}: missing binary STL triangle count")

    triangle_count = struct.unpack("<I", count_raw)[0]
    expected_size = 84 + 50 * triangle_count
    if triangle_count <= 0 or size != expected_size:
        raise ValueError(
            f"{file_path}: binary STL size/count mismatch "
            f"(size={size}, triangles={triangle_count}, expected={expected_size})"
        )

    mesh = np.memmap(
        file_path,
        dtype=_STL_TRIANGLE_DTYPE,
        mode="r",
        offset=84,
        shape=(triangle_count,),
    )
    triangles = np.empty((triangle_count, 3, 3), dtype=np.float64)
    triangles[:, 0, :] = mesh["v1"]
    triangles[:, 1, :] = mesh["v2"]
    triangles[:, 2, :] = mesh["v3"]
    return triangles, int(triangle_count)
