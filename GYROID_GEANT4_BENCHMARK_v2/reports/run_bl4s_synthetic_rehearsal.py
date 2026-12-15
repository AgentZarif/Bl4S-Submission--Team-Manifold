#!/usr/bin/env python3
"""Generate and analyse a complete synthetic BL4S 5-block / 30-run rehearsal.

This creates hit-level CSVs for empty-pre, four position-balanced target runs,
and empty-post in each block. All analysis uses the actual GyroidMCS six-plane
hit-only reconstruction and the same blocked factorial implementation planned
for experimental data. Truth/path columns are included as deliberate decoys
and must never enter the reconstruction.

The evidence layer is always labelled SYNTHETIC. This script is not Geant4,
not a physical detector simulation, and not a beam measurement.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from generate_bl4s_balanced_run_schedule import generate_schedule  # noqa: E402
from gyroidmcs.detector.factorial import analyze_architecture_pitch_blocks  # noqa: E402
from gyroidmcs.detector.reconstruction import reconstruct_hit_only_csv  # noqa: E402


PLANE_Z_MM = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)
GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
HEADER = (
    "event",
    "plane",
    "x_mm",
    "y_mm",
    "truth_tx_mrad",
    "truth_ty_mrad",
    "target_path_mm",
)
TARGET_SIGMAS_MRAD = {
    "network4": (0.30, 0.24),
    "network8": (0.28, 0.22),
    "sheet4": (0.42, 0.33),
    "sheet8": (0.40, 0.32),
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write_hit_run(
    path: Path,
    *,
    rng: np.random.Generator,
    n_events: int,
    sigma_x_mrad: float,
    sigma_y_mrad: float,
    hit_resolution_um: float,
    run_id: str,
) -> dict[str, Any]:
    """Write six-plane hits from known incident/outgoing straight tracks."""
    if n_events < 50:
        raise ValueError("n_events must be at least 50 for a useful rehearsal")
    if sigma_x_mrad < 0 or sigma_y_mrad < 0:
        raise ValueError("angular widths must be non-negative")
    hit_sigma_mm = hit_resolution_um * 1.0e-3

    x0 = rng.normal(0.0, 1.8, n_events)
    y0 = rng.normal(0.0, 0.9, n_events)
    tx_in = rng.normal(0.0, 0.25e-3, n_events)
    ty_in = rng.normal(0.0, 0.20e-3, n_events)
    delta_tx = rng.normal(0.0, sigma_x_mrad * 1.0e-3, n_events)
    delta_ty = rng.normal(0.0, sigma_y_mrad * 1.0e-3, n_events)

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        import csv

        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(HEADER)
        for event in range(n_events):
            for plane, z_mm in enumerate(PLANE_Z_MM):
                if plane < 3:
                    x_mm = x0[event] + tx_in[event] * z_mm
                    y_mm = y0[event] + ty_in[event] * z_mm
                else:
                    x_mm = (
                        x0[event]
                        + tx_in[event] * 8.0
                        + (tx_in[event] + delta_tx[event]) * (z_mm - 8.0)
                    )
                    y_mm = (
                        y0[event]
                        + ty_in[event] * 8.0
                        + (ty_in[event] + delta_ty[event]) * (z_mm - 8.0)
                    )
                x_hit = x_mm + rng.normal(0.0, hit_sigma_mm)
                y_hit = y_mm + rng.normal(0.0, hit_sigma_mm)
                # Deliberate decoys: reconstruction is forbidden from using them.
                writer.writerow(
                    (
                        f"{run_id}-event-{event:06d}",
                        plane,
                        f"{x_hit:.12g}",
                        f"{y_hit:.12g}",
                        f"{1234.0 + delta_tx[event]:.9g}",
                        f"{-4321.0 + delta_ty[event]:.9g}",
                        "NOT_AN_OBSERVABLE",
                    )
                )

    return {
        "run_id": run_id,
        "path": str(path),
        "sha256": sha256_file(path),
        "role": "synthetic_hit_run",
        "generated_events": int(n_events),
        "expected_angular_width_x_mrad": float(sigma_x_mrad),
        "expected_angular_width_y_mrad": float(sigma_y_mrad),
        "hit_resolution_um_rms": float(hit_resolution_um),
        "columns_written": list(HEADER),
        "evidence_layer": "synthetic",
    }


def generate_rehearsal(
    output_directory: str | Path,
    *,
    n_events: int = 1000,
    n_blocks: int = 5,
    schedule_seed: int = 20261213,
    data_seed: int = 20261215,
    hit_resolution_um: float = 3.0,
) -> dict[str, Any]:
    """Create 30 synthetic acquisitions and analyse them through GyroidMCS."""
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    raw_directory = output / "raw"
    if raw_directory.exists() and any(raw_directory.iterdir()):
        raise FileExistsError(
            f"{raw_directory} is not empty; choose a fresh output directory"
        )
    raw_directory.mkdir(parents=True, exist_ok=True)

    schedule = generate_schedule(n_blocks=n_blocks, seed=schedule_seed)
    schedule_path = output / "balanced_run_schedule.json"
    schedule_path.write_text(
        json.dumps(schedule, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    rng = np.random.default_rng(data_seed)

    factorial_blocks: dict[str, dict[str, Any]] = {}
    run_records: list[dict[str, Any]] = []
    acquisition_order: list[dict[str, str]] = []

    def create_run(
        block_index: int,
        role: str,
        sample_id: str,
        sigma_x: float,
        sigma_y: float,
    ):
        run_id = f"block-{block_index:02d}-{role}-{sample_id}"
        path = raw_directory / f"{run_id}.csv"
        metadata = _write_hit_run(
            path,
            rng=rng,
            n_events=n_events,
            sigma_x_mrad=sigma_x,
            sigma_y_mrad=sigma_y,
            hit_resolution_um=hit_resolution_um,
            run_id=run_id,
        )
        tracks = reconstruct_hit_only_csv(
            path,
            plane_z_mm=PLANE_Z_MM,
            target_exit_z_mm=8.0,
            x_half_width_mm=8.0,
            y_half_width_mm=4.0,
            duplicate_policy="error",
        )
        metadata["reconstruction_audit"] = tracks.audit
        metadata["reconstructed_tracks"] = int(len(tracks.features))
        metadata["reconstruction_columns_used"] = tracks.audit["columns_used"]
        metadata["truth_and_cad_columns_used"] = tracks.audit[
            "truth_and_cad_columns_used"
        ]
        if len(tracks.features) < 2:
            raise RuntimeError(f"{run_id}: fewer than two accepted reconstructed tracks")
        run_records.append(metadata)
        acquisition_order.append(
            {
                "run_id": run_id,
                "block_id": f"block-{block_index:02d}",
                "role": role,
                "sample_id": sample_id,
            }
        )
        return tracks

    for block_number, row in enumerate(schedule["blocks"], start=1):
        block_id = row["block_id"]
        empty_pre_sigma_x = 0.075 + 0.002 * block_number
        empty_pre_sigma_y = 0.060 + 0.001 * block_number
        empty_post_sigma_x = empty_pre_sigma_x + 0.010
        empty_post_sigma_y = empty_pre_sigma_y + 0.008

        empty_pre = create_run(
            block_number,
            "empty-pre",
            "empty",
            empty_pre_sigma_x,
            empty_pre_sigma_y,
        )
        targets: dict[str, Any] = {}
        for position, geometry in enumerate(row["targets_in_order"], start=1):
            sigma_x, sigma_y = TARGET_SIGMAS_MRAD[geometry]
            targets[geometry] = create_run(
                block_number,
                f"target-{position}",
                geometry,
                sigma_x,
                sigma_y,
            )
        empty_post = create_run(
            block_number,
            "empty-post",
            "empty",
            empty_post_sigma_x,
            empty_post_sigma_y,
        )
        factorial_blocks[block_id] = {
            "empty_pre": empty_pre,
            "empty_post": empty_post,
            "targets": targets,
        }

    if len(run_records) != 6 * n_blocks:
        raise RuntimeError(
            f"Expected {6*n_blocks} acquisition files, created {len(run_records)}"
        )

    analysis = analyze_architecture_pitch_blocks(
        factorial_blocks,
        confidence_level=0.95,
    )
    csv_hashes = {
        record["path"]: record["sha256"]
        for record in run_records
    }
    report = {
        "schema": "bl4s-30-run-synthetic-hit-rehearsal-1.0",
        "evidence_layer": "synthetic",
        "not_a_beam_measurement": True,
        "purpose": (
            "Exercise the planned BL4S 5-block, 30-acquisition protocol with "
            "synthetic six-plane tracker hits and the production hit-only "
            "reconstruction/factorial-analysis implementation."
        ),
        "configuration": {
            "n_blocks": int(n_blocks),
            "acquisitions_per_block": 6,
            "total_acquisitions": int(len(run_records)),
            "events_per_acquisition": int(n_events),
            "schedule_seed": int(schedule_seed),
            "data_seed": int(data_seed),
            "plane_z_mm": list(PLANE_Z_MM),
            "target_exit_z_mm": 8.0,
            "analysis_window_mm": {"x_half_width": 8.0, "y_half_width": 4.0},
            "hit_resolution_um_rms": float(hit_resolution_um),
            "expected_target_angular_widths_mrad": TARGET_SIGMAS_MRAD,
            "target_order_per_block": {
                row["block_id"]: row["targets_in_order"]
                for row in schedule["blocks"]
            },
        },
        "schedule": schedule,
        "schedule_sha256": sha256_file(schedule_path),
        "acquisition_order": acquisition_order,
        "run_records": run_records,
        "raw_hit_csv_sha256": csv_hashes,
        "analysis": analysis,
        "quality_checks": {
            "exactly_six_runs_per_block": all(
                sum(item["block_id"] == block["block_id"] for item in acquisition_order)
                == 6
                for block in schedule["blocks"]
            ),
            "empty_pre_and_post_per_block": all(
                sum(
                    item["block_id"] == block["block_id"]
                    and item["role"] in {"empty-pre", "empty-post"}
                    for item in acquisition_order
                ) == 2
                for block in schedule["blocks"]
            ),
            "each_geometry_once_per_block": all(
                set(block["targets"]) == set(GEOMETRIES)
                for block in factorial_blocks.values()
            ),
            "only_hit_columns_used": all(
                record["reconstruction_columns_used"]
                == ["event", "plane", "x_mm", "y_mm"]
                for record in run_records
            ),
            "truth_and_cad_columns_excluded": all(
                record["truth_and_cad_columns_used"] is False
                for record in run_records
            ),
            "all_runs_have_at_least_two_reconstructed_tracks": all(
                record["reconstructed_tracks"] >= 2
                for record in run_records
            ),
        },
        "interpretation_limits": [
            "Every CSV is generated from a mathematical toy track model; no Geant4 transport, beamline or detector measurement is represented.",
            "The run-order schedule and production hit-only reconstruction/blocked factorial analysis are exercised, but the generated widths are deliberately synthetic.",
            "Student/coach must replace the toy CSVs with facility exports and confirm calibrated tracker z positions, resolution, efficiency and quality cuts before real analysis.",
            "The same empty-pre/post mean, W68 definitions and independent-block Student-t calculations are used as the planned analysis.",
            "Truth and target-path columns are deliberate decoys and are ignored by hit reconstruction.",
        ],
    }
    if not all(report["quality_checks"].values()):
        raise RuntimeError("Synthetic rehearsal failed one or more protocol quality checks")
    report_path = output / "synthetic_rehearsal_report.json"
    report_path.write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    report["report_path"] = str(report_path)
    report["report_sha256"] = sha256_file(report_path)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument("--events-per-run", type=int, default=1000)
    parser.add_argument("--blocks", type=int, default=5)
    parser.add_argument("--schedule-seed", type=int, default=20261213)
    parser.add_argument("--data-seed", type=int, default=20261215)
    parser.add_argument("--hit-resolution-um", type=float, default=3.0)
    args = parser.parse_args()
    if args.events_per_run < 50:
        parser.error("--events-per-run must be at least 50")
    report = generate_rehearsal(
        args.output_directory,
        n_events=args.events_per_run,
        n_blocks=args.blocks,
        schedule_seed=args.schedule_seed,
        data_seed=args.data_seed,
        hit_resolution_um=args.hit_resolution_um,
    )
    print(json.dumps({
        "evidence_layer": report["evidence_layer"],
        "total_acquisitions": report["configuration"]["total_acquisitions"],
        "events_per_run": report["configuration"]["events_per_acquisition"],
        "architecture_x_mrad": report["analysis"]["across_block_contrasts"]["architecture"]["x"],
        "architecture_y_mrad": report["analysis"]["across_block_contrasts"]["architecture"]["y"],
        "quality_checks": report["quality_checks"],
        "report_path": report["report_path"],
        "report_sha256": report["report_sha256"],
    }, indent=2))


if __name__ == "__main__":
    main()
