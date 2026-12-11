"""Command-line entry points for GyroidMCS."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from gyroidmcs import __version__
from gyroidmcs.geometry.topology import DEFAULT_WELD_TOLERANCES_MM, audit_stl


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
    audit.add_argument(
        "--output",
        type=Path,
        default=None,
        help="optional JSON output path; stdout is used when omitted",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "audit-stl":
            result = audit_stl(args.stl, args.tolerances_mm)
            rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
            if args.output is None:
                sys.stdout.write(rendered)
            else:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(rendered, encoding="utf-8")
                print(f"Wrote {args.output}")
            return 0
    except (OSError, ValueError) as exc:
        parser.exit(2, f"gyroidmcs: error: {exc}\n")

    parser.error(f"unsupported command: {args.command}")
    return 2
