"""Command-line entry points for GyroidMCS."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from gyroidmcs import __version__
from gyroidmcs.beam.profiles import BeamConfig, generate_beam
from gyroidmcs.design.budget import select_budgeted_views
from gyroidmcs.detector.batch import analyze_hit_run_manifest
from gyroidmcs.detector.observables import (
    COVARIANCE_METRICS,
    covariance_maps,
    subtract_empty_covariance_maps,
)
from gyroidmcs.detector.reconstruction import reconstruct_hit_only_csv
from gyroidmcs.geometry.ray_batch import run_ray_comparison_manifest
from gyroidmcs.geometry.ray_statistics import summarize_beam_paths
from gyroidmcs.geometry.rays import STLRayTracer
from gyroidmcs.geometry.topology import DEFAULT_WELD_TOLERANCES_MM, audit_stl
from gyroidmcs.reporting.provenance import (
    ProvenanceInput,
    build_provenance_record,
    verify_provenance_record,
)


def _json_safe(value):
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, np.ndarray):
        return _json_safe(value.tolist())
    if isinstance(value, np.generic):
        return _json_safe(value.item())
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def _write_json(document: dict, output: Path | None) -> None:
    rendered = json.dumps(_json_safe(document), indent=2, sort_keys=True, allow_nan=False) + "\n"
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



def _file_provenance(path: Path) -> dict:
    resolved = path.expanduser().resolve()
    raw_bytes = resolved.read_bytes()
    return {
        "file_name": resolved.name,
        "bytes": len(raw_bytes),
        "sha256": hashlib.sha256(raw_bytes).hexdigest(),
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

    trace = subparsers.add_parser(
        "trace-beam",
        help="trace a reproducible straight-ray beam through an STL and export path/chord maps",
    )
    trace.add_argument("stl", type=Path, help="binary STL geometry")
    trace.add_argument("--n-rays", type=int, default=20_000)
    trace.add_argument("--seed", type=int, default=202612801)
    trace.add_argument(
        "--profile",
        choices=("elsa_gaussian", "uniform_disk"),
        default="elsa_gaussian",
    )
    trace.add_argument("--sigma-x-mm", type=float, default=4.0)
    trace.add_argument("--sigma-y-mm", type=float, default=2.0)
    trace.add_argument("--disk-radius-mm", type=float, default=10.0)
    trace.add_argument("--divergence-x-mrad", type=float, default=None)
    trace.add_argument("--divergence-y-mrad", type=float, default=None)
    trace.add_argument("--source-z-mm", type=float, default=-100.0)
    trace.add_argument("--target-entry-z-mm", type=float, default=-8.0)
    trace.add_argument("--target-exit-z-mm", type=float, default=8.0)
    trace.add_argument("--tracker-half-x-mm", type=float, default=10.0)
    trace.add_argument("--tracker-half-y-mm", type=float, default=None)
    trace.add_argument(
        "--include-tracker-rejected",
        action="store_true",
        help="trace all generated rays instead of only nominally accepted rays",
    )
    trace.add_argument("--mesh-center-x-mm", type=float, default=0.0)
    trace.add_argument("--mesh-center-y-mm", type=float, default=0.0)
    trace.add_argument("--mesh-center-z-mm", type=float, default=8.0)
    trace.add_argument("--tilt-x-deg", type=float, default=0.0)
    trace.add_argument("--tilt-y-deg", type=float, default=0.0)
    trace.add_argument("--map-x-half-width-mm", type=float, default=8.0)
    trace.add_argument("--map-y-half-width-mm", type=float, default=4.0)
    trace.add_argument("--nx", type=int, default=16)
    trace.add_argument("--ny", type=int, default=8)
    trace.add_argument("--min-rays-per-cell", type=int, default=10)
    trace.add_argument("--locator-tolerance-mm", type=float, default=1.0e-9)
    trace.add_argument("--dedup-tolerance-mm", type=float, default=1.0e-6)
    _add_output_argument(trace)

    compare = subparsers.add_parser(
        "compare-geometries",
        help="run paired ray-count convergence for multiple STL geometries from a JSON manifest",
    )
    compare.add_argument("manifest", type=Path, help="JSON geometry-comparison manifest")
    _add_output_argument(compare)

    run_analysis = subparsers.add_parser(
        "analyze-runs",
        help="analyse matched target/empty hit runs from a validated JSON manifest",
    )
    run_analysis.add_argument("manifest", type=Path, help="JSON hit-run manifest")
    _add_output_argument(run_analysis)


    verify = subparsers.add_parser(
        "verify-provenance",
        help="verify a GyroidMCS provenance record and its original input files",
    )
    verify.add_argument("report", type=Path, help="analysis report or provenance JSON")
    verify.add_argument(
        "--input",
        action="append",
        default=[],
        metavar="LABEL=PATH",
        help="original input file for a provenance label; repeat for each input",
    )
    _add_output_argument(verify)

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
        "software_version": __version__,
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




def _rotation_matrix(tilt_x_deg: float, tilt_y_deg: float) -> np.ndarray:
    """Compose active x-then-y sample rotations for column-vector coordinates."""
    angle_x = np.deg2rad(tilt_x_deg)
    angle_y = np.deg2rad(tilt_y_deg)
    rotation_x = np.asarray(
        [
            [1.0, 0.0, 0.0],
            [0.0, np.cos(angle_x), -np.sin(angle_x)],
            [0.0, np.sin(angle_x), np.cos(angle_x)],
        ],
        dtype=float,
    )
    rotation_y = np.asarray(
        [
            [np.cos(angle_y), 0.0, np.sin(angle_y)],
            [0.0, 1.0, 0.0],
            [-np.sin(angle_y), 0.0, np.cos(angle_y)],
        ],
        dtype=float,
    )
    return rotation_y @ rotation_x


def _run_beam_trace(args: argparse.Namespace) -> dict:
    beam_config = BeamConfig(
        n_rays=args.n_rays,
        seed=args.seed,
        profile=args.profile,
        sigma_x_mm=args.sigma_x_mm,
        sigma_y_mm=args.sigma_y_mm,
        disk_radius_mm=args.disk_radius_mm,
        divergence_x_mrad=args.divergence_x_mrad,
        divergence_y_mrad=args.divergence_y_mrad,
        source_z_mm=args.source_z_mm,
        target_entry_z_mm=args.target_entry_z_mm,
        target_exit_z_mm=args.target_exit_z_mm,
        tracker_half_x_mm=args.tracker_half_x_mm,
        tracker_half_y_mm=args.tracker_half_y_mm,
    )
    beam = generate_beam(beam_config)
    rotation = _rotation_matrix(args.tilt_x_deg, args.tilt_y_deg)
    centre = (
        args.mesh_center_x_mm,
        args.mesh_center_y_mm,
        args.mesh_center_z_mm,
    )
    tracer = STLRayTracer.from_stl(
        args.stl,
        centre_mm=centre,
        rotation=rotation,
    )
    path_batch = tracer.trace_beam(
        beam,
        accepted_only=not args.include_tracker_rejected,
        locator_tolerance_mm=args.locator_tolerance_mm,
        dedup_tolerance_mm=args.dedup_tolerance_mm,
    )
    statistics = summarize_beam_paths(
        beam,
        path_batch,
        x_half_width_mm=args.map_x_half_width_mm,
        y_half_width_mm=args.map_y_half_width_mm,
        nx=args.nx,
        ny=args.ny,
        min_rays_per_cell=args.min_rays_per_cell,
    )

    beam_settings = beam.configuration
    geometry_transform = {
        "centre_mm": list(centre),
        "translation_mm": [0.0, 0.0, 0.0],
        "tilt_x_deg": float(args.tilt_x_deg),
        "tilt_y_deg": float(args.tilt_y_deg),
        "rotation_matrix": rotation.tolist(),
        "transform_convention": (
            "output = rotation @ (input - centre_mm); x rotation then y rotation"
        ),
    }
    map_settings = {
        "x_half_width_mm": args.map_x_half_width_mm,
        "y_half_width_mm": args.map_y_half_width_mm,
        "nx": args.nx,
        "ny": args.ny,
        "min_rays_per_cell": args.min_rays_per_cell,
    }
    ray_settings = {
        "accepted_only": not args.include_tracker_rejected,
        "locator_tolerance_mm": args.locator_tolerance_mm,
        "dedup_tolerance_mm": args.dedup_tolerance_mm,
        "calculation": "straight-line CAD ray intersections; no transport physics",
    }
    provenance = build_provenance_record(
        analysis_name="straight-ray-beam-material-path-map",
        inputs={
            "geometry": ProvenanceInput(
                args.stl,
                "cad",
                "Finite triangulated surface used by the optional VTK locator.",
            )
        },
        configuration={
            "beam": beam_settings,
            "geometry_transform": geometry_transform,
            "ray_tracing": ray_settings,
            "spatial_map": map_settings,
        },
        software_version=__version__,
        notes=(
            "Zero-material trajectories are included with path length and chord count equal to zero.",
            "Tracker-rejected rays are excluded unless include-tracker-rejected is explicitly set.",
            "Standard errors describe Monte Carlo ray sampling only, not physical/model uncertainty.",
            "This is CAD geometry analysis, not Geant4 MCS transport or detector prediction.",
        ),
    )
    return {
        "schema": "gyroidmcs-straight-ray-beam-analysis-1.0",
        "software_version": __version__,
        "evidence_layer": "cad",
        "provenance": provenance,
        "geometry_transform": geometry_transform,
        "beam_configuration": beam_settings,
        "ray_tracing_configuration": ray_settings,
        "spatial_map_configuration": map_settings,
        "global_summary": statistics.global_summary,
        "spatial_maps": {
            name: _map_to_json(values)
            for name, values in statistics.maps.items()
        },
        "track_counts": statistics.track_counts.tolist(),
        "audit": statistics.audit,
        "interpretation_limits": [
            "This command performs straight-ray CAD geometry tracing only.",
            "It does not model multiple Coulomb scattering, energy loss, detector response or Geant4 transport.",
            "Path and chord maps are geometric predictors, not measured detector observables.",
            "Monte Carlo standard errors do not include mesh, material, alignment or transport-model uncertainty.",
            "Spatial cells are descriptive bins, not independent inferential samples.",
        ],
    }



def _run_provenance_verification(args: argparse.Namespace) -> dict:
    document = json.loads(args.report.read_text(encoding="utf-8"))
    if not isinstance(document, dict):
        raise ValueError("report must contain a JSON object")
    record = document.get("provenance", document)
    if not isinstance(record, dict):
        raise ValueError("report must contain a provenance object")
    input_paths: dict[str, Path] = {}
    for specification in args.input:
        label, separator, path_value = specification.partition("=")
        label = label.strip()
        path_value = path_value.strip()
        if not separator or not label or not path_value:
            raise ValueError("--input values must use LABEL=PATH")
        if label in input_paths:
            raise ValueError(f"duplicate --input label: {label}")
        input_paths[label] = Path(path_value)
    return verify_provenance_record(record, input_paths=input_paths)



def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "audit-stl":
            report = audit_stl(args.stl, args.tolerances_mm)
            report.update(
                {
                    "schema": "gyroidmcs-stl-topology-audit-1.0",
                    "software_version": __version__,
                    "evidence_layer": "cad",
                    "provenance": build_provenance_record(
                        analysis_name="binary-stl-boundary-topology-audit",
                        inputs={
                            "geometry": ProvenanceInput(
                                args.stl,
                                "cad",
                                "Binary STL finite boundary surface audited over a coordinate-welding tolerance sweep.",
                            )
                        },
                        configuration={
                            "weld_tolerances_mm": list(args.tolerances_mm)
                        },
                        software_version=__version__,
                        notes=(
                            "Topology properties refer to the finite triangulated boundary surface.",
                            "Genus is reported only for closed, connected and orientable components.",
                        ),
                    ),
                }
            )
            _write_json(report, args.output)
            return 0

        if args.command == "select-budgeted-views":
            raw_input = args.input.read_bytes()
            document = json.loads(raw_input.decode("utf-8"))
            orientations = document["orientations"]
            result = select_budgeted_views(
                orientations["train"],
                orientations["held_out"],
                n_candidate_views=args.candidate_views,
            )
            declared_layer = document.get("evidence_layer")
            if declared_layer is None:
                provenance_layer = "unspecified"
            elif isinstance(declared_layer, str) and declared_layer in {"cad", "synthetic", "simulation", "measurement"}:
                provenance_layer = declared_layer
            else:
                raise ValueError(
                    "angle-scan evidence_layer must be cad, synthetic, simulation or measurement"
                )
            provenance = build_provenance_record(
                analysis_name="fixed-total-exposure-budgeted-view-selection",
                inputs={
                    "angle_scan": ProvenanceInput(
                        args.input,
                        provenance_layer,
                        (
                            "Input angle scan; evidence layer was not declared."
                            if provenance_layer == "unspecified"
                            else f"Input angle scan declared as {provenance_layer} evidence."
                        ),
                    )
                },
                configuration={
                    "candidate_view_count": args.candidate_views,
                    "declared_evidence_layer": declared_layer,
                },
                software_version=__version__,
                notes=(
                    "The view-selection result is conditional on the declared pairwise-separation input.",
                    "Train/design rows select the views and allocation; held-out rows evaluate that frozen selection.",
                    "An unspecified evidence layer means the input did not declare whether its source was CAD, simulation or measurement.",
                ),
            )
            provenance["input_sha256"] = hashlib.sha256(raw_input).hexdigest()
            result.update(
                {
                    "schema": "gyroidmcs-budgeted-view-selection-1.0",
                    "software_version": __version__,
                    "provenance": provenance,
                    "interpretation_limits": [
                        *result.get("interpretation_limits", []),
                        "The view-selection result is conditional on the declared pairwise-separation input; it is not detector performance.",
                        "Train/design rows select the views and allocation; held-out rows evaluate that frozen selection.",
                    ],
                }
            )
            _write_json(result, args.output)
            return 0

        if args.command == "analyze-hits":
            _write_json(_run_hit_analysis(args), args.output)
            return 0

        if args.command == "trace-beam":
            _write_json(_run_beam_trace(args), args.output)
            return 0

        if args.command == "compare-geometries":
            report = run_ray_comparison_manifest(args.manifest)
            report["software_version"] = __version__
            manifest_path = args.manifest.expanduser().resolve()
            provenance_inputs = {
                "manifest": ProvenanceInput(
                    manifest_path,
                    "cad",
                    "Manifest defining CAD geometries, beam sampling, and ray-comparison settings.",
                )
            }
            for geometry in report["geometries"]:
                raw_path = Path(geometry["stl"]).expanduser()
                geometry_path = (
                    raw_path
                    if raw_path.is_absolute()
                    else manifest_path.parent / raw_path
                )
                provenance_inputs[f"geometry:{geometry['name']}"] = ProvenanceInput(
                    geometry_path,
                    "cad",
                    f"CAD STL geometry named {geometry['name']}.",
                )

            provenance_configuration = {
                "beam_configuration": report["beam_configuration"],
                "ray_count_schedule": report["ray_count_schedule"],
                "n_replicates": report["n_replicates"],
                "replicate_seeds": report["replicate_seeds"],
                "accepted_only": report["accepted_only"],
                "locator_tolerance_mm": report["locator_tolerance_mm"],
                "dedup_tolerance_mm": report["dedup_tolerance_mm"],
                "geometries": report["geometries"],
                "manifest_sha256": report["manifest_sha256"],
            }
            provenance = build_provenance_record(
                analysis_name="manifest-driven-paired-cad-geometry-comparison",
                inputs=provenance_inputs,
                configuration=provenance_configuration,
                software_version=__version__,
                notes=(
                    "Geometry input labels use the form geometry:<name>.",
                    "This report contains straight-ray CAD descriptors, not MCS transport or detector measurements.",
                ),
            )
            provenance["geometry_inputs"] = report["geometries"]
            report["provenance"] = provenance
            _write_json(report, args.output)
            return 0

        if args.command == "verify-provenance":
            report = _run_provenance_verification(args)
            _write_json(report, args.output)
            return 0 if report["verification_status"] == "passed" else 1

        if args.command == "analyze-runs":
            report = analyze_hit_run_manifest(args.manifest)
            report["software_version"] = __version__
            legacy_context = report["provenance"]
            evidence_layer = report["evidence_layer"]
            provenance_inputs = {
                "manifest": ProvenanceInput(
                    args.manifest,
                    evidence_layer,
                    "Run manifest declaring the evidence layer, pairing, and analysis configuration.",
                )
            }
            for run in legacy_context["run_inputs"]:
                raw_path = Path(run["hits_csv"]).expanduser()
                hit_path = (
                    raw_path
                    if raw_path.is_absolute()
                    else args.manifest.expanduser().resolve().parent / raw_path
                )
                label = f"run:{run['run_id']}"
                provenance_inputs[label] = ProvenanceInput(
                    hit_path,
                    evidence_layer,
                    (
                        f"{run['role']} hit input for sample {run['sample_id']}; "
                        f"seed group {run['seed_group']}."
                    ),
                )

            provenance_configuration = {
                "analysis_configuration": report["analysis_configuration"],
                "manifest_sha256": report["manifest_sha256"],
                "run_inputs": legacy_context["run_inputs"],
                "run_pairing": legacy_context["run_pairing"],
                "reconstruction_columns_used": legacy_context[
                    "reconstruction_columns_used"
                ],
                "truth_and_cad_columns_used": legacy_context[
                    "truth_and_cad_columns_used"
                ],
            }
            provenance = build_provenance_record(
                analysis_name="matched-hit-run-batch-analysis",
                inputs=provenance_inputs,
                configuration=provenance_configuration,
                software_version=__version__,
                notes=(
                    "Each run input is identified by its run ID.",
                    "The manifest hash binds the declared analysis and acquisition configuration.",
                    "Only event, plane, x_mm and y_mm enter hit reconstruction.",
                    "Provenance verification confirms file identity, not physical-model validity.",
                ),
            )
            provenance.update(legacy_context)
            provenance["manifest"] = _file_provenance(args.manifest)
            report["provenance"] = provenance
            _write_json(report, args.output)
            return 0

    except (OSError, RuntimeError, ValueError, KeyError, json.JSONDecodeError) as exc:
        parser.exit(2, f"gyroidmcs: error: {exc}\n")

    parser.error(f"unsupported command: {args.command}")
    return 2
