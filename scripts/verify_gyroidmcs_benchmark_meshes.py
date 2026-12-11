#!/usr/bin/env python3
"""Reproduce the four finite-STL boundary genus results with the GyroidMCS API."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from gyroidmcs.geometry.topology import audit_stl

BENCHMARK_GEOMETRIES = {
    "network4": ("network_4mm_submission_centered.stl", 294352, 245),
    "network8": ("network_8mm_submission_centered.stl", 161960, 27),
    "sheet4": ("sheet_4mm_submission_centered.stl", 485724, 490),
    "sheet8": ("sheet_8mm_submission_centered.stl", 250724, 54),
}


def verify_benchmark_meshes(geometry_dir: Path, output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, (filename, expected_faces, expected_genus) in BENCHMARK_GEOMETRIES.items():
        source = geometry_dir / filename
        report = audit_stl(source)
        first = report["tolerance_sweep"][0]

        if report["triangle_count"] != expected_faces:
            raise AssertionError(
                f"{name}: triangle count {report['triangle_count']} != {expected_faces}"
            )
        if not report["topology_signature_stable_across_tolerance_sweep"]:
            raise AssertionError(f"{name}: boundary topology changed across weld tolerances")
        if first["surface_connected_components"] != 1:
            raise AssertionError(f"{name}: expected one boundary component")
        if not first["closed_oriented_2manifold_screen"]:
            raise AssertionError(f"{name}: closed/oriented 2-manifold screen failed")
        if first["boundary_edges"] or first["nonmanifold_edges"]:
            raise AssertionError(f"{name}: boundary or non-manifold edges found")
        if first["orientation_mismatch_edges"] or first["degenerate_faces_after_weld"]:
            raise AssertionError(f"{name}: orientation mismatch or degenerate face found")

        genera = [
            component["genus_if_closed_orientable"]
            for component in first["components"]
        ]
        if genera != [expected_genus]:
            raise AssertionError(f"{name}: genus {genera} != [{expected_genus}]")

        output_path = output_dir / f"{name}_topology_audit.json"
        output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        results[name] = {
            "file": filename,
            "sha256": report["sha256"],
            "triangles": report["triangle_count"],
            "euler_characteristic": first["euler_characteristic_total_boundary"],
            "boundary_genus": genera[0],
            "tolerance_sweep_stable": report[
                "topology_signature_stable_across_tolerance_sweep"
            ],
            "report": str(output_path),
        }
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    result = verify_benchmark_meshes(args.geometry_dir, args.output_dir)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
