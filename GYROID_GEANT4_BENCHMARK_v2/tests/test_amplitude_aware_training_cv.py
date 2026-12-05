import csv
import importlib.util
from pathlib import Path

import numpy as np

MODULE_PATH = Path(__file__).resolve().parents[1] / "reports" / "amplitude_aware_training_cv.py"
spec = importlib.util.spec_from_file_location("amplitude_aware_training_cv", MODULE_PATH)
cv = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(cv)


def test_standardized_distance_selects_matching_spatial_template():
    observed = {name: np.array([[1.0, 2.0], [3.0, 4.0]]) for name in cv.FEATURES}
    templates = {}
    for geometry in cv.GEOMETRIES:
        templates[geometry] = {}
        for name in cv.FEATURES:
            value = observed[name].copy() if geometry == "sheet4" else observed[name] + 2.0
            templates[geometry][name] = (value, np.ones((2, 2), dtype=bool))
    scores = cv.score_standardized_distance(
        observed, np.ones((2, 2), dtype=bool), templates,
        {name: 1.0 for name in cv.FEATURES},
    )
    assert max(scores, key=scores.get) == "sheet4"
    assert scores["sheet4"] == 0.0


def test_feature_scales_are_fitted_from_supplied_training_views_only():
    views = {}
    for geometry in cv.GEOMETRIES:
        views[geometry] = []
        for level in (0.0, 2.0):
            values = {name: np.full((2, 2), level) for name in cv.FEATURES}
            views[geometry].append((values, np.ones((2, 2), dtype=bool)))
    scales = cv.fit_feature_scales(views)
    assert all(np.isclose(scales[name], 1.0) for name in cv.FEATURES)


def test_truth_columns_do_not_change_reconstructed_tracker_features(tmp_path):
    z_values = cv.Z_MM
    rows_a, rows_b = [], []
    for plane, z in enumerate(z_values):
        upstream = plane < 3
        slope_x = 0.001 if upstream else 0.003
        slope_y = -0.0002 if upstream else 0.0004
        x = 1.0 + slope_x * z
        y = -0.5 + slope_y * z
        common = {"event": 7, "plane": plane, "x_mm": x, "y_mm": y}
        rows_a.append({**common, "target_path_mm": 0, "truth_tx_mrad": 0})
        rows_b.append({**common, "target_path_mm": 999, "truth_tx_mrad": -999})
    paths = [tmp_path / "a.csv", tmp_path / "b.csv"]
    for path, rows in zip(paths, (rows_a, rows_b)):
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    tracks_a, _ = cv.load_tracks(paths[0])
    tracks_b, _ = cv.load_tracks(paths[1])
    np.testing.assert_allclose(tracks_a, tracks_b)
    assert tracks_a.shape == (1, 4)


def test_duplicate_event_plane_is_rejected(tmp_path):
    path = tmp_path / "duplicate.csv"
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["event", "plane", "x_mm", "y_mm"])
        writer.writeheader()
        writer.writerows([
            {"event": 1, "plane": 0, "x_mm": 0.0, "y_mm": 0.0},
            {"event": 1, "plane": 0, "x_mm": 0.1, "y_mm": 0.1},
        ])
    try:
        cv.load_tracks(path)
    except ValueError as exc:
        assert "duplicate event/plane" in str(exc)
    else:
        raise AssertionError("duplicate event/plane should fail closed")
