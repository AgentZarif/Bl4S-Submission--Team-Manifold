import tempfile
import unittest
from pathlib import Path

from analysis.audit_local_wall_thickness import sample_local_normal_thickness


def write_stl(source, path):
    import vtk
    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputConnection(source.GetOutputPort())
    triangles.Update()
    writer = vtk.vtkSTLWriter()
    writer.SetFileName(str(path))
    writer.SetFileTypeToBinary()
    writer.SetInputConnection(triangles.GetOutputPort())
    if writer.Write() != 1:
        raise RuntimeError(f"Failed to write test STL: {path}")


class LocalWallThicknessTests(unittest.TestCase):
    def setUp(self):
        try:
            import vtk  # noqa: F401
        except ImportError:
            self.skipTest("VTK is not installed")

    def test_cube_local_normal_thickness_matches_analytic_side_length(self):
        import vtk
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cube.stl"
            cube = vtk.vtkCubeSource()
            cube.SetBounds(-1.0, 1.0, -1.0, 1.0, -1.0, 1.0)
            cube.Update()
            write_stl(cube, path)

            report = sample_local_normal_thickness(
                path,
                max_samples=100,
                max_ray_depth_mm=4.0,
                random_seed=11,
            )

        distribution = report["local_normal_thickness_distribution_mm"]
        self.assertIsNotNone(distribution)
        self.assertGreater(report["sampling"]["valid_thickness_samples"], 0)
        self.assertEqual(report["sampling"]["no_exit_intersection_samples"], 0)
        self.assertAlmostEqual(distribution["median_mm"], 2.0, delta=1.0e-5)
        self.assertAlmostEqual(distribution["p05_mm"], 2.0, delta=1.0e-5)
        self.assertAlmostEqual(distribution["p95_mm"], 2.0, delta=1.0e-5)

    def test_sphere_local_normal_thickness_matches_analytic_diameter(self):
        import vtk
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sphere.stl"
            sphere = vtk.vtkSphereSource()
            sphere.SetRadius(3.0)
            sphere.SetThetaResolution(80)
            sphere.SetPhiResolution(80)
            sphere.Update()
            write_stl(sphere, path)

            report = sample_local_normal_thickness(
                path,
                max_samples=500,
                max_ray_depth_mm=8.0,
                random_seed=12,
            )

        distribution = report["local_normal_thickness_distribution_mm"]
        self.assertIsNotNone(distribution)
        self.assertGreater(report["sampling"]["valid_thickness_samples"], 450)
        self.assertAlmostEqual(distribution["median_mm"], 6.0, delta=0.08)

    def test_wilson_interval_contains_observed_sample_fraction(self):
        from analysis.audit_local_wall_thickness import wilson_interval

        interval = wilson_interval(50, 1000)
        self.assertLess(interval[0], 0.05)
        self.assertGreater(interval[1], 0.05)
        self.assertGreater(interval[0], 0.0)
        self.assertLess(interval[1], 0.1)

    def test_wilson_interval_rejects_invalid_counts(self):
        from analysis.audit_local_wall_thickness import wilson_interval

        for successes, trials in ((0, 0), (-1, 5), (6, 5)):
            with self.subTest(successes=successes, trials=trials):
                with self.assertRaises(ValueError):
                    wilson_interval(successes, trials)

    def test_open_plane_is_reported_as_no_exit_not_zero_thickness(self):
        import vtk
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plane.stl"
            plane = vtk.vtkPlaneSource()
            plane.SetOrigin(-1.0, -1.0, 0.0)
            plane.SetPoint1(1.0, -1.0, 0.0)
            plane.SetPoint2(-1.0, 1.0, 0.0)
            plane.SetXResolution(2)
            plane.SetYResolution(2)
            plane.Update()
            write_stl(plane, path)

            report = sample_local_normal_thickness(
                path,
                max_samples=20,
                max_ray_depth_mm=4.0,
                random_seed=13,
            )

        self.assertEqual(report["sampling"]["valid_thickness_samples"], 0)
        self.assertGreater(report["sampling"]["no_exit_intersection_samples"], 0)
        self.assertIsNone(report["local_normal_thickness_distribution_mm"])


if __name__ == "__main__":
    unittest.main()
