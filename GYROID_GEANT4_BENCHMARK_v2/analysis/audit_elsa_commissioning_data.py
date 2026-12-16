#!/usr/bin/env python3
"""Audit normalized ELSA commissioning CSV tables for trigger/track integrity.

This tool does not parse raw ANEMONE, AIDA-TLU, EUDAQ2 or FE-I4 formats.
It audits three explicitly normalized CSV exports documented in the project:
triggers, time-reference hits and reconstructed tracks. Association is by
trigger ID only; timestamps are retained and validated but never compared
without an independently established clock-offset model.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "elsa-commissioning-audit-1.0"
REQUIRED_COLUMNS = {
    "triggers": ("trigger_id", "timestamp_ns"),
    "time_reference": ("hit_id", "trigger_id", "timestamp_ns"),
    "tracks": (
        "track_id",
        "trigger_id",
        "plane_count",
        "association_status",
        "x0_mm",
        "y0_mm",
    ),
}
ASSOCIATION_STATES = {"associated", "ambiguous", "unassociated"}
DEFAULT_X_LIMIT_MM = 8.0
DEFAULT_Y_LIMIT_MM = 4.0


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_csv(path: Path, table_name: str) -> tuple[list[dict[str, str]], str]:
    required = REQUIRED_COLUMNS[table_name]
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError(f"{table_name}: CSV has no header row")
        raw_fields = reader.fieldnames
        fields = [str(field).strip() if field is not None else "" for field in raw_fields]
        if any(not field for field in fields):
            raise ValueError(f"{table_name}: CSV contains an empty column name")
        if len(fields) != len(set(fields)):
            raise ValueError(f"{table_name}: CSV contains duplicate column names")
        missing = sorted(set(required) - set(fields))
        if missing:
            raise ValueError(
                f"{table_name}: missing required column(s): {', '.join(missing)}"
            )

        rows: list[dict[str, str]] = []
        for line_number, raw_row in enumerate(reader, start=2):
            if None in raw_row:
                raise ValueError(
                    f"{table_name}: row {line_number} has more values than the header"
                )
            row = {
                str(key).strip(): ("" if value is None else str(value).strip())
                for key, value in raw_row.items()
                if key is not None
            }
            if not any(value for value in row.values()):
                continue
            for column in required:
                if column not in row:
                    raise ValueError(
                        f"{table_name}: row {line_number} is missing column {column}"
                    )
            rows.append(row)

    return rows, _sha256(path)


def _required_text(row: dict[str, str], column: str, table: str, row_number: int) -> str:
    value = row.get(column, "").strip()
    if not value:
        raise ValueError(f"{table}: row {row_number} has an empty {column}")
    return value


def _timestamp_ns(value: str, table: str, row_number: int) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{table}: row {row_number} has a non-numeric timestamp_ns"
        ) from exc
    if not math.isfinite(parsed):
        raise ValueError(f"{table}: row {row_number} has a non-finite timestamp_ns")
    return parsed


def _optional_coordinate(
    value: str, column: str, row_number: int
) -> float | None:
    if not value.strip():
        return None
    try:
        parsed = float(value)
    except ValueError as exc:
        raise ValueError(
            f"tracks: row {row_number} has a non-numeric {column}"
        ) from exc
    if not math.isfinite(parsed):
        raise ValueError(f"tracks: row {row_number} has a non-finite {column}")
    return parsed


def _duplicates(values: list[str]) -> tuple[set[str], int]:
    counts = Counter(values)
    duplicate_ids = {value for value, count in counts.items() if count > 1}
    duplicate_rows = sum(count for count in counts.values() if count > 1)
    return duplicate_ids, duplicate_rows


def _append_count_warning(warnings: list[str], count: int, message: str) -> None:
    if count:
        warnings.append(f"{count} {message}")


def _warning_list(integrity: dict[str, Any], metrics: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    _append_count_warning(
        warnings, integrity["duplicate_trigger_id_values"],
        "trigger ID value(s) occur more than once; affected tracks are not uniquely associated.",
    )
    _append_count_warning(
        warnings, integrity["duplicate_time_reference_hit_id_values"],
        "time-reference hit ID value(s) are duplicated and excluded from valid references.",
    )
    _append_count_warning(
        warnings, integrity["orphan_time_reference_hits"],
        "time-reference hit(s) refer to unknown trigger IDs.",
    )
    _append_count_warning(
        warnings, integrity["time_reference_hits_on_duplicated_trigger_ids"],
        "time-reference hit(s) refer to duplicated trigger IDs.",
    )
    _append_count_warning(
        warnings, metrics["duplicate_track_id_values"],
        "track ID value(s) are duplicated; all rows carrying those IDs are excluded.",
    )
    _append_count_warning(
        warnings, integrity["triggers_without_time_reference"],
        "unique trigger ID(s) have no valid time-reference hit.",
    )
    _append_count_warning(
        warnings, metrics["associated_tracks_with_unknown_trigger"],
        "associated track(s) reference unknown trigger IDs.",
    )
    _append_count_warning(
        warnings, metrics["associated_tracks_with_duplicated_trigger_id"],
        "associated track(s) reference duplicated trigger IDs.",
    )
    _append_count_warning(
        warnings, metrics["associated_tracks_missing_trigger_id"],
        "track(s) are marked associated but have no trigger ID.",
    )
    _append_count_warning(
        warnings, metrics["associated_tracks_missing_time_reference"],
        "associated track(s) reference triggers with no valid time-reference hit.",
    )
    _append_count_warning(
        warnings, metrics["ambiguous_tracks"],
        "track candidate(s) are explicitly marked ambiguous.",
    )
    _append_count_warning(
        warnings, metrics["unassociated_tracks"],
        "track candidate(s) are explicitly unassociated.",
    )
    _append_count_warning(
        warnings, metrics["incomplete_track_candidates"],
        "unique track candidate(s) have fewer than six associated planes.",
    )
    _append_count_warning(
        warnings, metrics["complete_six_plane_tracks_missing_intercept"],
        "otherwise associated complete tracks are missing x0_mm or y0_mm.",
    )
    if not metrics["unique_track_ids"]:
        warnings.append(
            "No unique reconstructed track records were available for an "
            "efficiency or usable-rate estimate."
        )
    if not integrity["unique_trigger_ids"]:
        warnings.append(
            "No unique trigger IDs were available; no associated track can "
            "be validated against a trigger."
        )
    return warnings

def audit_commissioning_tables(
    triggers_csv: Path,
    time_reference_csv: Path,
    tracks_csv: Path,
    *,
    acquisition_seconds: float | None = None,
    x_limit_mm: float = DEFAULT_X_LIMIT_MM,
    y_limit_mm: float = DEFAULT_Y_LIMIT_MM,
) -> dict[str, Any]:
    """Audit the three normalized tables and return a JSON-serializable report."""
    for name, value in (("x_limit_mm", x_limit_mm), ("y_limit_mm", y_limit_mm)):
        if not math.isfinite(float(value)) or float(value) <= 0:
            raise ValueError(f"{name} must be finite and positive")
    if acquisition_seconds is not None:
        if not math.isfinite(float(acquisition_seconds)) or float(acquisition_seconds) <= 0:
            raise ValueError("acquisition_seconds must be finite and positive")

    trigger_rows, trigger_hash = _read_csv(Path(triggers_csv), "triggers")
    time_rows, time_hash = _read_csv(Path(time_reference_csv), "time_reference")
    track_rows, track_hash = _read_csv(Path(tracks_csv), "tracks")

    trigger_ids: list[str] = []
    for line_number, row in enumerate(trigger_rows, start=2):
        trigger_id = _required_text(row, "trigger_id", "triggers", line_number)
        _timestamp_ns(row["timestamp_ns"], "triggers", line_number)
        trigger_ids.append(trigger_id)

    duplicate_trigger_ids, duplicate_trigger_rows = _duplicates(trigger_ids)
    trigger_counts = Counter(trigger_ids)
    unique_trigger_ids = {
        trigger_id for trigger_id, count in trigger_counts.items() if count == 1
    }
    all_trigger_ids = set(trigger_counts)

    reference_hit_ids: list[str] = []
    parsed_reference_rows: list[dict[str, str]] = []
    for line_number, row in enumerate(time_rows, start=2):
        hit_id = _required_text(row, "hit_id", "time_reference", line_number)
        _required_text(row, "trigger_id", "time_reference", line_number)
        _timestamp_ns(row["timestamp_ns"], "time_reference", line_number)
        reference_hit_ids.append(hit_id)
        parsed_reference_rows.append(row)

    duplicate_reference_hit_ids, duplicate_reference_rows = _duplicates(
        reference_hit_ids
    )
    reference_hit_counts = Counter(reference_hit_ids)

    valid_reference_hits = 0
    orphan_reference_hits = 0
    reference_hits_on_duplicated_triggers = 0
    reference_hits_by_trigger: Counter[str] = Counter()

    for row in parsed_reference_rows:
        hit_id = row["hit_id"]
        trigger_id = row["trigger_id"]
        if reference_hit_counts[hit_id] > 1:
            continue
        if trigger_id in duplicate_trigger_ids:
            reference_hits_on_duplicated_triggers += 1
            continue
        if trigger_id not in all_trigger_ids:
            orphan_reference_hits += 1
            continue
        if trigger_id not in unique_trigger_ids:
            continue
        valid_reference_hits += 1
        reference_hits_by_trigger[trigger_id] += 1

    triggers_without_reference = len(
        unique_trigger_ids - set(reference_hits_by_trigger)
    )
    triggers_with_multiple_reference_hits = sum(
        count > 1 for count in reference_hits_by_trigger.values()
    )

    track_ids: list[str] = []
    parsed_track_rows: list[dict[str, Any]] = []
    for line_number, row in enumerate(track_rows, start=2):
        track_id = _required_text(row, "track_id", "tracks", line_number)
        status = _required_text(
            row, "association_status", "tracks", line_number
        ).lower()
        if status not in ASSOCIATION_STATES:
            raise ValueError(
                f"tracks: row {line_number} has association_status {status!r}; "
                f"expected one of {sorted(ASSOCIATION_STATES)}"
            )
        try:
            plane_count = int(row["plane_count"])
        except ValueError as exc:
            raise ValueError(
                f"tracks: row {line_number} has a non-integer plane_count"
            ) from exc
        if not 0 <= plane_count <= 6:
            raise ValueError(
                f"tracks: row {line_number} plane_count must be between 0 and 6"
            )
        trigger_id = row["trigger_id"].strip()
        x0 = _optional_coordinate(row["x0_mm"], "x0_mm", line_number)
        y0 = _optional_coordinate(row["y0_mm"], "y0_mm", line_number)
        track_ids.append(track_id)
        parsed_track_rows.append(
            {
                "track_id": track_id,
                "trigger_id": trigger_id,
                "plane_count": plane_count,
                "association_status": status,
                "x0_mm": x0,
                "y0_mm": y0,
            }
        )

    duplicate_track_ids, duplicate_track_rows = _duplicates(track_ids)
    track_id_counts = Counter(track_ids)
    unique_tracks = [
        row
        for row in parsed_track_rows
        if track_id_counts[row["track_id"]] == 1
    ]

    status_counts: Counter[str] = Counter()
    incomplete_tracks = 0
    complete_tracks = 0
    assoc_valid = 0
    assoc_valid_complete = 0
    assoc_missing_trigger = 0
    assoc_unknown_trigger = 0
    assoc_duplicate_trigger = 0
    assoc_missing_reference = 0
    ambiguous_tracks = 0
    unassociated_tracks = 0
    complete_usable = 0
    complete_outside_window = 0
    complete_missing_intercept = 0
    complete_association_failures: Counter[str] = Counter()

    for row in unique_tracks:
        status = row["association_status"]
        trigger_id = row["trigger_id"]
        plane_count = row["plane_count"]
        status_counts[status] += 1

        if plane_count == 6:
            complete_tracks += 1
        else:
            incomplete_tracks += 1

        association_valid = False
        if status == "ambiguous":
            ambiguous_tracks += 1
            if plane_count == 6:
                complete_association_failures["ambiguous"] += 1
        elif status == "unassociated":
            unassociated_tracks += 1
            if plane_count == 6:
                complete_association_failures["unassociated"] += 1
        elif not trigger_id:
            assoc_missing_trigger += 1
            if plane_count == 6:
                complete_association_failures["missing_trigger_id"] += 1
        elif trigger_id in duplicate_trigger_ids:
            assoc_duplicate_trigger += 1
            if plane_count == 6:
                complete_association_failures["duplicated_trigger_id"] += 1
        elif trigger_id not in unique_trigger_ids:
            assoc_unknown_trigger += 1
            if plane_count == 6:
                complete_association_failures["unknown_trigger_id"] += 1
        elif reference_hits_by_trigger.get(trigger_id, 0) == 0:
            assoc_missing_reference += 1
            if plane_count == 6:
                complete_association_failures["missing_time_reference"] += 1
        else:
            assoc_valid += 1
            association_valid = True
            if plane_count == 6:
                assoc_valid_complete += 1

        if plane_count == 6 and association_valid:
            x0 = row["x0_mm"]
            y0 = row["y0_mm"]
            if x0 is None or y0 is None:
                complete_missing_intercept += 1
            elif abs(x0) <= x_limit_mm and abs(y0) <= y_limit_mm:
                complete_usable += 1
            else:
                complete_outside_window += 1

    metrics: dict[str, Any] = {
        "unique_track_ids": len(unique_tracks),
        "duplicate_track_id_values": len(duplicate_track_ids),
        "duplicate_track_rows_excluded": duplicate_track_rows,
        "association_status_counts": {
            state: int(status_counts.get(state, 0))
            for state in sorted(ASSOCIATION_STATES)
        },
        "ambiguous_tracks": ambiguous_tracks,
        "unassociated_tracks": unassociated_tracks,
        "incomplete_track_candidates": incomplete_tracks,
        "complete_six_plane_track_candidates": complete_tracks,
        "associated_tracks_with_valid_trigger_and_time_reference": assoc_valid,
        "associated_complete_six_plane_tracks": assoc_valid_complete,
        "associated_tracks_missing_trigger_id": assoc_missing_trigger,
        "associated_tracks_with_unknown_trigger": assoc_unknown_trigger,
        "associated_tracks_with_duplicated_trigger_id": assoc_duplicate_trigger,
        "associated_tracks_missing_time_reference": assoc_missing_reference,
        "complete_six_plane_association_failures": dict(complete_association_failures),
        "complete_six_plane_tracks_missing_intercept": complete_missing_intercept,
        "complete_six_plane_tracks_outside_analysis_window": complete_outside_window,
        "analysis_usable_unique_complete_six_plane_tracks": complete_usable,
    }
    if acquisition_seconds is None:
        rates = None
    else:
        rates = {
            "acquisition_seconds": float(acquisition_seconds),
            "associated_complete_six_plane_tracks_per_second": (
                assoc_valid_complete / float(acquisition_seconds)
            ),
            "analysis_usable_tracks_per_second": (
                complete_usable / float(acquisition_seconds)
            ),
        }

    integrity: dict[str, Any] = {
        "duplicate_trigger_id_values": len(duplicate_trigger_ids),
        "duplicate_trigger_rows_excluded_from_unique_id_set": duplicate_trigger_rows,
        "unique_trigger_ids": len(unique_trigger_ids),
        "duplicate_time_reference_hit_id_values": len(
            duplicate_reference_hit_ids
        ),
        "duplicate_time_reference_rows_excluded": duplicate_reference_rows,
        "valid_time_reference_hits": valid_reference_hits,
        "orphan_time_reference_hits": orphan_reference_hits,
        "time_reference_hits_on_duplicated_trigger_ids": (
            reference_hits_on_duplicated_triggers
        ),
        "triggers_without_time_reference": triggers_without_reference,
        "triggers_with_multiple_time_reference_hits": (
            triggers_with_multiple_reference_hits
        ),
    }

    warnings = _warning_list(integrity, metrics)
    return {
        "schema": SCHEMA_VERSION,
        "status": "audit_completed_with_warnings" if warnings else "audit_completed",
        "input_files": {
            "triggers": {
                "path": str(Path(triggers_csv)),
                "rows": len(trigger_rows),
                "sha256": trigger_hash,
            },
            "time_reference": {
                "path": str(Path(time_reference_csv)),
                "rows": len(time_rows),
                "sha256": time_hash,
            },
            "tracks": {
                "path": str(Path(tracks_csv)),
                "rows": len(track_rows),
                "sha256": track_hash,
            },
        },
        "configuration": {
            "required_plane_count": 6,
            "analysis_window_inclusive": {
                "x0_abs_max_mm": float(x_limit_mm),
                "y0_abs_max_mm": float(y_limit_mm),
            },
            "association_key": "trigger_id",
            "acquisition_seconds": (
                None if acquisition_seconds is None else float(acquisition_seconds)
            ),
        },
        "row_counts": {
            "trigger_rows": len(trigger_rows),
            "time_reference_rows": len(time_rows),
            "track_rows": len(track_rows),
        },
        "integrity": integrity,
        "metrics": metrics,
        "rates": rates,
        "warnings": warnings,
        "method_limits": [
            (
                "This tool audits normalized CSV exports; it does not parse raw ANEMONE, AIDA-TLU, "
                "EUDAQ2 or FE-I4/ITkPix binary formats."
            ),
            (
                "Association is evaluated only from the supplied trigger_id. Timestamps are validated "
                "as finite numbers but are not compared or used for association."
            ),
            (
                "AIDA trigger-ID association is not independently validated by this tool; the supplied "
                "association_status must come from documented reconstruction/event-building software."
            ),
            (
                "Multiple unique time-reference hits per trigger are allowed and counted; the tool does "
                "not determine whether they represent one or several physical tracks."
            ),
            (
                "Duplicate trigger, hit and track IDs are integrity defects. Duplicate track-ID rows are "
                "excluded from track metrics; duplicated trigger/hit IDs are not valid references."
            ),
            (
                "The analysis-usable count applies only the fixed inclusive incoming-intercept window; "
                "it applies no additional track-quality or detector-efficiency cuts."
            ),
            (
                "No pass/fail threshold is imposed. The report quantifies data integrity and usable-track "
                "counts but does not certify the facility setup."
            ),
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--triggers", type=Path, required=True)
    parser.add_argument("--time-reference", type=Path, required=True)
    parser.add_argument("--tracks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--acquisition-seconds", type=float, default=None)
    parser.add_argument("--x-limit-mm", type=float, default=DEFAULT_X_LIMIT_MM)
    parser.add_argument("--y-limit-mm", type=float, default=DEFAULT_Y_LIMIT_MM)
    args = parser.parse_args(argv)

    try:
        report = audit_commissioning_tables(
            args.triggers,
            args.time_reference,
            args.tracks,
            acquisition_seconds=args.acquisition_seconds,
            x_limit_mm=args.x_limit_mm,
            y_limit_mm=args.y_limit_mm,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError) as exc:
        print(f"ELSA commissioning audit failed: {exc}", file=sys.stderr)
        return 2

    print(
        json.dumps(
            {
                "status": report["status"],
                "triggers": report["row_counts"]["trigger_rows"],
                "time_reference_hits": report["row_counts"]["time_reference_rows"],
                "tracks": report["row_counts"]["track_rows"],
                "analysis_usable_tracks": report["metrics"][
                    "analysis_usable_unique_complete_six_plane_tracks"
                ],
                "warnings": len(report["warnings"]),
                "output": str(args.output),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
