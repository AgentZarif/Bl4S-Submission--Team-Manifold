import csv
import importlib.util
import unittest
from pathlib import Path

import numpy as np

MODULE_PATH = Path(__file__).resolve().parents[1] / 'reports' / 'amplitude_aware_training_cv.py'
spec = importlib.util.spec_from_file_location('amplitude_aware_training_cv', MODULE_PATH)
cv = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(cv)


class AmplitudeAwareTrainingCVTests(unittest.TestCase):
    def test_standardized_distance_selects_matching_spatial_template(self):
        observed = {name: np.array([[1.0, 2.0], [3.0, 4.0]]) for name in cv.FEATURES}
        templates = {}
        for geometry in cv.GEOMETRIES:
            templates[geometry] = {}
            for name in cv.FEATURES:
                value = observed[name].copy() if geometry == 'sheet4' else observed[name] + 2.0
                templates[geometry][name] = (value, np.ones((2, 2), dtype=bool))
        scores = cv.score_standardized_distance(
            observed, np.ones((2, 2), dtype=bool), templates,
            {name: 1.0 for name in cv.FEATURES},
        )
        self.assertEqual(max(scores, key=scores.get), 'sheet4')
        self.assertEqual(scores['sheet4'], 0.0)

    def test_feature_scales_are_fitted_from_supplied_training_views_only(self):
        views = {}
        for geometry in cv.GEOMETRIES:
            views[geometry] = []
            for level in (0.0, 2.0):
                values = {name: np.full((2, 2), level) for name in cv.FEATURES}
                views[geometry].append((values, np.ones((2, 2), dtype=bool)))
        scales = cv.fit_feature_scales(views)
        self.assertTrue(all(np.isclose(scales[name], 1.0) for name in cv.FEATURES))

    def test_truth_columns_do_not_change_reconstructed_tracker_features(self):
        rows_a, rows_b = [], []
        for plane, z in enumerate(cv.Z_MM):
            slope_x = 0.001 if plane < 3 else 0.003
            slope_y = -0.0002 if plane < 3 else 0.0004
            x = 1.0 + slope_x * z
            y = -0.5 + slope_y * z
            common = {'event': 7, 'plane': plane, 'x_mm': x, 'y_mm': y}
            rows_a.append({**common, 'target_path_mm': 0, 'truth_tx_mrad': 0})
            rows_b.append({**common, 'target_path_mm': 999, 'truth_tx_mrad': -999})
        paths = [self.subTestPath('a.csv'), self.subTestPath('b.csv')]
        for path, rows in zip(paths, (rows_a, rows_b)):
            with path.open('w', newline='', encoding='utf-8') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        tracks_a, _ = cv.load_tracks(paths[0])
        tracks_b, _ = cv.load_tracks(paths[1])
        np.testing.assert_allclose(tracks_a, tracks_b)
        self.assertEqual(tracks_a.shape, (1, 4))

    def test_duplicate_event_plane_is_rejected(self):
        path = self.subTestPath('duplicate.csv')
        with path.open('w', newline='', encoding='utf-8') as stream:
            writer = csv.DictWriter(stream, fieldnames=['event', 'plane', 'x_mm', 'y_mm'])
            writer.writeheader()
            writer.writerows([
                {'event': 1, 'plane': 0, 'x_mm': 0.0, 'y_mm': 0.0},
                {'event': 1, 'plane': 0, 'x_mm': 0.1, 'y_mm': 0.1},
            ])
        with self.assertRaisesRegex(ValueError, 'duplicate event/plane'):
            cv.load_tracks(path)

    def setUp(self):
        import tempfile
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)

    def subTestPath(self, name):
        return Path(self._tmp.name) / name


if __name__ == '__main__':
    unittest.main()
