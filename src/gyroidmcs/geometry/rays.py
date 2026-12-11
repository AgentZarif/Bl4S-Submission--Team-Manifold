"""Optional VTK-backed straight-ray tracing through closed STL surfaces."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt

from gyroidmcs.geometry.stl import sha256_file


class OddIntersectionError(RuntimeError):
    """Raised when deduplicated surface crossings cannot be paired."""


@dataclass(frozen=True)
class RayPath:
    """Material chord intervals and their total geometric path length."""

    intersections_mm: npt.NDArray[np.float64]
    chords_mm: npt.NDArray[np.float64]
    chord_lengths_mm: npt.NDArray[np.float64]
    total_path_mm: float

    @property
    def chord_count(self) -> int:
        """Number of disjoint material intervals traversed by the ray."""
        return int(self.chord_lengths_mm.size)


def pair_surface_intersections(
    intersection_points_mm: npt.ArrayLike,
    start_mm: npt.ArrayLike,
    end_mm: npt.ArrayLike,
    dedup_tolerance_mm: float = 1.0e-6,
) -> RayPath:
    """Sort, deduplicate and pair surface crossings along one finite ray segment.

    Duplicate triangle-edge hits are merged when their Euclidean separation is
    at most the stated tolerance. An odd number of remaining intersections
    raises OddIntersectionError; it is never converted to a missing or zero
    path silently.
    """
    points = np.asarray(intersection_points_mm, dtype=float)
    start = np.asarray(start_mm, dtype=float)
    end = np.asarray(end_mm, dtype=float)
    if start.shape != (3,) or end.shape != (3,):
        raise ValueError("start_mm and end_mm must each have shape (3,)")
    if points.size == 0:
        points = np.empty((0, 3), dtype=float)
    if points.ndim != 2 or points.shape[1] != 3:
        raise ValueError("intersection_points_mm must have shape (n, 3)")
    if not np.isfinite(points).all() or not np.isfinite(start).all() or not np.isfinite(end).all():
        raise ValueError("ray coordinates and intersection points must be finite")
    if not np.isfinite(dedup_tolerance_mm) or dedup_tolerance_mm <= 0:
        raise ValueError("dedup_tolerance_mm must be finite and positive")

    segment = end - start
    segment_length = float(np.linalg.norm(segment))
    if segment_length <= 0:
        raise ValueError("ray segment must have positive length")
    direction = segment / segment_length

    if len(points) == 0:
        empty_chords = np.empty((0, 2, 3), dtype=float)
        empty_lengths = np.empty((0,), dtype=float)
        return RayPath(
            intersections_mm=np.empty((0, 3), dtype=float),
            chords_mm=empty_chords,
            chord_lengths_mm=empty_lengths,
            total_path_mm=0.0,
        )

    parameters = (points - start[None, :]) @ direction
    points = points[np.argsort(parameters, kind="mergesort")]

    unique = [points[0]]
    for point in points[1:]:
        if np.linalg.norm(point - unique[-1]) > dedup_tolerance_mm:
            unique.append(point)

    if len(unique) % 2:
        raise OddIntersectionError(
            "odd number of unique surface intersections "
            f"({len(unique)}) after deduplication at {dedup_tolerance_mm:g} mm"
        )

    intersections = np.asarray(unique, dtype=float).reshape((-1, 3))
    chords = intersections.reshape((-1, 2, 3))
    chord_lengths = np.linalg.norm(chords[:, 1, :] - chords[:, 0, :], axis=1)
    if np.any(chord_lengths <= 0) or not np.isfinite(chord_lengths).all():
        raise RuntimeError("paired intersections produced a non-positive or non-finite chord")

    return RayPath(
        intersections_mm=intersections,
        chords_mm=chords,
        chord_lengths_mm=chord_lengths,
        total_path_mm=float(np.sum(chord_lengths)),
    )


class STLRayTracer:
    """Reusable static-cell locator for a binary STL surface.

    VTK is imported lazily. The core GyroidMCS package therefore remains
    installable without VTK. The STL is transformed as

        output = rotation @ (input - centre_mm) + translation_mm

    which permits a sample to be centred and tilted without modifying its
    original mesh file.
    """

    def __init__(
        self,
        locator,
        keepalive,
        source_path: Path,
        source_sha256: str,
        rotation: npt.NDArray[np.float64],
        centre_mm: npt.NDArray[np.float64],
        translation_mm: npt.NDArray[np.float64],
    ) -> None:
        self._locator = locator
        self._keepalive = keepalive
        self.source_path = source_path
        self.source_sha256 = source_sha256
        self.rotation = rotation
        self.centre_mm = centre_mm
        self.translation_mm = translation_mm

    @classmethod
    def from_stl(
        cls,
        path: str | Path,
        *,
        centre_mm: npt.ArrayLike = (0.0, 0.0, 8.0),
        translation_mm: npt.ArrayLike = (0.0, 0.0, 0.0),
        rotation: npt.ArrayLike | None = None,
    ) -> "STLRayTracer":
        """Load a binary STL and build a VTK static-cell locator."""
        try:
            import vtk
        except ImportError as exc:
            raise RuntimeError(
                "VTK is required for STL ray tracing; install gyroidmcs[ray-tracing]"
            ) from exc

        source_path = Path(path)
        centre = np.asarray(centre_mm, dtype=float)
        translation = np.asarray(translation_mm, dtype=float)
        rotation_matrix = np.eye(3) if rotation is None else np.asarray(rotation, dtype=float)
        if centre.shape != (3,) or translation.shape != (3,):
            raise ValueError("centre_mm and translation_mm must each have shape (3,)")
        if rotation_matrix.shape != (3, 3):
            raise ValueError("rotation must have shape (3, 3)")
        if not np.isfinite(centre).all() or not np.isfinite(translation).all():
            raise ValueError("centre and translation must be finite")
        if not np.isfinite(rotation_matrix).all():
            raise ValueError("rotation must be finite")
        if not np.allclose(rotation_matrix.T @ rotation_matrix, np.eye(3), atol=1.0e-8):
            raise ValueError("rotation matrix must be orthogonal")
        if not np.isclose(np.linalg.det(rotation_matrix), 1.0, atol=1.0e-8):
            raise ValueError("rotation matrix must be a proper rotation with determinant +1")

        reader = vtk.vtkSTLReader()
        reader.SetFileName(str(source_path))
        reader.Update()
        source = reader.GetOutput()
        if source.GetNumberOfCells() <= 0:
            raise ValueError(f"{source_path}: VTK read no STL facets")

        vtk_matrix = vtk.vtkMatrix4x4()
        vtk_matrix.Identity()
        offset = translation - rotation_matrix @ centre
        for i in range(3):
            for j in range(3):
                vtk_matrix.SetElement(i, j, float(rotation_matrix[i, j]))
            vtk_matrix.SetElement(i, 3, float(offset[i]))

        transform = vtk.vtkTransform()
        transform.SetMatrix(vtk_matrix)
        transform_filter = vtk.vtkTransformFilter()
        transform_filter.SetTransform(transform)
        transform_filter.SetInputData(source)
        transform_filter.Update()
        transformed = transform_filter.GetOutput()

        locator = vtk.vtkStaticCellLocator()
        locator.SetDataSet(transformed)
        locator.BuildLocator()

        return cls(
            locator=locator,
            keepalive=transformed,
            source_path=source_path,
            source_sha256=sha256_file(source_path),
            rotation=rotation_matrix.copy(),
            centre_mm=centre.copy(),
            translation_mm=translation.copy(),
        )

    def trace_segment(
        self,
        start_mm: npt.ArrayLike,
        end_mm: npt.ArrayLike,
        *,
        locator_tolerance_mm: float = 1.0e-9,
        dedup_tolerance_mm: float = 1.0e-6,
    ) -> RayPath:
        """Trace one finite line segment through the loaded surface."""
        try:
            import vtk
        except ImportError as exc:
            raise RuntimeError(
                "VTK is required for STL ray tracing; install gyroidmcs[ray-tracing]"
            ) from exc

        start = np.asarray(start_mm, dtype=float)
        end = np.asarray(end_mm, dtype=float)
        if start.shape != (3,) or end.shape != (3,):
            raise ValueError("start_mm and end_mm must each have shape (3,)")
        if not np.isfinite(start).all() or not np.isfinite(end).all():
            raise ValueError("ray endpoints must be finite")
        if not np.isfinite(locator_tolerance_mm) or locator_tolerance_mm < 0:
            raise ValueError("locator_tolerance_mm must be finite and non-negative")

        points = vtk.vtkPoints()
        cell_ids = vtk.vtkIdList()
        self._locator.IntersectWithLine(
            start.tolist(),
            end.tolist(),
            float(locator_tolerance_mm),
            points,
            cell_ids,
        )
        raw = np.asarray(
            [points.GetPoint(index) for index in range(points.GetNumberOfPoints())],
            dtype=float,
        ).reshape((-1, 3))
        return pair_surface_intersections(raw, start, end, dedup_tolerance_mm)
