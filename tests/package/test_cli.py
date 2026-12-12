import hashlib
import json
import struct

import numpy as np

from gyroidmcs.cli import main


PAIR_NAMES = ["A_vs_B", "A_vs_C"]


def make_row(x, distances, seed):
    return {
        "tilt_x_deg": x,
        "tilt_y_deg": 0.0,
        "seed": seed,
        "pairwise_separation": {
            pair: {"combined_distance": float(value)}
            for pair, value in zip(PAIR_NAMES, distances)
        },
    }


def write_tetra_stl(path):
    a = np.array([0.0, 0.0, 0.0])
    b = np.array([1.0, 0.0, 0.0])
    c = np.array([0.0, 1.0, 0.0])
    d = np.array([0.0, 0.0, 1.0])
    triangles = np.array(
        [
            [a, c, b],
            [a, b, d],
            [a, d, c],
            [b, c, d],
        ],
        dtype=np.float32,
    )
    with path.open("wb") as handle:
        handle.write(b"gyroidmcs cli fixture".ljust(80, b"\0"))
        handle.write(struct.pack("<I", len(triangles)))
        for tri in triangles:
            handle.write(struct.pack("<12fH", 0, 0, 1, *tri.flatten().tolist(), 0))


def test_cli_audit_stl_writes_json_output(tmp_path, capsys, assert_report_matches_schema):
    mesh = tmp_path / "tetra.stl"
    output = tmp_path / "out" / "audit.json"
    write_tetra_stl(mesh)

    assert main(["audit-stl", str(mesh), "--output", str(output)]) == 0
    result = json.loads(output.read_text(encoding="utf-8"))
    assert_report_matches_schema(result, "gyroidmcs-stl-topology-audit-1.0.schema.json")
    assert result["schema"] == "gyroidmcs-stl-topology-audit-1.0"
    assert result["software_version"]
    assert result["evidence_layer"] == "cad"
    assert result["provenance"]["inputs"]["geometry"]["sha256"] == hashlib.sha256(mesh.read_bytes()).hexdigest()
    assert result["triangle_count"] == 4
    assert result["tolerance_sweep"][0]["components"][0]["genus_if_closed_orientable"] == 0
    assert "Wrote" in capsys.readouterr().out


def test_cli_budgeted_view_selection_writes_json_output(tmp_path, capsys, assert_report_matches_schema):
    scan = {
        "orientations": {
            "train": [
                make_row(0.0, [1.0, 3.0], 100),
                make_row(25.0, [3.0, 1.0], 100),
                make_row(0.0, [0.4, 0.4], 100),
            ],
            "held_out": [
                make_row(0.0, [1.0, 3.0], 200),
                make_row(25.0, [3.0, 1.0], 200),
                make_row(0.0, [0.4, 0.4], 200),
            ],
        }
    }
    source = tmp_path / "angle_scan.json"
    output = tmp_path / "reports" / "budgeted.json"
    source.write_text(json.dumps(scan), encoding="utf-8")

    assert main([
        "select-budgeted-views",
        str(source),
        "--candidate-views",
        "2",
        "--output",
        str(output),
    ]) == 0

    result = json.loads(output.read_text(encoding="utf-8"))
    assert_report_matches_schema(result, "gyroidmcs-budgeted-view-selection-1.0.schema.json")
    assert result["schema"] == "gyroidmcs-budgeted-view-selection-1.0"
    assert result["software_version"]
    assert result["provenance"]["schema"] == "gyroidmcs-cli-provenance-1.0"
    assert result["provenance"]["inputs"]["angle_scan"]["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()
    assert result["active_view_count"] == 2
    assert [row["track_fraction"] for row in result["selected_views"]] == [0.5, 0.5]
    assert "Wrote" in capsys.readouterr().out
