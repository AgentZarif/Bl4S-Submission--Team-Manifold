"""Deterministic beam phase-space generation and idealized tracker acceptance."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

import numpy as np
import numpy.typing as npt


@dataclass(frozen=True)
class BeamConfig:
    """Beam and idealized six-plane tracker configuration.

    Lengths are millimetres, slopes are milliradians RMS, and z coordinates
    are millimetres. The acceptance calculation is a straight-line geometric
    screen, not a detector-efficiency or Geant4 response model.
    """

    n_rays: int = 10_000
    seed: int = 0
    profile: Literal["elsa_gaussian", "uniform_disk"] = "elsa_gaussian"
    sigma_x_mm: float = 4.0
    sigma_y_mm: float = 2.0
    disk_radius_mm: float = 10.0
    divergence_x_mrad: float | None = None
    divergence_y_mrad: float | None = None
    source_z_mm: float = -100.0
    target_entry_z_mm: float = -8.0
    target_exit_z_mm: float = 8.0
    tracker_z_mm: tuple[float, ...] = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)
    tracker_half_x_mm: float = 10.0
    tracker_half_y_mm: float | None = None

    def validate(self) -> None:
        if self.n_rays <= 0:
            raise ValueError("n_rays must be positive")
        if self.profile not in {"elsa_gaussian", "uniform_disk"}:
            raise ValueError("profile must be 'elsa_gaussian' or 'uniform_disk'")
        if self.profile == "elsa_gaussian" and (
            self.sigma_x_mm <= 0 or self.sigma_y_mm <= 0
        ):
            raise ValueError("Gaussian beam sigmas must be positive")
        if self.profile == "uniform_disk" and self.disk_radius_mm <= 0:
            raise ValueError("disk_radius_mm must be positive")
        if self.divergence_x_mrad is not None and self.divergence_x_mrad < 0:
            raise ValueError("divergence_x_mrad cannot be negative")
        if self.divergence_y_mrad is not None and self.divergence_y_mrad < 0:
            raise ValueError("divergence_y_mrad cannot be negative")
        if self.target_exit_z_mm <= self.target_entry_z_mm:
            raise ValueError("target exit must be downstream of target entry")
        if len(self.tracker_z_mm) != 6:
            raise ValueError("exactly six tracker z positions are required")
        if len(set(self.tracker_z_mm)) != 6:
            raise ValueError("tracker z positions must be unique")
        if self.tracker_half_x_mm <= 0:
            raise ValueError("tracker_half_x_mm must be positive")
        if self.tracker_half_y_mm is not None and self.tracker_half_y_mm <= 0:
            raise ValueError("tracker_half_y_mm must be positive")


@dataclass(frozen=True)
class BeamSample:
    """Sampled incident rays and idealized tracker acceptance."""

    x_entry_mm: npt.NDArray[np.float64]
    y_entry_mm: npt.NDArray[np.float64]
    tx: npt.NDArray[np.float64]
    ty: npt.NDArray[np.float64]
    nominal_tracker_acceptance: npt.NDArray[np.bool_]
    configuration: dict


def generate_beam(config: BeamConfig) -> BeamSample:
    """Generate a reproducible beam sample from an explicit configuration."""
    config.validate()
    divergence_x = (
        config.divergence_x_mrad
        if config.divergence_x_mrad is not None
        else (0.5 if config.profile == "elsa_gaussian" else 1.0)
    )
    divergence_y = (
        config.divergence_y_mrad
        if config.divergence_y_mrad is not None
        else (0.2 if config.profile == "elsa_gaussian" else 1.0)
    )
    tracker_half_y = (
        config.tracker_half_y_mm
        if config.tracker_half_y_mm is not None
        else (5.0 if config.profile == "elsa_gaussian" else 10.0)
    )

    rng = np.random.default_rng(config.seed)
    if config.profile == "elsa_gaussian":
        x_source = rng.normal(0.0, config.sigma_x_mm, config.n_rays)
        y_source = rng.normal(0.0, config.sigma_y_mm, config.n_rays)
    else:
        radius = config.disk_radius_mm * np.sqrt(rng.random(config.n_rays))
        phi = 2.0 * np.pi * rng.random(config.n_rays)
        x_source = radius * np.cos(phi)
        y_source = radius * np.sin(phi)

    tx = rng.normal(0.0, divergence_x * 1.0e-3, config.n_rays)
    ty = rng.normal(0.0, divergence_y * 1.0e-3, config.n_rays)

    dz_entry = config.target_entry_z_mm - config.source_z_mm
    x_entry = x_source + tx * dz_entry
    y_entry = y_source + ty * dz_entry

    tracker_z = np.asarray(config.tracker_z_mm, dtype=float)
    plane_dz = tracker_z - config.source_z_mm
    plane_x = x_source[:, None] + tx[:, None] * plane_dz[None, :]
    plane_y = y_source[:, None] + ty[:, None] * plane_dz[None, :]
    acceptance = (
        np.all(np.abs(plane_x) <= config.tracker_half_x_mm, axis=1)
        & np.all(np.abs(plane_y) <= tracker_half_y, axis=1)
    )

    configuration = asdict(config)
    configuration.update(
        {
            "divergence_x_mrad_rms": float(divergence_x),
            "divergence_y_mrad_rms": float(divergence_y),
            "tracker_active_size_x_mm": float(2.0 * config.tracker_half_x_mm),
            "tracker_active_size_y_mm": float(2.0 * tracker_half_y),
            "acceptance_definition": (
                "Unscattered straight-line path lies inside every tracker plane; "
                "not a full detector-efficiency model."
            ),
        }
    )
    return BeamSample(
        x_entry_mm=np.asarray(x_entry, dtype=float),
        y_entry_mm=np.asarray(y_entry, dtype=float),
        tx=np.asarray(tx, dtype=float),
        ty=np.asarray(ty, dtype=float),
        nominal_tracker_acceptance=np.asarray(acceptance, dtype=bool),
        configuration=configuration,
    )
