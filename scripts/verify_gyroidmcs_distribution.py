#!/usr/bin/env python3
"""Verify built GyroidMCS wheel and sdist contents using only the stdlib."""

from __future__ import annotations

import argparse
import re
import sys
import tarfile
from pathlib import Path
from zipfile import BadZipFile, ZipFile


SCHEMA_NAMES = (
    "gyroidmcs-hit-run-manifest-1.0.schema.json",
    "gyroidmcs-ray-comparison-manifest-1.0.schema.json",
    "gyroidmcs-hit-run-batch-analysis-1.0.schema.json",
    "gyroidmcs-ray-comparison-batch-1.0.schema.json",
    "gyroidmcs-paired-ray-convergence-comparison-1.0.schema.json",
    "gyroidmcs-ray-count-convergence-1.0.schema.json",
    "gyroidmcs-ray-tolerance-sensitivity-1.0.schema.json",
    "gyroidmcs-stl-topology-audit-1.0.schema.json",
    "gyroidmcs-budgeted-view-selection-1.0.schema.json",
    "gyroidmcs-hit-only-analysis-1.0.schema.json",
    "gyroidmcs-straight-ray-beam-analysis-1.0.schema.json",
    "gyroidmcs-factorial-hit-only-analysis-1.0.schema.json",
)


class DistributionAuditError(RuntimeError):
    """Raised when a built archive is missing a required distribution asset."""


def _one_archive(directory: Path, pattern: str) -> Path:
    matches = sorted(directory.glob(pattern))
    if len(matches) != 1:
        raise DistributionAuditError(
            f"expected exactly one {pattern!r} in {directory}, found {len(matches)}"
        )
    return matches[0]


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise DistributionAuditError(message)


def verify_wheel(path: Path, expected_version: str) -> None:
    with ZipFile(path) as archive:
        names = set(archive.namelist())
        missing = [
            f"gyroidmcs/schemas/{name}"
            for name in SCHEMA_NAMES
            if f"gyroidmcs/schemas/{name}" not in names
        ]
        _require(not missing, f"wheel is missing packaged schemas: {missing}")

        metadata_paths = [
            name for name in names
            if re.fullmatch(r"gyroidmcs-[^/]+\.dist-info/METADATA", name)
        ]
        entry_point_paths = [
            name for name in names
            if re.fullmatch(r"gyroidmcs-[^/]+\.dist-info/entry_points\.txt", name)
        ]
        license_paths = [
            name for name in names
            if ".dist-info/" in name and name.rsplit("/", 1)[-1].upper() == "LICENSE"
        ]
        _require(len(metadata_paths) == 1, "wheel must contain one dist-info/METADATA")
        _require(len(entry_point_paths) == 1, "wheel must contain one entry_points.txt")
        _require(bool(license_paths), "wheel must include its MIT license in dist-info")

        metadata = archive.read(metadata_paths[0]).decode("utf-8")
        entry_points = archive.read(entry_point_paths[0]).decode("utf-8")
        license_text = archive.read(sorted(license_paths)[0]).decode("utf-8", errors="replace")
        _require(
            re.search(r"(?m)^Name: gyroidmcs$", metadata) is not None,
            "wheel metadata has the wrong project name",
        )
        _require(
            re.search(rf"(?m)^Version: {re.escape(expected_version)}$", metadata) is not None,
            f"wheel metadata version is not {expected_version}",
        )
        _require(
            "gyroidmcs = gyroidmcs.cli:main" in entry_points,
            "wheel is missing the gyroidmcs console-script entry point",
        )
        _require("MIT License" in license_text, "wheel license file does not identify MIT")


def verify_sdist(path: Path) -> None:
    with tarfile.open(path, mode="r:gz") as archive:
        names = {member.name.replace("\\", "/") for member in archive.getmembers()}
        schemas = [
            name for name in names
            if "/src/gyroidmcs/schemas/" in name and name.endswith(".schema.json")
        ]
        missing = [
            name for name in SCHEMA_NAMES
            if not any(path_name.endswith(f"/src/gyroidmcs/schemas/{name}") for path_name in schemas)
        ]
        _require(not missing, f"sdist is missing packaged schemas: {missing}")
        _require(
            any(name.endswith("/LICENSE") or name == "LICENSE" for name in names),
            "sdist is missing LICENSE",
        )
        _require(
            any(name.endswith("/pyproject.toml") or name == "pyproject.toml" for name in names),
            "sdist is missing pyproject.toml",
        )
        _require(
            any(name.endswith("/src/gyroidmcs/README.md") for name in names),
            "sdist is missing the package README",
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist-dir", type=Path, default=Path("dist"))
    parser.add_argument("--expected-version", default="0.1.0")
    args = parser.parse_args()

    try:
        wheel = _one_archive(args.dist_dir, "*.whl")
        sdist = _one_archive(args.dist_dir, "*.tar.gz")
        verify_wheel(wheel, args.expected_version)
        verify_sdist(sdist)
    except (OSError, ValueError, BadZipFile, tarfile.TarError, DistributionAuditError) as exc:
        print(f"distribution audit failed: {exc}", file=sys.stderr)
        return 1

    print(f"Verified wheel: {wheel.name}")
    print(f"Verified sdist: {sdist.name}")
    print(f"Verified schema resources in both archives: {len(SCHEMA_NAMES)}")
    print("Wheel metadata, CLI entry point and MIT license are present.")
    print("Sdist project metadata, package README and MIT license are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
