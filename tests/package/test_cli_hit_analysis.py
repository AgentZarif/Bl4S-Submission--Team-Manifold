import csv
import hashlib
import json


from gyroidmcs.cli import main

PLANE_Z = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)
HEADER = [
    "event",
    "plane",
    "x_mm",
    "y_mm",
    "target_path_mm",
    "truth_tx_mrad",
    "truth_ty_mrad",
]


def write_hit_file(path, *, n_events=24, angular_scale=0.2, position_scale=0.001):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADER)
        writer.writeheader()
        for event in range(n_events):
            x0 = 0.1 + (event % 3) * 0.01
            y0 = -0.1 + (event % 2) * 0.01
            tx_up = 0.0002
            ty_up = -0.0001
            dtx = ((event % 7) - 3) * angular_scale / 1000.0
            dty = ((event % 5) - 2) * angular_scale / 1000.0
            dx_exit = (event - n_events / 2) * position_scale
            dy_exit = (n_events / 2 - event) * position_scale * 0.7
            for plane, z in enumerate(PLANE_Z):
                if plane < 3:
                    x = x0 + tx_up * z
                    y = y0 + ty_up * z
                else:
                    x = x0 + dx_exit + (tx_up + dtx) * (z - 8.0)
                    y = y0 + dy_exit + (ty_up + dty) * (z - 8.0)
                writer.writerow(
                    {
                        "event": str(event),
                        "plane": str(plane),
                        "x_mm": f"{x:.12g}",
                        "y_mm": f"{y:.12g}",
                        "target_path_mm": "deliberately-not-numeric",
                        "truth_tx_mrad": "not-used",
                        "truth_ty_mrad": "not-used",
                    }
                )


def test_cli_analyze_hits_writes_covariance_maps_and_provenance(tmp_path, capsys, assert_report_matches_schema):
    target = tmp_path / "target.csv"
    empty = tmp_path / "empty.csv"
    output = tmp_path / "reports" / "hit-analysis.json"
    write_hit_file(target, angular_scale=0.3)
    write_hit_file(empty, angular_scale=0.15, position_scale=0.0005)

    assert main(
        [
            "analyze-hits",
            str(target),
            "--empty-csv",
            str(empty),
            "--evidence-layer",
            "simulation",
            "--min-tracks-per-cell",
            "10",
            "--output",
            str(output),
        ]
    ) == 0

    report = json.loads(output.read_text(encoding="utf-8"))
    assert_report_matches_schema(report, "gyroidmcs-hit-only-analysis-1.0.schema.json")
    assert report["schema"] == "gyroidmcs-hit-only-analysis-1.0"
    assert report["software_version"]
    assert report["provenance"]["software"]["name"] == "gyroidmcs"
    assert report["evidence_layer"] == "simulation"
    assert report["target_track_count"] == 24
    assert report["empty_track_count"] == 24
    assert report["target_reconstruction_audit"]["truth_and_cad_columns_used"] is False
    assert report["target_reconstruction_audit"]["columns_used"] == [
        "event",
        "plane",
        "x_mm",
        "y_mm",
    ]
    assert report["provenance"]["inputs"]["target_hits"]["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()
    assert report["provenance"]["inputs"]["empty_hits"]["sha256"] == hashlib.sha256(empty.read_bytes()).hexdigest()
    assert report["difference_audit"]["valid_cell_count"] >= 1
    assert "var_dx_exit_mm2" in report["target_minus_empty_covariance_maps"]
    assert "Wrote" in capsys.readouterr().out


def test_cli_analyze_hits_rejects_nonexistent_empty_reference(tmp_path):
    target = tmp_path / "target.csv"
    write_hit_file(target)
    try:
        main(
            [
                "analyze-hits",
                str(target),
                "--empty-csv",
                str(tmp_path / "missing.csv"),
                "--evidence-layer",
                "measurement",
            ]
        )
    except SystemExit as exc:
        assert exc.code == 2
    else:
        raise AssertionError("missing empty-reference file should fail")
