"""Command-line entry points for GyroidMCS."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from gyroidmcs import __version__
from gyroidmcs.design.budget import select_budgeted_views
from gyroidmcs.detector.observables import (
    COVARIANCE_METRICS,
    covariance_maps,
    subtract_empty_covariance_maps,
)
from gyroidmcs.detector.reconstruction import reconstruct_hit_only_csv
from gyroidmcs.geometry.topology import DEFAULT_WELD_TOLERANCES_MM, audit_stl
from gyroidmcs.reporting.provenance import (
    ProvenanceInput,
    build_provenance_record,
)


def _write_json(document: dict, output: Path | None) -> None:
    rendered = json.dumps(document, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if output is None:
        sys.stdout.write(rendered)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")
    print(f"Wrote {output}")


def _map_to_json(values: np.ndarray) -> list[list[float | None]]:
    return [
        [float(value) if np.isfinite(value) else None for value in row]
        for row in np.asarray(values, dtype=float)
    ]


def _covariance_maps_to_json(map_set) -> dict:
    maps = getattr(map_set, "maps", map_set)
    return {
        metric: _map_to_json(maps[metric])
        for metric in COVARIANCE_METRICS
    }


def _add_output_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="optional JSON output path; stdout is used when omitted",
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gyroidmcs",
        description="Reproducible geometry-aware multiple-scattering research tools.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser(
        "audit-stl",
        help="audit a binary STL boundary mesh over a weld-tolerance sweep",
    )
    audit.add_argument("stl", type=Path, help="path to a binary STL file")
    audit.add_argument(
        "--tolerances-mm",
        type=float,
        nargs="+",
        default=list(DEFAULT_WELD_TOLERANCES_MM),
        help="vertex-welding tolerances in millimetres",
    )
    _add_output_argument(audit)

    design = subparsers.add_parser(
        "select-budgeted-views",
        help="allocate a fixed total track budget across candidate views",
    )
    design.add_argument(
        "input",
        type=Path,
        help="JSON angle scan with orientations.train and orientations.held_out",
    )
    design.add_argument(
        "--candidate-views",
        type=int,
        default=2,
        help="number of candidate views per subset (default: 2)",
    )
    _add_output_argument(design)

    hits = subparsers.add_parser(
        "analyze-hits",
        help="reconstruct hit-only tracks and compute target-minus-empty covariance maps",
    )
    hits.add_argument("target_csv", type=Path, help="target-sample tracker hit CSV")
    hits.add_argument("--empty-csv", type=Path, required=True, help="matched empty/reference hit CSV")
    hits.add_argument(
        "--evidence-layer",
        choices=("simulation", "measurement"),
        required=True,
        help="declare whether the input hit files are simulated or measured",
    )
    hits.add_argument("--nx", type=int, default=16, help="number of x map cells")
    hits.add_argument("--ny", type=int, default=8, help="number of y map cells")
    hits.add_argument("--x-half-width-mm", type=float, default=8.0)
    hits.add_argument("--y-half-width-mm", type=float, default=4.0)
    hits.add_argument("--min-tracks-per-cell", type=int, default=10)
    hits.add_argument("--target-exit-z-mm", type=float, default=8.0)
    hits.add_argument("--target-offset-x-mm", type=float, default=0.0)
    hits.add_argument("--target-offset-y-mm", type=float, default=0.0)
    hits.add_argument(
        "--duplicate-policy",
        choices=("error", "first"),
        default="error",
        help="duplicate event/plane handling; strict error is the default",
    )
    _add_output_argument(hits)

    return parser


def _run_hit_analysis(args: argparse.Namespace) -> dict:
    reconstruction_config = {
        "target_exit_z_mm": args.target_exit_z_mm,
        "x_half_width_mm": args.x_half_width_mm,
        "y_half_width_mm": args.y_half_width_mm,
        "target_offset_x_mm": args.target_offset_x_mm,
        "target_offset_y_mm": args.target_offset_y_mm,
        "duplicate_policy": args.duplicate_policy,
    }
    target_tracks = reconstruct_hit_only_csv(
        args.target_csv,
        **reconstruction_config,
    )
    empty_tracks = reconstruct_hit_only_csv(
        args.empty_csv,
        **reconstruction_config,
    )
    map_config = {
        "x_half_width_mm": args.x_half_width_mm,
        "y_half_width_mm": args.y_half_width_mm,
        "nx": args.nx,
        "ny": args.ny,
        "min_tracks_per_cell": args.min_tracks_per_cell,
    }
    target_maps = covariance_maps(target_tracks, **map_config)
    empty_maps = covariance_maps(empty_tracks, **map_config)
    difference = subtract_empty_covariance_maps(
        target_maps,
        empty_maps,
        min_tracks_in_each_sample=args.min_tracks_per_cell,
    )

    provenance = build_provenance_record(
        analysis_name="hit-only-target-minus-empty-covariance",
        inputs={
            "target_hits": ProvenanceInput(
                args.target_csv,
                args.evidence_layer,
                "Target sample hit coordinates; hit-only reconstruction input.",
            ),
            "empty_hits": ProvenanceInput(
                args.empty_csv,
                args.evidence_layer,
                "Matched empty/reference hit coordinates; hit-only reconstruction input.",
            ),
        },
        configuration={
            "reconstruction": reconstruction_config,
            "covariance_map": map_config,
            "feature_columns": [
                "x0_mm",
                "y0_mm",
                "delta_x_exit_mm",
                "delta_y_exit_mm",
                "delta_theta_x_mrad",
                "delta_theta_y_mrad",
            ],
        },
        software_version=__version__,
        notes=(
            "Only event, plane, x_mm and y_mm were used for track reconstruction.",
            "Truth-angle and CAD-path columns, if present, were ignored.",
            "Covariance maps are target sample covariance minus matched empty sample covariance.",
            "This command does not run a classifier or establish material identification performance.",
        ),
    )

    return {
        "schema": "gyroidmcs-hit-only-analysis-1.0",
        "evidence_layer": args.evidence_layer,
        "provenance": provenance,
        "analysis_config": {
            "reconstruction": reconstruction_config,
            "covariance_map": map_config,
            "metric_units": {
                "var_dx_exit_mm2": "mm^2",
                "cov_dx_exit_dtheta_x_mm_mrad": "mm*mrad",
                "var_dtheta_x_mrad2": "mrad^2",
                "var_dy_exit_mm2": "mm^2",
                "cov_dy_exit_dtheta_y_mm_mrad": "mm*mrad",
                "var_dtheta_y_mrad2": "mrad^2",
            },
        },
        "target_reconstruction_audit": target_tracks.audit,
        "empty_reconstruction_audit": empty_tracks.audit,
        "target_track_count": int(len(target_tracks.features)),
        "empty_track_count": int(len(empty_tracks.features)),
        "target_cell_counts": target_maps.track_counts.tolist(),
        "empty_cell_counts": empty_maps.track_counts.tolist(),
        "target_covariance_maps": _covariance_maps_to_json(target_maps),
        "empty_covariance_maps": _covariance_maps_to_json(empty_maps),
        "target_minus_empty_covariance_maps": _covariance_maps_to_json(difference.maps),
        "difference_audit": difference.audit,
        "interpretation_limits": [
            "The evidence layer is declared by the caller and is not independently inferred.",
            "Hit-only reconstruction does not use truth-angle or CAD-path values.",
            "Covariance differences are observables, not a validated classifier.",
            "Simulation input is not measured beam data.",
            "The output does not establish detector resolution, physical sample properties or facility acceptance.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "audit-stl":
            _write_json(audit_stl(args.stl, args.tolerances_mm), args.output)
            return 0

        if args.command == "select-budgeted-views":
            document = json.loads(args.input.read_text(encoding="utf-8"))
            orientations = document["orientations"]
            result = select_budgeted_views(
                orientations["train"],
                orientations["held_out"],
                n_candidate_views=args.candidate_views,
            )
            _write_json(result, args.output)
            return 0

        if args.command == "analyze-hits":
            _write_json(_run_hit_analysis(args), args.output)
            return 0

    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        parser.exit(2, f"gyroidmcs: error: {exc}\n")

    parser.error(f"unsupported command: {args.command}")
    return 2
