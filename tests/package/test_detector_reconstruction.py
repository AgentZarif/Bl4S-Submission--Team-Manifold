import csv

import numpy as np
import pytest

from gyroidmcs.detector.reconstruction import (
    HitSchemaError,
    reconstruct_hit_only_csv,
)

PLANE_Z = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)


def event_rows(
    event_id,
    *,
    x0,
    y0,
    tx_up,
    ty_up,
    dtx_mrad,
    dty_mrad,
    dx_exit,
    dy_exit,
    missing_plane=None,
):
    rows = []
    tx_down = tx_up + dtx_mrad / 1000.0
    ty_down = ty_up + dty_mrad / 1000.0
    x_exit = x0 + tx_up * 8.0 + dx_exit
    y_exit = y0 + ty_up * 8.0 + dy_exit

    for plane, z in enumerate(PLANE_Z):
        if plane == missing_plane:
            continue
        if plane < 3:
            x = x0 + tx_up * z
            y = y0 + ty_up * z
        else:
            x = x_exit + tx_down * (z - 8.0)
            y = y_exit + ty_down * (z - 8.0)
        rows.append(
            {
                "event": str(event_id),
                "plane": str(plane),
                "x_mm": f"{x:.12g}",
                "y_mm": f"{y:.12g}",
                "target_path_mm": "not-a-number-and-not-used",
                "truth_tx_mrad": "truth-is-not-used",
                "truth_ty_mrad": "truth-is-not-used",
            }
        )
    return rows


def write_csv(path, rows, header=None):
    if header is None:
        header = [
            "event",
            "plane",
            "x_mm",
            "y_mm",
            "target_path_mm",
            "truth_tx_mrad",
            "truth_ty_mrad",
        ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)


def test_reconstructs_known_six_plane_hit_tracks_without_truth_columns(tmp_path):
    rows = []
    rows += event_rows(
        100,
        x0=1.0,
        y0=-1.0,
        tx_up=0.001,
        ty_up=0.002,
        dtx_mrad=0.5,
        dty_mrad=-1.0,
        dx_exit=0.2,
        dy_exit=-0.1,
    )
    rows += event_rows(
        101,
        x0=-2.0,
        y0=0.5,
        tx_up=-0.0005,
        ty_up=0.0002,
        dtx_mrad=0.0,
        dty_mrad=0.0,
        dx_exit=0.0,
        dy_exit=0.0,
    )
    rows += event_rows(
        102,
        x0=0.0,
        y0=0.0,
        tx_up=0.0,
        ty_up=0.0,
        dtx_mrad=0.1,
        dty_mrad=0.1,
        dx_exit=0.0,
        dy_exit=0.0,
        missing_plane=4,
    )
    rows += event_rows(
        103,
        x0=9.5,
        y0=0.0,
        tx_up=0.0,
        ty_up=0.0,
        dtx_mrad=0.0,
        dty_mrad=0.0,
        dx_exit=0.0,
        dy_exit=0.0,
    )
    path = tmp_path / "hits.csv"
    write_csv(path, rows)

    batch = reconstruct_hit_only_csv(path)
    assert batch.features.shape == (2, 6)
    assert batch.event_ids == ("100", "101")

    np.testing.assert_allclose(
        batch.features[0],
        [1.0, -1.0, 0.2, -0.1, 0.5, -1.0],
        atol=1.0e-9,
    )
    np.testing.assert_allclose(
        batch.features[1],
        [-2.0, 0.5, 0.0, 0.0, 0.0, 0.0],
        atol=1.0e-9,
    )

    audit = batch.audit
    assert audit["complete_six_plane_tracks"] == 3
    assert audit["incomplete_events_skipped"] == 1
    assert audit["complete_tracks_outside_analysis_window"] == 1
    assert audit["tracks_retained_in_analysis_window"] == 2
    assert audit["columns_used"] == ["event", "plane", "x_mm", "y_mm"]
    assert audit["truth_and_cad_columns_used"] is False
    assert audit["ignored_known_truth_or_path_columns"] == [
        "target_path_mm",
        "truth_tx_mrad",
        "truth_ty_mrad",
    ]


def test_duplicate_event_plane_rows_fail_by_default(tmp_path):
    rows = event_rows(
        1,
        x0=0.0,
        y0=0.0,
        tx_up=0.0,
        ty_up=0.0,
        dtx_mrad=0.0,
        dty_mrad=0.0,
        dx_exit=0.0,
        dy_exit=0.0,
    )
    rows.append(dict(rows[0]))
    path = tmp_path / "duplicate.csv"
    write_csv(path, rows)

    with pytest.raises(HitSchemaError, match="duplicate event/plane"):
        reconstruct_hit_only_csv(path)


