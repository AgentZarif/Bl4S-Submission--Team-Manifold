#!/usr/bin/env python3
"""Regenerate the deterministic, non-physical hit-only example dataset."""

from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path

PLANE_Z_MM = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)
HEADER = (
    "event",
    "plane",
    "x_mm",
    "y_mm",
    "truth_tx_mrad",
    "truth_ty_mrad",
    "target_path_mm",
)
CELL_X_MM = (-3.0, -1.0, 1.0, 3.0)
CELL_Y_MM = (-1.5, -1.5, 1.5, 1.5)


def _f(value: float) -> str:
    return f"{value:.9f}"


def write_run(path: Path, *, tag: str, beam_seed: int, kick_mrad: float) -> str:
    """Write 48 analytic six-plane tracks and return the file SHA-256."""
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADER, lineterminator="\n")
        writer.writeheader()
        for event in range(48):
            cell = event % 4
            x0 = CELL_X_MM[cell] + (((event * 7 + beam_seed) % 9) - 4) * 0.02
            y0 = CELL_Y_MM[cell] + (((event * 5 + beam_seed) % 9) - 4) * 0.02
            tx_up = ((event % 5) - 2) * 0.0002
            ty_up = ((event % 3) - 1) * 0.00015
            delta_tx = kick_mrad + (((event * 11 + beam_seed) % 7) - 3) * 0.02
            delta_ty = -0.42 * kick_mrad + (((event * 13 + beam_seed) % 7) - 3) * 0.012
            dx_exit = ((event % 4) - 1.5) * 0.008 + (beam_seed % 10) * 0.0001
            dy_exit = ((event % 3) - 1) * 0.005 + (beam_seed % 10) * 0.00007
            tx_down = tx_up + delta_tx / 1000.0
            ty_down = ty_up + delta_ty / 1000.0

            for plane, z_mm in enumerate(PLANE_Z_MM):
                if plane < 3:
                    x_mm = x0 + tx_up * z_mm
                    y_mm = y0 + ty_up * z_mm
                else:
                    x_mm = x0 + dx_exit + tx_down * (z_mm - 8.0)
                    y_mm = y0 + dy_exit + ty_down * (z_mm - 8.0)
                writer.writerow(
                    {
                        "event": f"{tag}_{event:03d}",
                        "plane": plane,
                        "x_mm": _f(x_mm),
                        "y_mm": _f(y_mm),
                        "truth_tx_mrad": _f(delta_tx),
                        "truth_ty_mrad": _f(delta_ty),
                        "target_path_mm": "not_used_by_reconstruction",
                    }
                )
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-directory",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="directory in which the four CSV files are written",
    )
    args = parser.parse_args()
    args.output_directory.mkdir(parents=True, exist_ok=True)

    rows = (
        ("seed_01_target.csv", "s01t", 4101, 0.34),
        ("seed_01_empty.csv", "s01e", 4101, 0.06),
        ("seed_02_target.csv", "s02t", 4102, 0.37),
        ("seed_02_empty.csv", "s02e", 4102, 0.07),
    )
    for filename, tag, beam_seed, kick in rows:
        path = args.output_directory / filename
        print(f"{filename}  sha256={write_run(path, tag=tag, beam_seed=beam_seed, kick_mrad=kick)}")
    print("Evidence layer: synthetic. This is a software example, not a transport simulation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
