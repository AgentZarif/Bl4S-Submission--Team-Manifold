#!/usr/bin/env python3
"""Translate a four-STL gyroid set in x/y without modifying source meshes."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

GEOMETRIES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def translate_set(input_dir: Path, output_dir: Path, dx: float, dy: float) -> dict:
    if not all(map(lambda v: abs(v) < float("inf"), (dx, dy))):
        raise ValueError("Offsets must be finite")
    try:
        import vtk
    except ImportError as exc:
        raise RuntimeError("VTK is required to translate STL meshes") from exc

    output_dir.mkdir(parents=True, exist_ok=True)
    entries = {}
    for geometry, filename in GEOMETRIES.items():
        source_path = input_dir / filename
        if not source_path.is_file():
            raise FileNotFoundError(source_path)
        reader = vtk.vtkSTLReader()
        reader.SetFileName(str(source_path))
        reader.Update()
        source = reader.GetOutput()
        if source.GetNumberOfCells() <= 0:
            raise ValueError(f"No facets loaded from {source_path}")

        transform = vtk.vtkTransform()
        transform.Translate(float(dx), float(dy), 0.0)
        filt = vtk.vtkTransformPolyDataFilter()
        filt.SetTransform(transform)
        filt.SetInputData(source)
        filt.Update()

        target_path = output_dir / filename
        writer = vtk.vtkSTLWriter()
        writer.SetFileName(str(target_path))
        writer.SetFileTypeToBinary()
        writer.SetInputData(filt.GetOutput())
        if writer.Write() != 1 or not target_path.is_file():
            raise RuntimeError(f"Failed to write translated mesh {target_path}")

        bounds = filt.GetOutput().GetBounds()
        entries[geometry] = {
            "source_file": str(source_path),
            "source_sha256": sha256(source_path),
            "translated_file": str(target_path),
            "translated_sha256": sha256(target_path),
            "translation_mm": {"x": float(dx), "y": float(dy), "z": 0.0},
            "bounds_mm": {
                "x": [float(bounds[0]), float(bounds[1])],
                "y": [float(bounds[2]), float(bounds[3])],
                "z": [float(bounds[4]), float(bounds[5])],
            },
            "facets": int(filt.GetOutput().GetNumberOfCells()),
        }

    report = {
        "schema_version": 1,
        "operation": "rigid x/y STL translation",
        "source_meshes_modified": False,
        "offset_mm": {"x": float(dx), "y": float(dy), "z": 0.0},
        "geometries": entries,
    }
    manifest = output_dir / "translation_manifest.json"
    manifest.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--offset-x-mm", type=float, default=0.0)
    parser.add_argument("--offset-y-mm", type=float, default=0.0)
    args = parser.parse_args()
    result = translate_set(args.input_dir, args.output_dir,
                           args.offset_x_mm, args.offset_y_mm)
    print(json.dumps({
        "output_dir": str(args.output_dir),
        "offset_mm": result["offset_mm"],
        "source_meshes_modified": False,
        "translated_meshes": len(result["geometries"]),
    }, indent=2))


if __name__ == "__main__":
    main()
