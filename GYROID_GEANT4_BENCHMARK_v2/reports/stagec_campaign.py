#!/usr/bin/env python3
"""Integrity and provenance helpers for Stage-C fresh validation."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

TRAINING_SEEDS = (202612301, 202612302, 202612303, 202612304, 202612305)
VALIDATION_SEEDS = tuple(range(202612319, 202612329))
GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
EXPECTED_STL_BASENAMES = {
    "network4": "network_4mm_submission_centered.stl",
    "network8": "network_8mm_submission_centered.stl",
    "sheet4": "sheet_4mm_submission_centered.stl",
    "sheet8": "sheet_8mm_submission_centered.stl",
}
EXPECTED_ARTIFACT_ID = 15634677038
EXPECTED_RUN_ID = 46912760636
EXPECTED_ARCHIVE_SHA256 = "48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c"
EXPECTED_TRAINING_BANK_FILES_SHA256 = "1b19ac1c9f0ac1b6495d159c07d84c29c94d98902434b3bf65767fb5e48497f4"

EXPECTED_METADATA = {
    "geant4_version_number": 1143,
    "em_option": 4,
    "generated_events_requested": 20000,
    "momentum_GeV_c": 3.2,
    "material_mode": "pla",
    "material_model": "PLA_RepeatUnit_Estimate",
    "material_density_g_cm3": 1.24,
    "beam_profile": "elsa_gaussian",
    "beam_sigma_x_mm": 4,
    "beam_sigma_y_mm": 2,
    "beam_divergence_x_mrad_rms": 0.5,
    "beam_divergence_y_mrad_rms": 0.2,
    "tracker_active_size_x_mm": 20,
    "tracker_active_size_y_mm": 10,
    "tracker_plane_z_mm": [-75, -50, -25, 25, 50, 75],
    "tracker_plane_thickness_um": 50,
    "hit_coordinate_smearing_um": 3,
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit_hit_csv(path: Path) -> dict[str, Any]:
    """Validate detector-hit row structure without reading any truth columns."""
    seen: set[tuple[int, int]] = set()
    plane_counts = [0] * 6
    event_ids: set[int] = set()
    rows = 0
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError(f"{path}: missing required tracker columns {sorted(required)}")
        for row in reader:
            try:
                event = int(row["event"])
                plane = int(row["plane"])
                x_mm = float(row["x_mm"])
                y_mm = float(row["y_mm"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"{path}: malformed tracker hit row {rows + 2}") from exc
            if not 0 <= event < EXPECTED_METADATA["generated_events_requested"]:
                raise ValueError(f"{path}: event index {event} is outside the requested event range")
            if not 0 <= plane < 6:
                raise ValueError(f"{path}: invalid tracker plane index {plane}")
            if not (math.isfinite(x_mm) and math.isfinite(y_mm)):
                raise ValueError(f"{path}: non-finite tracker coordinate at event/plane {event}/{plane}")
            key = (event, plane)
            if key in seen:
                raise ValueError(f"{path}: duplicate event/plane {event}/{plane}")
            seen.add(key)
            event_ids.add(event)
            plane_counts[plane] += 1
            rows += 1
    if rows == 0 or not event_ids or any(count == 0 for count in plane_counts):
        raise ValueError(f"{path}: no usable hits on one or more tracker planes")
    return {
        "rows": rows,
        "unique_events_with_hits": len(event_ids),
        "plane_hit_counts": plane_counts,
    }


def data_file_hashes(root: Path, seeds: tuple[int, ...]) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for seed in seeds:
        run_specs = [("empty", "hits_empty.csv")]
        run_specs.extend((geometry, "hits_target.csv") for geometry in GEOMETRIES)
        for group, hit_name in run_specs:
            if group == "empty":
                run_dir = root / "empty" / f"seed-{seed}"
            else:
                run_dir = root / "targets" / group / f"seed-{seed}"
            for filename in (hit_name, "run.log", "run_metadata.json"):
                path = run_dir / filename
                if not path.is_file():
                    raise FileNotFoundError(f"Required run product missing: {path}")
                if path.stat().st_size == 0:
                    raise ValueError(f"Required run product is empty: {path}")
                hashes[str(path.relative_to(root))] = sha256_file(path)
    return dict(sorted(hashes.items()))


def verify_partition(root: Path, seeds: tuple[int, ...]) -> dict[str, Any]:
    expected_count = len(seeds) * 5
    metadata_files = sorted(root.rglob("run_metadata.json"))
    if len(metadata_files) != expected_count:
        raise ValueError(
            f"{root}: expected {expected_count} metadata files, found {len(metadata_files)}"
        )

    hit_audits: dict[str, Any] = {}
    for seed in seeds:
        run_specs = [("empty", "empty", "hits_empty.csv")]
        run_specs.extend((geometry, geometry, "hits_target.csv") for geometry in GEOMETRIES)
        for group, expected_geometry, hit_name in run_specs:
            if group == "empty":
                run_dir = root / "empty" / f"seed-{seed}"
            else:
                run_dir = root / "targets" / group / f"seed-{seed}"
            metadata_path = run_dir / "run_metadata.json"
            hit_path = run_dir / hit_name
            log_path = run_dir / "run.log"
            for path in (metadata_path, hit_path, log_path):
                if not path.is_file() or path.stat().st_size == 0:
                    raise ValueError(f"Missing or empty run product: {path}")
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            if metadata.get("geometry") != expected_geometry:
                raise ValueError(
                    f"{metadata_path}: expected geometry {expected_geometry}, got {metadata.get('geometry')}"
                )
            expected_stl = (
                "none" if expected_geometry == "empty"
                else EXPECTED_STL_BASENAMES[expected_geometry]
            )
            actual_stl = str(metadata.get("stl_path", ""))
            if Path(actual_stl).name.lower() != expected_stl.lower():
                raise ValueError(
                    f"{metadata_path}: expected STL basename {expected_stl!r}, got {actual_stl!r}"
                )
            if metadata.get("seed") != seed:
                raise ValueError(
                    f"{metadata_path}: expected seed {seed}, got {metadata.get('seed')}"
                )
            for key, expected in EXPECTED_METADATA.items():
                actual = metadata.get(key)
                if actual != expected:
                    raise ValueError(
                        f"{metadata_path}: {key} expected {expected!r}, got {actual!r}"
                    )
            if metadata.get("pla_model") != "C3H4O2 repeat unit":
                raise ValueError(f"{metadata_path}: unexpected PLA model identifier")
            if metadata.get("pla_density_g_cm3") != 1.24:
                raise ValueError(f"{metadata_path}: unexpected PLA density metadata")
            if abs(float(metadata.get("material_radiation_length_mm", 0.0)) - 315.423) > 0.1:
                raise ValueError(f"{metadata_path}: unexpected PLA radiation length")
            log_text = log_path.read_text(encoding="utf-8", errors="replace")
            expected_completion = (
                f"Wrote {hit_name} for "
                f"{EXPECTED_METADATA['generated_events_requested']} requested primary events"
            )
            if expected_completion not in log_text:
                raise ValueError(f"{log_path}: missing successful run completion marker")
            hit_audits[str(hit_path.relative_to(root))] = audit_hit_csv(hit_path)

    hashes = data_file_hashes(root, seeds)
    return {
        "seed_groups": list(seeds),
        "expected_runs": expected_count,
        "verified_metadata_files": len(metadata_files),
        "verified_data_products": len(hashes),
        "per_file_sha256": hashes,
        "configuration": EXPECTED_METADATA,
        "hit_csv_audits": hit_audits,
    }


def training_bank_file_hash_digest(file_hashes: dict[str, str]) -> str:
    """Hash the canonical sorted mapping of the 75 source training products."""
    canonical = json.dumps(file_hashes, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def verify_pinned_training_bank(root: Path) -> dict[str, Any]:
    """Verify structure/configuration and exact bytes of the original training partition."""
    audit = verify_partition(root, TRAINING_SEEDS)
    actual = training_bank_file_hash_digest(audit["per_file_sha256"])
    if actual != EXPECTED_TRAINING_BANK_FILES_SHA256:
        raise ValueError(
            "Training-bank file digest differs from the original Stage-B source: "
            f"{actual} != {EXPECTED_TRAINING_BANK_FILES_SHA256}"
        )
    return audit


def verify_partition_cli(args: argparse.Namespace) -> None:
    audit = verify_partition(args.root, tuple(args.seeds))
    write_json(args.output, audit)
    print(json.dumps({
        "seed_groups": audit["seed_groups"],
        "verified_metadata_files": audit["verified_metadata_files"],
        "verified_data_products": audit["verified_data_products"],
    }, indent=2))


def source_files(repo_root: Path) -> list[Path]:
    paths = (
        list((repo_root / "src").glob("*"))
        + list((repo_root / "geometry").glob("*.stl"))
        + [
            repo_root / "CMakeLists.txt",
            repo_root / "environment.yml",
            repo_root / "analysis" / "audit_stls.py",
            repo_root / "tests" / "test_stageB_fixed_window.py",
            repo_root / "tests" / "test_amplitude_aware_training_cv.py",
            repo_root / "tests" / "test_stagec_evaluate_amplitude_aware.py",
            repo_root / "tests" / "test_stagec_campaign.py",
            repo_root / "tests" / "test_stagec_artifacts.py",
            repo_root / "reports" / "amplitude_aware_training_cv.py",
            repo_root / "reports" / "stagec_evaluate_amplitude_aware.py",
            repo_root / "reports" / "stagec_campaign.py",
            repo_root / "reports" / "stagec_training_bank.py",
            repo_root / "reports" / "stagec_artifacts.py",
            repo_root / "reports" / "STAGEC_FRESH_VALIDATION_PROTOCOL_2026-12-05.md",
            repo_root.parent / ".github" / "workflows" / "stagec-amplitude-aware-validation.yml",
            repo_root.parent / ".github" / "workflows" / "stagec-candidate-ci.yml",
            repo_root.parent / ".github" / "workflows" / "stagec-training-bank-mirror.yml",
        ]
    )
    files = sorted(set(paths), key=lambda item: str(item))
    missing = [str(path) for path in files if not path.is_file()]
    if missing:
        raise FileNotFoundError("Required frozen source files missing: " + ", ".join(missing))
    return files


def source_hashes(repo_root: Path) -> dict[str, str]:
    result = {}
    for path in source_files(repo_root):
        try:
            key = str(path.relative_to(repo_root))
        except ValueError:
            key = "../" + str(path.relative_to(repo_root.parent))
        result[key] = sha256_file(path)
    return dict(sorted(result.items()))


def _command_version(program: str) -> str:
    executable = shutil.which(program)
    if executable is None:
        raise RuntimeError(f"Required Stage-C build/runtime command is missing: {program}")
    completed = subprocess.run(
        [executable, "--version"],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    output = (completed.stdout or completed.stderr).strip()
    if not output:
        raise RuntimeError(f"Could not read a version string from {program} --version")
    return output.splitlines()[0].strip()


def conda_package_fingerprint() -> list[dict[str, Any]]:
    """Return a stable identity record for every installed conda package."""
    metadata_dir = Path(sys.prefix) / "conda-meta"
    if not metadata_dir.is_dir():
        raise RuntimeError(
            f"Stage-C must run in the prepared conda environment; missing {metadata_dir}"
        )

    identity_fields = (
        "name", "version", "build", "build_number", "subdir",
        "channel", "url", "sha256", "md5",
    )
    packages: list[dict[str, Any]] = []
    for path in sorted(metadata_dir.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        identity = {key: record.get(key) for key in identity_fields if key in record}
        if not all(identity.get(key) for key in ("name", "version", "build")):
            raise RuntimeError(f"Incomplete conda package record: {path}")
        packages.append(identity)

    if not packages:
        raise RuntimeError(f"No conda package records found in {metadata_dir}")
    return sorted(packages, key=lambda item: (item["name"], item["version"], item["build"]))


def runtime_versions() -> dict[str, Any]:
    """Capture analysis packages and the native toolchain used by Geant4."""
    packages = ("numpy", "pandas", "vtk")
    versions = {"python": platform.python_version()}
    for package in packages:
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError as exc:
            raise RuntimeError(f"Required Stage-C runtime package is missing: {package}") from exc

    versions["geant4"] = _command_version("geant4-config")
    if versions["geant4"] != "11.4.3":
        raise RuntimeError(
            f"Stage-C requires Geant4 11.4.3; found {versions['geant4']!r}"
        )
    versions["cmake"] = _command_version("cmake")
    versions["ninja"] = _command_version("ninja")
    versions["cxx_compiler"] = _command_version("c++")
    versions["conda_packages"] = conda_package_fingerprint()
    return versions


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def make_preflight(args: argparse.Namespace) -> None:
    if args.artifact_id != EXPECTED_ARTIFACT_ID or args.run_id != EXPECTED_RUN_ID:
        raise ValueError("Unexpected Stage-B training artifact or workflow run ID")
    if args.archive_sha256 != EXPECTED_ARCHIVE_SHA256:
        raise ValueError("Stage-B training archive SHA-256 does not match the pinned digest")
    audit = verify_pinned_training_bank(args.training_root)
    manifest = {
        "schema": "stageC-preflight-manifest-1.0",
        "phase": "preflight",
        "source_commit_sha": args.source_commit,
        "preflight_actions_run_id": args.preflight_run_id,
        "training_artifact": {
            "run_id": EXPECTED_RUN_ID,
            "artifact_id": EXPECTED_ARTIFACT_ID,
            "zip_sha256": EXPECTED_ARCHIVE_SHA256,
            "partition_used": "training only; archived validation directory was not extracted",
        },
        "training_bank_audit": audit,
        "source_sha256": source_hashes(args.repo_root),
        "mesh_audit_sha256": sha256_file(args.mesh_audit),
        "geant4_binary_sha256": sha256_file(args.binary),
        "runtime_versions": runtime_versions(),
        "analysis_protocol_sha256": sha256_file(
            args.repo_root / "reports" / "STAGEC_FRESH_VALIDATION_PROTOCOL_2026-12-05.md"
        ),
        "fixed_training_seeds": list(TRAINING_SEEDS),
        "proposed_fresh_validation_seeds": list(VALIDATION_SEEDS),
        "acceptance_thresholds": {
            "overall_accuracy_min": 0.80,
            "balanced_accuracy_min": 0.75,
            "per_class_recall_min": 0.70,
            "seed_group_bootstrap_lower_95_exclusive": 0.25,
            "within_seed_permutation_p_exclusive": 0.05,
        },
    }
    write_json(args.output, manifest)


def verify_preflight(args: argparse.Namespace) -> None:
    manifest = load_json(args.preflight_manifest)
    if manifest.get("schema") != "stageC-preflight-manifest-1.0":
        raise ValueError("Unrecognized Stage-C preflight manifest")
    if manifest.get("source_commit_sha") != args.source_commit:
        raise ValueError("Source commit differs from the reviewed preflight commit")
    if manifest.get("preflight_actions_run_id") != args.preflight_run_id:
        raise ValueError("Preflight artifact run ID does not match the supplied run ID")
    artifact = manifest.get("training_artifact", {})
    if artifact.get("run_id") != EXPECTED_RUN_ID or artifact.get("artifact_id") != EXPECTED_ARTIFACT_ID:
        raise ValueError("Preflight manifest references the wrong training artifact")
    if artifact.get("zip_sha256") != EXPECTED_ARCHIVE_SHA256 or args.archive_sha256 != EXPECTED_ARCHIVE_SHA256:
        raise ValueError("Training artifact SHA-256 differs from the pinned source bank")
    if manifest.get("fixed_training_seeds") != list(TRAINING_SEEDS):
        raise ValueError("Preflight training seed list has changed")
    if manifest.get("proposed_fresh_validation_seeds") != list(VALIDATION_SEEDS):
        raise ValueError("Preflight fresh-validation seed list has changed")
    if manifest.get("mesh_audit_sha256") != sha256_file(args.mesh_audit):
        raise ValueError("Fresh-run STL mesh audit differs from the reviewed preflight audit")
    if manifest.get("geant4_binary_sha256") != sha256_file(args.binary):
        raise ValueError("Geant4 executable differs from the preflight-reviewed binary")
    if manifest.get("runtime_versions") != runtime_versions():
        raise ValueError("Python analysis packages or Geant4/C++ build-tool versions differ from preflight")
    current_sources = source_hashes(args.repo_root)
    if manifest.get("source_sha256") != current_sources:
        raise ValueError("One or more source, geometry, evaluator, test, or workflow files changed after preflight")
    current_training = verify_pinned_training_bank(args.training_root)
    if manifest.get("training_bank_audit") != current_training:
        raise ValueError("Training bank contents or metadata differ from preflight")
    protocol_path = args.repo_root / "reports" / "STAGEC_FRESH_VALIDATION_PROTOCOL_2026-12-05.md"
    if manifest.get("analysis_protocol_sha256") != sha256_file(protocol_path):
        raise ValueError("Stage-C protocol changed after preflight")
    print("Stage-C preflight verified: source, protocol, geometry, training bank, and hashes match.")


def make_campaign_manifest(args: argparse.Namespace) -> None:
    preflight = load_json(args.preflight_manifest)
    training_audit = verify_pinned_training_bank(args.training_root)
    validation_audit = verify_partition(args.validation_root, VALIDATION_SEEDS)
    if training_audit != preflight.get("training_bank_audit"):
        raise ValueError("Training bank changed after the preflight lock")
    current_sources = source_hashes(args.repo_root)
    if current_sources != preflight.get("source_sha256"):
        raise ValueError("Source files changed after the preflight lock")
    pre_evaluation_audit_path = args.validation_root / "pre_evaluation_audit.json"
    if not pre_evaluation_audit_path.is_file():
        raise FileNotFoundError("Pre-evaluation run audit is missing")
    pre_evaluation_audit = load_json(pre_evaluation_audit_path)
    if pre_evaluation_audit != validation_audit:
        raise ValueError("Fresh-validation run products changed after the pre-evaluation audit")
    analysis_sha = sha256_file(args.analysis)
    manifest = {
        "schema": "stageC-fresh-validation-campaign-manifest-1.0",
        "phase": "fresh_validation",
        "source_commit_sha": args.source_commit,
        "actions_run_id": args.run_id,
        "preflight_manifest_sha256": sha256_file(args.preflight_manifest),
        "preflight_source_commit_sha": preflight.get("source_commit_sha"),
        "preflight_actions_run_id": preflight.get("preflight_actions_run_id"),
        "training_artifact": preflight.get("training_artifact"),
        "geant4_binary_sha256": preflight.get("geant4_binary_sha256"),
        "runtime_versions": preflight.get("runtime_versions"),
        "training_bank_audit": training_audit,
        "fresh_validation_audit": validation_audit,
        "validation_analysis_sha256": analysis_sha,
        "pre_evaluation_audit_sha256": sha256_file(pre_evaluation_audit_path),
        "source_sha256": current_sources,
        "acceptance_gate_pass": load_json(args.analysis).get(
            "primary_target_minus_empty", {}
        ).get("gate_pass", False),
        "final_test_automatically_dispatched": False,
    }
    write_json(args.output, manifest)


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    partition = subparsers.add_parser("verify-partition")
    partition.add_argument("--root", type=Path, required=True)
    partition.add_argument("--seeds", type=int, nargs="+", required=True)
    partition.add_argument("--output", type=Path, required=True)
    partition.set_defaults(func=verify_partition_cli)

    preflight = subparsers.add_parser("make-preflight")
    preflight.add_argument("--repo-root", type=Path, required=True)
    preflight.add_argument("--training-root", type=Path, required=True)
    preflight.add_argument("--mesh-audit", type=Path, required=True)
    preflight.add_argument("--binary", type=Path, required=True)
    preflight.add_argument("--archive-sha256", required=True)
    preflight.add_argument("--artifact-id", type=int, required=True)
    preflight.add_argument("--run-id", type=int, required=True)
    preflight.add_argument("--source-commit", required=True)
    preflight.add_argument("--preflight-run-id", type=int, required=True)
    preflight.add_argument("--output", type=Path, required=True)
    preflight.set_defaults(func=make_preflight)

    verify = subparsers.add_parser("verify-preflight")
    verify.add_argument("--repo-root", type=Path, required=True)
    verify.add_argument("--training-root", type=Path, required=True)
    verify.add_argument("--preflight-manifest", type=Path, required=True)
    verify.add_argument("--mesh-audit", type=Path, required=True)
    verify.add_argument("--binary", type=Path, required=True)
    verify.add_argument("--archive-sha256", required=True)
    verify.add_argument("--source-commit", required=True)
    verify.add_argument("--preflight-run-id", type=int, required=True)
    verify.set_defaults(func=verify_preflight)

    campaign = subparsers.add_parser("make-campaign-manifest")
    campaign.add_argument("--repo-root", type=Path, required=True)
    campaign.add_argument("--training-root", type=Path, required=True)
    campaign.add_argument("--validation-root", type=Path, required=True)
    campaign.add_argument("--preflight-manifest", type=Path, required=True)
    campaign.add_argument("--analysis", type=Path, required=True)
    campaign.add_argument("--run-id", type=int, required=True)
    campaign.add_argument("--source-commit", required=True)
    campaign.add_argument("--output", type=Path, required=True)
    campaign.set_defaults(func=make_campaign_manifest)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