def test_duplicate_first_policy_is_explicit_and_audited(tmp_path):
    rows = event_rows(
        1,
        x0=0.0,
        y0=0.0,
        tx_up=0.0,
        ty_up=0.0,
        dtx_mrad=0.0,
        dty_mrad=0.0,
        dx_exit=0.0,
        dy_exit=0.0,
    )
    rows.append(dict(rows[0]))
    path = tmp_path / "duplicate-first.csv"
    write_csv(path, rows)

    batch = reconstruct_hit_only_csv(path, duplicate_policy="first")
    assert batch.features.shape == (1, 6)
    assert batch.audit["duplicate_event_plane_rows"] == 1
    assert batch.audit["duplicate_policy"] == "first"


def test_required_columns_are_checked(tmp_path):
    path = tmp_path / "missing.csv"
    write_csv(
        path,
        [{"event": "1", "plane": "0", "x_mm": "0", "truth": "unused"}],
        header=["event", "plane", "x_mm", "truth"],
    )
    with pytest.raises(HitSchemaError, match="missing required columns"):
        reconstruct_hit_only_csv(path)


def test_malformed_hit_coordinates_fail(tmp_path):
    rows = event_rows(
        1,
        x0=0.0,
        y0=0.0,
        tx_up=0.0,
        ty_up=0.0,
        dtx_mrad=0.0,
        dty_mrad=0.0,
        dx_exit=0.0,
        dy_exit=0.0,
    )
    rows[0]["x_mm"] = "NaN"
    path = tmp_path / "nan.csv"
    write_csv(path, rows)
    with pytest.raises(HitSchemaError, match="must be finite"):
        reconstruct_hit_only_csv(path)


def test_target_registration_changes_spatial_coordinates_not_angles(tmp_path):
    rows = event_rows(
        1,
        x0=2.0,
        y0=-1.0,
        tx_up=0.0001,
        ty_up=0.0002,
        dtx_mrad=0.4,
        dty_mrad=-0.2,
        dx_exit=0.1,
        dy_exit=0.2,
    )
    path = tmp_path / "offset.csv"
    write_csv(path, rows)
    batch = reconstruct_hit_only_csv(
        path,
        target_offset_x_mm=0.5,
        target_offset_y_mm=-0.25,
    )
    np.testing.assert_allclose(batch.features[0, :2], [1.5, -0.75], atol=1.0e-9)
    np.testing.assert_allclose(batch.features[0, 2:], [0.1, 0.2, 0.4, -0.2], atol=1.0e-9)

def test_incomplete_event_with_missing_middle_plane_is_explicitly_skipped(tmp_path):
    rows = event_rows(
        7,
        x0=0.0,
        y0=0.0,
        tx_up=0.0,
        ty_up=0.0,
        dtx_mrad=0.2,
        dty_mrad=-0.1,
        dx_exit=0.0,
        dy_exit=0.0,
        missing_plane=2,
    )
    path = tmp_path / "missing-middle-plane.csv"
    write_csv(path, rows)

    batch = reconstruct_hit_only_csv(path)

    assert batch.features.shape == (0, 6)
    assert batch.audit["complete_six_plane_tracks"] == 0
    assert batch.audit["incomplete_events_skipped"] == 1
    assert batch.audit["tracks_retained_in_analysis_window"] == 0


def test_single_hit_outlier_is_retained_and_not_silently_corrected(tmp_path):
    rows = event_rows(
        8,
        x0=0.0,
        y0=0.0,
        tx_up=0.0,
        ty_up=0.0,
        dtx_mrad=0.0,
        dty_mrad=0.0,
        dx_exit=0.0,
        dy_exit=0.0,
    )
    rows[0]["x_mm"] = f"{float(rows[0]['x_mm']) + 0.6:.12g}"
    path = tmp_path / "one-hit-outlier.csv"
    write_csv(path, rows)

    batch = reconstruct_hit_only_csv(path)

    upstream_z = np.asarray(PLANE_Z[:3], dtype=float)
    upstream_x = np.asarray([float(rows[index]["x_mm"]) for index in range(3)])
    expected_slope, expected_intercept = np.polyfit(upstream_z, upstream_x, 1)

    assert batch.features.shape == (1, 6)
    assert batch.audit["fit_method"] == "ordinary_least_squares"
    assert batch.audit["outlier_rejection_applied"] is False
    assert batch.audit["tracks_retained_in_analysis_window"] == 1
    assert batch.features[0, 0] == pytest.approx(expected_intercept)
    assert batch.features[0, 4] == pytest.approx(-expected_slope * 1000.0)
    assert abs(batch.features[0, 4]) > 0.0
