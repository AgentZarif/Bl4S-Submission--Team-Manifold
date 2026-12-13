#!/usr/bin/env python3
"""Create a SHA-256 integrity manifest for a Geant4 campaign ZIP artifact.

Hashes every archived file without extracting the ZIP, rejects unsafe/duplicate
paths, and checks run metadata against the training/validation directory identity.
The input archive is never modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import stat
import sys
import zipfile
from pathlib import PurePosixPath
from typing import Any

CHUNK_SIZE = 1024 * 1024
RUN_PATH = re.compile(
    r"^(training|validation)/(empty|targets/(network4|network8|sheet4|sheet8))"
    r"/seed-(\d+)/(hits_(?:empty|target)\.csv|run\.log|run_metadata\.json)$"
)
EXPECTED_GEOMETRIES = {"empty", "network4", "network8", "sheet4", "sheet8"}


def sha256_stream(stream: Any) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    while chunk := stream.read(CHUNK_SIZE):
        digest.update(chunk)
        size += len(chunk)
    return digest.hexdigest(), size


def archive_manifest(archive_path: str, expected_archive_sha256: str | None) -> dict[str, Any]:
    with open(archive_path, "rb") as archive_file:
        archive_hash, archive_size = sha256_stream(archive_file)
    if expected_archive_sha256 and archive_hash.lower() != expected_archive_sha256.lower():
        raise ValueError(
            f"archive SHA-256 mismatch: expected {expected_archive_sha256}, got {archive_hash}"
        )

    files: list[dict[str, Any]] = []
    seen: set[str] = set()
    run_records: dict[tuple[str, str, int], dict[str, Any]] = {}
    metadata_errors: list[str] = []
    analysis_files: list[str] = []

    with zipfile.ZipFile(archive_path) as zf:
        for info in zf.infolist():
            name = info.filename
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts or "\\" in name:
                raise ValueError(f"unsafe archive path: {name!r}")
            if name in seen:
                raise ValueError(f"duplicate archive path: {name!r}")
            seen.add(name)
            if info.is_dir():
                continue
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                raise ValueError(f"symbolic link not permitted: {name!r}")
            with zf.open(info, "r") as stream:
                digest, size = sha256_stream(stream)
            if size != info.file_size:
                raise ValueError(f"uncompressed size mismatch for {name}: {size} != {info.file_size}")
            files.append({"path": name, "size_bytes": size, "sha256": digest})

            if name == "validation_analysis.json":
                analysis_files.append(name)
            match = RUN_PATH.match(name)
            if match:
                partition, _geometry_group, geometry, seed_text, filename = match.groups()
                geometry = geometry or "empty"
                seed = int(seed_text)
                key = (partition, geometry, seed)
                record = run_records.setdefault(
                    key,
                    {"partition": partition, "geometry": geometry, "seed": seed, "files": []},
                )
                record["files"].append(filename)
                if filename == "run_metadata.json":
                    try:
                        metadata = json.loads(zf.read(name))
                    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                        metadata_errors.append(f"{name}: invalid JSON ({exc})")
                    else:
                        checks = {
                            "geometry": geometry,
                            "seed": seed,
                            "generated_events_requested": 20000,
                            "geant4_version_number": 1143,
                            "em_option": 4,
                        }
                        for field, expected in checks.items():
                            actual = metadata.get(field)
                            if actual != expected:
                                metadata_errors.append(
                                    f"{name}: {field}={actual!r}, expected {expected!r}"
                                )

    expected_seeds = {
        "training": set(range(202612301, 202612306)),
        "validation": set(range(202612306, 202612309)),
    }
    expected_keys = {
        (partition, geometry, seed)
        for partition, seeds in expected_seeds.items()
        for seed in seeds
        for geometry in EXPECTED_GEOMETRIES
    }
    actual_keys = set(run_records)
    missing_runs = sorted(expected_keys - actual_keys)
    unexpected_runs = sorted(actual_keys - expected_keys)
    missing_run_files = []
    for key, record in run_records.items():
        required = {
            "run.log",
            "run_metadata.json",
            "hits_empty.csv" if key[1] == "empty" else "hits_target.csv",
        }
        absent = required - set(record["files"])
        if absent:
            missing_run_files.append({"run": list(key), "missing": sorted(absent)})

    files.sort(key=lambda item: item["path"])
    runs = sorted(run_records.values(), key=lambda x: (x["partition"], x["seed"], x["geometry"]))
    summary = {
        "archive_file_count": len(files),
        "archive_uncompressed_bytes": sum(item["size_bytes"] for item in files),
        "run_count": len(run_records),
        "run_metadata_count": sum(x["path"].endswith("/run_metadata.json") for x in files),
        "hit_csv_count": sum(x["path"].endswith(".csv") for x in files),
        "run_log_count": sum(x["path"].endswith("/run.log") for x in files),
        "analysis_file_count": len(analysis_files),
        "missing_expected_runs": [list(x) for x in missing_runs],
        "unexpected_runs": [list(x) for x in unexpected_runs],
        "missing_run_files": missing_run_files,
        "metadata_errors": metadata_errors,
        "campaign_structure_pass": not (
            missing_runs or unexpected_runs or missing_run_files or metadata_errors
        )
        and len(run_records) == 40
        and len(analysis_files) == 1,
    }
    return {
        "schema": "geant4-campaign-archive-integrity-1.0",
        "archive": {
            "file_name": PurePosixPath(archive_path).name,
            "size_bytes": archive_size,
            "sha256": archive_hash,
        },
        "summary": summary,
        "runs": runs,
        "files": files,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Geant4 campaign ZIP archive")
    parser.add_argument("--output", required=True, help="Output JSON manifest path")
    parser.add_argument("--expected-archive-sha256", help="Require this ZIP SHA-256")
    args = parser.parse_args()
    try:
        manifest = archive_manifest(args.archive, args.expected_archive_sha256)
    except (OSError, zipfile.BadZipFile, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    with open(args.output, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps(manifest["summary"], indent=2, sort_keys=True))
    return 0 if manifest["summary"]["campaign_structure_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
