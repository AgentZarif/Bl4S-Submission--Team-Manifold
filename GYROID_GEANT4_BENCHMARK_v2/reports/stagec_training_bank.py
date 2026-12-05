#!/usr/bin/env python3
"""Safely extract and verify the immutable Stage-C training-only data bank."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import zipfile

import stagec_campaign as campaign


def extract_verified_archive(archive_path: Path, output_dir: Path, source_kind: str) -> dict:
    """Extract only training/ and verify all 75 files against the pinned baseline."""
    archive_sha256 = campaign.sha256_file(archive_path)
    if source_kind == "original" and archive_sha256 != campaign.EXPECTED_ARCHIVE_SHA256:
        raise ValueError(
            "Original Stage-B archive SHA-256 mismatch: "
            f"{archive_sha256} != {campaign.EXPECTED_ARCHIVE_SHA256}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    training_root = output_dir / "training"
    audit_member = None

    with zipfile.ZipFile(archive_path) as source:
        bad_member = source.testzip()
        if bad_member is not None:
            raise ValueError(f"Corrupt ZIP member: {bad_member}")

        members = [
            member for member in source.infolist()
            if member.filename.startswith("training/") and not member.is_dir()
        ]
        if len(members) != 75:
            raise ValueError(f"Expected exactly 75 training products, found {len(members)}")

        names = set()
        for member in members:
            relative = Path(member.filename)
            if relative.is_absolute() or ".." in relative.parts or relative.parts[0] != "training":
                raise ValueError(f"Unsafe training archive path: {member.filename}")
            if member.filename in names:
                raise ValueError(f"Duplicate training archive member: {member.filename}")
            names.add(member.filename)

            target = output_dir / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with source.open(member, "r") as source_stream, target.open("wb") as target_stream:
                while True:
                    chunk = source_stream.read(1024 * 1024)
                    if not chunk:
                        break
                    target_stream.write(chunk)

        try:
            audit_member = source.getinfo("training_bank_audit.json")
        except KeyError:
            audit_member = None

        if source_kind == "mirror":
            if audit_member is None or audit_member.is_dir():
                raise ValueError("Mirror archive is missing training_bank_audit.json")
            expected_audit = json.loads(source.read(audit_member).decode("utf-8"))
        else:
            expected_audit = None

    audit = campaign.verify_pinned_training_bank(training_root)
    if expected_audit is not None and expected_audit != audit:
        raise ValueError("Mirror audit does not match the extracted training bank")

    campaign.write_json(output_dir / "training_bank_audit.json", audit)
    return {
        "source_kind": source_kind,
        "archive_sha256": archive_sha256,
        "verified_metadata_files": audit["verified_metadata_files"],
        "verified_data_products": audit["verified_data_products"],
        "training_file_digest": campaign.training_bank_file_hash_digest(
            audit["per_file_sha256"]
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--source-kind", choices=("original", "mirror"), required=True)
    args = parser.parse_args()

    result = extract_verified_archive(args.archive, args.output_dir, args.source_kind)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
