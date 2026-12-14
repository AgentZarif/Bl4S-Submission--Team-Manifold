"""Optional VTK-backed straight-ray tracing through closed STL surfaces."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from gyroidmcs.geometry.stl import sha256_file

if TYPE_CHECKING:
    from gyroidmcs.beam.profiles import BeamSample


class OddIntersectionError(RuntimeError):
    """Raised when deduplicated surface crossings cannot be paired."""


@dataclass(frozen=True)
class BeamPathBatch:
    """Path results for a generated beam sample.

    Arrays preserve the original beam ordering. Rays excluded by an optional
    acceptance mask have NaN path length, chord count -1 and a None path entry.
    """

    path_lengths_mm: npt.NDArray[np.float64]
    chord_counts: npt.NDArray[np.int64]
    traced_mask: npt.NDArray[np.bool_]
    ray_paths: tuple[RayPath | None, ...]
    source_sha256: str

    @property
    def traced_count(self) -> int:
        """Number of rays actually sent to the geometry tracer."""
        return int(np.count_nonzero(self.traced_mask))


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


def _validate_tolerance(value, name: str, *, allow_zero: bool) -> float:
    if isinstance(value, (bool, np.bool_)) or not isinstance(
        value, (int, float, np.integer, np.floating)
    ):
        raise ValueError(f"{name} must be a finite number")
    tolerance = float(value)
    if not np.isfinite(tolerance):
        raise ValueError(f"{name} must be a finite number")
    if allow_zero and tolerance < 0:
        raise ValueError(f"{name} must be non-negative")
    if not allow_zero and tolerance <= 0:
        raise ValueError(f"{name} must be positive")
    return tolerance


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
    dedup_tolerance_mm = _validate_tolerance(
        dedup_tolerance_mm, "dedup_tolerance_mm", allow_zero=False
    )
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

    offsets = points - start[None, :]
    parameters = offsets @ direction
    projected_points = start[None, :] + parameters[:, None] * direction[None, :]
    line_residuals = np.linalg.norm(points - projected_points, axis=1)
    on_line = line_residuals <= dedup_tolerance_mm
    on_segment = (
        (parameters >= -dedup_tolerance_mm)
        & (parameters <= segment_length + dedup_tolerance_mm)
    )
    if not np.all(on_line):
        worst = float(np.max(line_residuals))
        raise ValueError(
            "intersection points must lie on the requested ray line "
            f"within {dedup_tolerance_mm:g} mm (worst residual {worst:g} mm)"
        )
    if not np.all(on_segment):
        raise ValueError(
            "intersection points must lie on the finite ray segment "
            f"within {dedup_tolerance_mm:g} mm"
        )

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

    def trace_beam(
        self,
        beam_sample: "BeamSample",
        *,
        accepted_only: bool = True,
        locator_tolerance_mm: float = 1.0e-9,
        dedup_tolerance_mm: float = 1.0e-6,
    ) -> BeamPathBatch:
        """Trace all or only ideal-tracker-accepted rays in a BeamSample.

        The BeamSample coordinates are interpreted at target_entry_z_mm.
        Rays are extrapolated linearly to target_exit_z_mm. This is a
        geometry-only straight-ray calculation: it does not model scattering,
        energy loss, detector efficiency or stochastic transport.
        """
        if not isinstance(accepted_only, bool):
            raise ValueError("accepted_only must be boolean")
        locator_tolerance = _validate_tolerance(
            locator_tolerance_mm, "locator_tolerance_mm", allow_zero=True
        )
        dedup_tolerance = _validate_tolerance(
            dedup_tolerance_mm, "dedup_tolerance_mm", allow_zero=False
        )

        x = np.asarray(beam_sample.x_entry_mm, dtype=float)
        y = np.asarray(beam_sample.y_entry_mm, dtype=float)
        tx = np.asarray(beam_sample.tx, dtype=float)
        ty = np.asarray(beam_sample.ty, dtype=float)
        acceptance = np.asarray(
            beam_sample.nominal_tracker_acceptance, dtype=bool
        )
        if not (x.ndim == y.ndim == tx.ndim == ty.ndim == acceptance.ndim == 1):
            raise ValueError("beam arrays must all be one-dimensional")
        if not (len(x) == len(y) == len(tx) == len(ty) == len(acceptance)):
            raise ValueError("beam arrays must have equal lengths")
        if not all(np.isfinite(array).all() for array in (x, y, tx, ty)):
            raise ValueError("beam coordinates and slopes must be finite")

        try:
            z_entry = float(beam_sample.configuration["target_entry_z_mm"])
            z_exit = float(beam_sample.configuration["target_exit_z_mm"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(
                "beam configuration must include target_entry_z_mm and target_exit_z_mm"
            ) from exc
        if not np.isfinite([z_entry, z_exit]).all() or z_exit <= z_entry:
            raise ValueError("beam target z planes must be finite and downstream ordered")

        traced_mask = acceptance.copy() if accepted_only else np.ones(len(x), dtype=bool)
        paths: list[RayPath | None] = [None] * len(x)
        path_lengths = np.full(len(x), np.nan, dtype=float)
        chord_counts = np.full(len(x), -1, dtype=np.int64)
        dz = z_exit - z_entry

        for index in np.flatnonzero(traced_mask):
            start = (x[index], y[index], z_entry)
            end = (
                x[index] + tx[index] * dz,
                y[index] + ty[index] * dz,
                z_exit,
            )
            try:
                result = self.trace_segment(
                    start,
                    end,
                    locator_tolerance_mm=locator_tolerance,
                    dedup_tolerance_mm=dedup_tolerance,
                )
            except OddIntersectionError as exc:
                raise OddIntersectionError(
                    f"beam ray {index}: {exc}"
                ) from exc
            paths[index] = result
            path_lengths[index] = result.total_path_mm
            chord_counts[index] = result.chord_count

        return BeamPathBatch(
            path_lengths_mm=path_lengths,
            chord_counts=chord_counts,
            traced_mask=traced_mask,
            ray_paths=tuple(paths),
            source_sha256=self.source_sha256,
        )


    def iter_trace_beam(
        self,
        beam_sample: "BeamSample",
        *,
        chunk_size: int = 10_000,
        accepted_only: bool = True,
        locator_tolerance_mm: float = 1.0e-9,
        dedup_tolerance_mm: float = 1.0e-6,
    ) -> Iterator[BeamPathBatch]:
        """Yield beam-tracing results in deterministic, input-ordered chunks.

        Unlike trace_beam, this iterator does not retain the full collection
        of per-ray RayPath objects. Each yielded BeamPathBatch contains at
        most chunk_size input rays, including untraced placeholders when
        tracker acceptance is enabled.

        The input BeamSample arrays are still held in memory. This method
        bounds additional path/result memory, not the memory used to generate
        or store the original beam sample. Consumers should process each
        yielded batch before requesting the next one.
        """
        if isinstance(chunk_size, (bool, np.bool_)) or not isinstance(
            chunk_size, (int, np.integer)
        ):
            raise ValueError("chunk_size must be a positive integer")
        if chunk_size <= 0:
            raise ValueError("chunk_size must be a positive integer")
        if not isinstance(accepted_only, bool):
            raise ValueError("accepted_only must be boolean")
        locator_tolerance = _validate_tolerance(
            locator_tolerance_mm, "locator_tolerance_mm", allow_zero=True
        )
        dedup_tolerance = _validate_tolerance(
            dedup_tolerance_mm, "dedup_tolerance_mm", allow_zero=False
        )

        x = np.asarray(beam_sample.x_entry_mm, dtype=float)
        y = np.asarray(beam_sample.y_entry_mm, dtype=float)
        tx = np.asarray(beam_sample.tx, dtype=float)
        ty = np.asarray(beam_sample.ty, dtype=float)
        acceptance = np.asarray(
            beam_sample.nominal_tracker_acceptance, dtype=bool
        )
        if not (x.ndim == y.ndim == tx.ndim == ty.ndim == acceptance.ndim == 1):
            raise ValueError("beam arrays must all be one-dimensional")
        if not (len(x) == len(y) == len(tx) == len(ty) == len(acceptance)):
            raise ValueError("beam arrays must have equal lengths")
        if not all(np.isfinite(array).all() for array in (x, y, tx, ty)):
            raise ValueError("beam coordinates and slopes must be finite")

        try:
            z_entry = float(beam_sample.configuration["target_entry_z_mm"])
            z_exit = float(beam_sample.configuration["target_exit_z_mm"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(
                "beam configuration must include target_entry_z_mm and target_exit_z_mm"
            ) from exc
        if not np.isfinite([z_entry, z_exit]).all() or z_exit <= z_entry:
            raise ValueError("beam target z planes must be finite and downstream ordered")

        dz = z_exit - z_entry
        n_rays = len(x)
        for batch_start in range(0, n_rays, int(chunk_size)):
            batch_stop = min(batch_start + int(chunk_size), n_rays)
            local_acceptance = acceptance[batch_start:batch_stop]
            traced_mask = (
                local_acceptance.copy()
                if accepted_only
                else np.ones(batch_stop - batch_start, dtype=bool)
            )
            path_lengths = np.full(batch_stop - batch_start, np.nan, dtype=float)
            chord_counts = np.full(batch_stop - batch_start, -1, dtype=np.int64)
            paths: list[RayPath | None] = [None] * (batch_stop - batch_start)

            for local_index in np.flatnonzero(traced_mask):
                global_index = batch_start + int(local_index)
                start = (x[global_index], y[global_index], z_entry)
                end = (
                    x[global_index] + tx[global_index] * dz,
                    y[global_index] + ty[global_index] * dz,
                    z_exit,
                )
                try:
                    result = self.trace_segment(
                        start,
                        end,
                        locator_tolerance_mm=locator_tolerance,
                        dedup_tolerance_mm=dedup_tolerance,
                    )
                except OddIntersectionError as exc:
                    raise OddIntersectionError(
                        f"beam ray {global_index}: {exc}"
                    ) from exc
                paths[int(local_index)] = result
                path_lengths[int(local_index)] = result.total_path_mm
                chord_counts[int(local_index)] = result.chord_count

            yield BeamPathBatch(
                path_lengths_mm=path_lengths,
                chord_counts=chord_counts,
                traced_mask=traced_mask,
                ray_paths=tuple(paths),
                source_sha256=self.source_sha256,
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
        locator_tolerance = _validate_tolerance(
            locator_tolerance_mm, "locator_tolerance_mm", allow_zero=True
        )
        dedup_tolerance = _validate_tolerance(
            dedup_tolerance_mm, "dedup_tolerance_mm", allow_zero=False
        )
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
        points = vtk.vtkPoints()
        cell_ids = vtk.vtkIdList()
        self._locator.IntersectWithLine(
            start.tolist(),
            end.tolist(),
            locator_tolerance,
            points,
            cell_ids,
        )
        raw = np.asarray(
            [points.GetPoint(index) for index in range(points.GetNumberOfPoints())],
            dtype=float,
        ).reshape((-1, 3))
        return pair_surface_intersections(raw, start, end, dedup_tolerance)
