#!/usr/bin/env python3
"""Paginate and select the immutable Stage-C training-bank Actions artifact."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ORIGINAL_ARTIFACT_ID = 15634677038
MIRROR_ARTIFACT_NAME = "stagec-pinned-training-bank"
PAGE_SIZE = 100


def combine_artifact_pages(pages: list[dict[str, Any]]) -> dict[str, Any]:
    """Merge GitHub Actions artifact-list pages and verify pagination completeness."""
    if not pages:
        raise ValueError("at least one artifact page is required")

    total_counts = {
        int(page["total_count"])
        for page in pages
        if "total_count" in page
    }
    if len(total_counts) > 1:
        raise ValueError("artifact pages report inconsistent total_count values")

    merged: dict[int, dict[str, Any]] = {}
    for page_number, page in enumerate(pages, start=1):
        rows = page.get("artifacts")
        if not isinstance(rows, list):
            raise ValueError(f"artifact page {page_number} has no artifacts array")
        if len(rows) > PAGE_SIZE:
            raise ValueError(f"artifact page {page_number} exceeds the configured page size")

        for artifact in rows:
            if not isinstance(artifact, dict) or "id" not in artifact:
                raise ValueError(f"artifact page {page_number} contains an invalid record")
            artifact_id = int(artifact["id"])
            if artifact_id in merged:
                if merged[artifact_id] != artifact:
                    raise ValueError(f"artifact ID {artifact_id} appears with conflicting metadata")
                continue
            merged[artifact_id] = artifact

    total_count = next(iter(total_counts)) if total_counts else len(merged)
    if len(merged) != total_count:
        raise ValueError(
            f"artifact pagination incomplete: merged {len(merged)} of {total_count} records"
        )

    return {
        "total_count": total_count,
        "artifacts": sorted(
            merged.values(),
            key=lambda item: (
                item.get("created_at", ""),
                int(item["id"]),
            ),
            reverse=True,
        ),
    }


def select_training_artifact(
    artifacts: list[dict[str, Any]],
    *,
    mode: str,
) -> tuple[dict[str, Any], str]:
    """Select a pinned source with an explicit preference and expiry check.

    Preflight mode prefers the newest verified mirror, falling back to the
    original source archive. Mirror mode prefers the original source archive,
    falling back to the newest verified mirror.
    """
    if mode not in {"preflight", "mirror"}:
        raise ValueError("mode must be 'preflight' or 'mirror'")

    valid = [
        artifact
        for artifact in artifacts
        if not artifact.get("expired", False)
    ]
    mirrors = [
        artifact
        for artifact in valid
        if artifact.get("name") == MIRROR_ARTIFACT_NAME
    ]
    mirrors.sort(
        key=lambda item: (item.get("created_at", ""), int(item["id"])),
        reverse=True,
    )
    original = next(
        (
            artifact
            for artifact in valid
            if int(artifact["id"]) == ORIGINAL_ARTIFACT_ID
        ),
        None,
    )

    if mode == "preflight":
        if mirrors:
            return mirrors[0], "mirror"
        if original is not None:
            return original, "original"
    else:
        if original is not None:
            return original, "original"
        if mirrors:
            return mirrors[0], "mirror"

    raise RuntimeError(
        "No valid Stage-C training-bank mirror or original Stage-B source artifact is available."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    combine = commands.add_parser("combine")
    combine.add_argument("--pages-dir", type=Path, required=True)
    combine.add_argument("--output", type=Path, required=True)

    select = commands.add_parser("select")
    select.add_argument("--input", type=Path, required=True)
    select.add_argument("--mode", choices=("preflight", "mirror"), required=True)
    select.add_argument("--github-output", type=Path, default=None)
    select.add_argument("--source-record", type=Path, default=None)

    args = parser.parse_args()
    if args.command == "combine":
        page_paths = sorted(args.pages_dir.glob("page-*.json"))
        pages = [json.loads(path.read_text(encoding="utf-8")) for path in page_paths]
        combined = combine_artifact_pages(pages)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(combined, indent=2) + "\n", encoding="utf-8")
        print(
            json.dumps(
                {"page_count": len(pages), "artifact_count": combined["total_count"]},
                indent=2,
            )
        )
        return

    document = json.loads(args.input.read_text(encoding="utf-8"))
    artifact, source_kind = select_training_artifact(
        document.get("artifacts", []),
        mode=args.mode,
    )
    record = {
        "artifact_id": int(artifact["id"]),
        "artifact_name": artifact.get("name"),
        "source_kind": source_kind,
        "created_at": artifact.get("created_at"),
        "expires_at": artifact.get("expires_at"),
    }
    if args.github_output is not None:
        args.github_output.parent.mkdir(parents=True, exist_ok=True)
        with args.github_output.open("a", encoding="utf-8") as output:
            output.write(f"artifact_id={record['artifact_id']}\n")
            output.write(f"source_kind={record['source_kind']}\n")
    if args.source_record is not None:
        args.source_record.parent.mkdir(parents=True, exist_ok=True)
        args.source_record.write_text(
            json.dumps(record, indent=2) + "\n",
            encoding="utf-8",
        )
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
