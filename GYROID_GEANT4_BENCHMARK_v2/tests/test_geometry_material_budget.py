import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from geometry_material_budget import (
    build_locator,
    factorial_effects,
    generate_beam,
    paired_comparison,
    spatial_map,
    summarize_paths,
    straight_ray_path,
)


class TestGeometryMaterialBudget(unittest.TestCase):
    def test_beam_generation_is_reproducible(self):
        a = generate_beam(2000, 202612801)
        b = generate_beam(2000, 202612801)
        np.testing.assert_array_equal(a["x_entry_mm"], b["x_entry_mm"])
        np.testing.assert_array_equal(a["y_entry_mm"], b["y_entry_mm"])
        np.testing.assert_array_equal(a["tx"], b["tx"])
        np.testing.assert_array_equal(
            a["nominal_tracker_acceptance"], b["nominal_tracker_acceptance"]
        )
        self.assertEqual(a["configuration"]["profile"], "elsa_gaussian")
        self.assertEqual(a["configuration"]["tracker_active_size_y_mm"], 10.0)

    def test_uniform_disk_beam_uses_project_default_divergence(self):
        beam = generate_beam(1000, 42, profile="uniform_disk")
        config = beam["configuration"]
        self.assertEqual(config["divergence_x_mrad_rms"], 1.0)
        self.assertEqual(config["divergence_y_mrad_rms"], 1.0)
        self.assertEqual(config["tracker_active_size_y_mm"], 20.0)
        self.assertTrue(np.all(np.isfinite(beam["x_entry_mm"])))

    def test_path_summary_retains_zero_paths(self):
        result = summarize_paths(np.array([0.0, 0.0, 2.0, 4.0]), 100.0)
        self.assertEqual(result["n_rays"], 4)
        self.assertEqual(result["zero_path_count"], 2)
        self.assertAlmostEqual(result["zero_path_fraction"], 0.5)
        self.assertAlmostEqual(result["mean_path_mm"], 1.5)
        self.assertAlmostEqual(result["mean_nonzero_path_mm"], 3.0)
        self.assertAlmostEqual(result["mean_t_over_x0"], 0.015)

    def test_paired_comparison_uses_common_rays(self):
        a = np.array([0.0, 1.0, 2.0, 3.0])
        b = np.array([1.0, 2.0, 3.0, 4.0])
        result = paired_comparison(a, b, "A", "B")
        self.assertAlmostEqual(result["mean_paired_difference_mm"], 1.0)
        self.assertAlmostEqual(result["median_paired_difference_mm"], 1.0)
        self.assertAlmostEqual(result["raywise_pearson_correlation"], 1.0)

    def test_factorial_contrasts_separate_architecture_and_pitch(self):
        paths = {
            "network4": np.array([1.0, 2.0]),
            "network8": np.array([2.0, 3.0]),
            "sheet4": np.array([3.0, 4.0]),
            "sheet8": np.array([5.0, 6.0]),
        }
        result = factorial_effects(paths)
        self.assertAlmostEqual(
            result["architecture_effect_sheet_minus_network"]["mean_mm"], 2.5
        )
        self.assertAlmostEqual(
            result["pitch_effect_8mm_minus_4mm"]["mean_mm"], 1.5
        )
        self.assertAlmostEqual(
            result["architecture_pitch_interaction"]["mean_mm"], 1.0
        )


    def test_target_alignment_offset_translates_mesh_relative_to_fixed_ray(self):
        import vtk

        with tempfile.TemporaryDirectory() as directory:
            stl_path = Path(directory) / "test_box.stl"
            cube = vtk.vtkCubeSource()
            cube.SetBounds(-1.0, 1.0, -1.0, 1.0, 0.0, 16.0)
            cube.Update()
            writer = vtk.vtkSTLWriter()
            writer.SetFileName(str(stl_path))
            writer.SetFileTypeToBinary()
            writer.SetInputConnection(cube.GetOutputPort())
            self.assertEqual(writer.Write(), 1)

            centred, _, centred_mesh = build_locator(stl_path, 0.0, 0.0)
            shifted, _, shifted_mesh = build_locator(stl_path, 0.5, 0.0)
            self.assertEqual(centred_mesh.GetNumberOfCells(), shifted_mesh.GetNumberOfCells())

            unshifted_path, unshifted_crossings = straight_ray_path(
                centred, 1.2, 0.0, 0.0, 0.0
            )
            shifted_path, shifted_crossings = straight_ray_path(
                shifted, 1.2, 0.0, 0.0, 0.0
            )
            self.assertEqual(unshifted_crossings, 0)
            self.assertAlmostEqual(unshifted_path, 0.0)
            self.assertEqual(shifted_crossings, 2)
            self.assertAlmostEqual(shifted_path, 16.0, places=5)


    def test_sheet4_archived_narrow_beam_ray_preserves_near_coincident_crossings(self):
        geometry_dir = Path(__file__).resolve().parents[1] / "geometry"
        stl_path = geometry_dir / "sheet_4mm_submission_centered.stl"
        self.assertTrue(stl_path.is_file(), f"Missing regression STL: {stl_path}")

        beam = generate_beam(
            20000,
            202612850,
            profile="elsa_gaussian",
            sigma_x_mm=2.5,
            sigma_y_mm=1.5,
            divergence_x_mrad=0.25,
            divergence_y_mrad=0.10,
        )
        ray_index = 4798
        locator, _, _mesh = build_locator(stl_path)

        old_path, old_crossings = straight_ray_path(
            locator,
            float(beam["x_entry_mm"][ray_index]),
            float(beam["y_entry_mm"][ray_index]),
            float(beam["tx"][ray_index]),
            float(beam["ty"][ray_index]),
            dedup_tolerance_mm=1.0e-5,
        )
        corrected_path, corrected_crossings = straight_ray_path(
            locator,
            float(beam["x_entry_mm"][ray_index]),
            float(beam["y_entry_mm"][ray_index]),
            float(beam["tx"][ray_index]),
            float(beam["ty"][ray_index]),
            dedup_tolerance_mm=1.0e-6,
        )

        self.assertEqual(old_crossings, 17)
        self.assertTrue(np.isnan(old_path))
        self.assertEqual(corrected_crossings, 18)
        self.assertTrue(np.isfinite(corrected_path))
        self.assertGreater(corrected_path, 0.0)

    def test_spatial_map_counts_only_selected_in_footprint_rays(self):
        result = spatial_map(
            x_mm=np.array([-7.5, -7.5, 7.5, 9.0]),
            y_mm=np.array([-7.5, -7.5, 7.5, 0.0]),
            paths_mm=np.array([0.0, 2.0, 4.0, 8.0]),
            selection=np.array([True, True, True, True]),
            bins=2,
            min_cell_rays=2,
        )
        self.assertEqual(result["selected_rays_inside_sample_entrance_footprint"], 3)
        self.assertEqual(sum(sum(row) for row in result["cell_counts"]), 3)
        self.assertAlmostEqual(result["mean_path_mm"][0][0], 1.0)
        self.assertIsNone(result["mean_path_mm"][0][1])
        self.assertEqual(result["zero_path_fraction"][0][0], 0.5)


if __name__ == "__main__":
    unittest.main()
