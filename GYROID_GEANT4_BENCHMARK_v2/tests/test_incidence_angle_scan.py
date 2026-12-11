import sys
import unittest
from pathlib import Path

import numpy as np
import vtk

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))

from scan_gyroid_incidence_angles import (
    pair_separation,
    rotation_matrix,
    trace_ray,
)


class IncidenceAngleScanTests(unittest.TestCase):
    def test_rotation_is_proper_orthogonal(self):
        rotation = rotation_matrix(23.0, -17.0)
        np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), atol=1e-12)
        self.assertAlmostEqual(float(np.linalg.det(rotation)), 1.0, places=12)

    def test_zero_tilt_is_identity(self):
        np.testing.assert_allclose(rotation_matrix(0.0, 0.0), np.eye(3), atol=1e-12)

    def test_ray_through_cube_has_expected_path_and_chord_count(self):
        cube = vtk.vtkCubeSource()
        cube.SetBounds(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
        cube.Update()
        triangulate = vtk.vtkTriangleFilter()
        triangulate.SetInputConnection(cube.GetOutputPort())
        triangulate.Update()
        locator = vtk.vtkOBBTree()
        locator.SetDataSet(triangulate.GetOutput())
        locator.BuildLocator()
        path, chords = trace_ray(locator, 0.0, 0.0, 0.0, 0.0)
        self.assertAlmostEqual(path, 2.0, places=6)
        self.assertEqual(chords, 1)

    def test_pairwise_score_is_zero_for_identical_distributions(self):
        a = {
            "path_mm": np.array([0.0, 1.0, 2.0, 3.0]),
            "chord_count": np.array([0, 1, 1, 2]),
        }
        result = pair_separation(a, a)
        self.assertEqual(result["path_wasserstein1_mm"], 0.0)
        self.assertEqual(result["chord_count_wasserstein1"], 0.0)
        self.assertEqual(result["combined_distance"], 0.0)

    def test_pairwise_score_detects_shifted_path_and_chord_distributions(self):
        a = {
            "path_mm": np.array([1.0, 2.0, 3.0, 4.0]),
            "chord_count": np.array([0, 0, 1, 1]),
        }
        b = {
            "path_mm": np.array([2.0, 3.0, 4.0, 5.0]),
            "chord_count": np.array([1, 1, 2, 2]),
        }
        result = pair_separation(a, b)
        self.assertAlmostEqual(result["path_wasserstein1_mm"], 1.0, places=12)
        self.assertAlmostEqual(result["chord_count_wasserstein1"], 1.0, places=12)
        self.assertGreater(result["combined_distance"], 0.0)


if __name__ == "__main__":
    unittest.main()
