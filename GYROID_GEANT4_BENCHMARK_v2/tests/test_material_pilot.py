import csv
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
sys.path.insert(0, str(REPORTS))
SPEC = importlib.util.spec_from_file_location(
    "material_pilot_evaluator", REPORTS / "evaluate_material_pilot.py"
)
pilot = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(pilot)


class MaterialPilotTests(unittest.TestCase):
    def write_run(self, root, material, geometry, seed, sigma_mrad):
        run_dir = (
            root / material
            / ("empty" if geometry == "empty" else f"targets/{geometry}")
            / f"seed-{seed}"
        )
        run_dir.mkdir(parents=True, exist_ok=True)
        if material == "alsi10mg":
            model = "AlSi10Mg_Nominal"
            density = 2.67
            composition = {"Al": 0.900, "Si": 0.097, "Mg": 0.003}
            radiation_length = 90.0
        else:
            model = "Al2O3_DLP_Sintered_Approx"
            density = 3.04
            composition = None
            radiation_length = 91.9075
        metadata = {
            **pilot.EXPECTED_RUN,
            "geometry": geometry,
            "seed": seed,
            "material_mode": material,
            "material_model": model,
            "material_density_g_cm3": density,
            "material_radiation_length_mm": radiation_length,
            "material_model_status": "synthetic unit-test surrogate",
        }
        if composition is not None:
            metadata["nominal_composition_mass_fraction"] = composition
        (run_dir / "run_metadata.json").write_text(
            json.dumps(metadata), encoding="utf-8"
        )

        rng = np.random.default_rng(seed * 100 + sum(map(ord, geometry)))
        z_positions = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)
        with (run_dir / ("hits_empty.csv" if geometry == "empty" else "hits_target.csv")).open(
            "w", newline="", encoding="utf-8"
        ) as stream:
            writer = csv.writer(stream)
            writer.writerow([
                "event", "plane", "x_mm", "y_mm",
                "target_path_mm", "truth_tx_mrad", "truth_ty_mrad",
                "truth_primary_momentum_GeV_c",
            ])
            n_events = 160
            material_scale = 1.12 if material == "alumina" else 1.0
            deflections_x = rng.normal(0.0, material_scale * sigma_mrad / 1000.0, n_events)
            deflections_y = rng.normal(0.0, 0.8 * material_scale * sigma_mrad / 1000.0, n_events)
            x0 = rng.uniform(-6.0, 6.0, n_events)
            y0 = rng.uniform(-2.5, 2.5, n_events)
            tx = rng.normal(0.0, 0.00015, n_events)
            ty = rng.normal(0.0, 0.00012, n_events)
            for event in range(n_events):
                for plane, z in enumerate(z_positions):
                    outgoing = plane >= 3
                    sx = tx[event] + (deflections_x[event] if outgoing else 0.0)
                    sy = ty[event] + (deflections_y[event] if outgoing else 0.0)
                    writer.writerow([
                        event, plane,
                        x0[event] + sx * z,
                        y0[event] + sy * z,
                        12345.0,
                        9876.0,
                        -9876.0,
                        12345.0,
                    ])
        return run_dir / ("hits_empty.csv" if geometry == "empty" else "hits_target.csv")

    def make_material_bank(self, root, material="alsi10mg", seeds=(1, 2, 3)):
        sigma_by_geometry = {
            "empty": 0.40,
            "network4": 0.46,
            "network8": 0.47,
            "sheet4": 0.53,
            "sheet8": 0.52,
        }
        paths = []
        for seed in seeds:
            for geometry, sigma in sigma_by_geometry.items():
                paths.append(
                    self.write_run(root, material, geometry, seed, sigma)
                )
        return paths

    def test_factorial_contrasts_have_correct_sign_and_scaling(self):
        delta = {
            "network4": {"x": 0.10, "y": 0.20},
            "network8": {"x": 0.12, "y": 0.22},
            "sheet4": {"x": 0.30, "y": 0.40},
            "sheet8": {"x": 0.32, "y": 0.42},
        }
        result = pilot.contrasts(delta, "x")
        self.assertAlmostEqual(
            result["architecture_sheet_minus_network_mrad"], 0.20
        )
        self.assertAlmostEqual(result["pitch_4mm_minus_8mm_mrad"], -0.02)
        self.assertAlmostEqual(result["architecture_pitch_interaction_mrad"], 0.0)

    def test_student_t_interval_uses_correct_four_degrees_of_freedom(self):
        result = pilot.estimate([0.10, 0.12, 0.14, 0.16, 0.18])
        self.assertEqual(result["n_independent_blocks"], 5)
        self.assertAlmostEqual(result["mean_mrad"], 0.14)
        self.assertAlmostEqual(
            result["ci95_student_t_mrad"][0], 0.1007162, places=6
        )
        self.assertAlmostEqual(
            result["ci95_student_t_mrad"][1], 0.1792838, places=6
        )

    def test_student_t_interval_uses_correct_two_degrees_of_freedom(self):
        result = pilot.estimate([0.10, 0.12, 0.14])
        self.assertEqual(result["n_independent_blocks"], 3)
        self.assertAlmostEqual(
            result["ci95_student_t_mrad"][0], 0.07032, places=5
        )
        self.assertAlmostEqual(
            result["ci95_student_t_mrad"][1], 0.16968, places=5
        )

    def test_student_t_estimator_rejects_too_few_or_nonfinite_blocks(self):
        for values in ([0.1, 0.2], [0.1, float("nan"), 0.3]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    pilot.estimate(values)

    def test_hit_only_material_analysis_hashes_every_run_and_ignores_truth(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = self.make_material_bank(root, seeds=(101, 102, 103))
            result = pilot.analyse_material(root, "alsi10mg", [101, 102, 103])
            self.assertEqual(result["geant4_material_density_g_cm3"], 2.67)
            self.assertEqual(result["geant4_material_radiation_length_mm"], 90.0)
            self.assertEqual(len(result["hit_csv_sha256"]), 15)
            self.assertEqual(len(result["independent_blocks"]), 3)
            self.assertEqual(
                result["contrasts"]["x"][
                    "architecture_sheet_minus_network_mrad"
                ]["n_independent_blocks"],
                3,
            )
            self.assertEqual(len(paths), 15)
            self.assertTrue(
                result["contrasts"]["x"][
                    "architecture_sheet_minus_network_mrad"
                ]["mean_mrad"] > 0.0
            )

    def test_audit_separates_pre_window_six_plane_events_from_fiducial_tracks(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mixed_acceptance.csv"
            z_positions = (-75.0, -50.0, -25.0, 25.0, 50.0, 75.0)
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["event", "plane", "x_mm", "y_mm"])
                # Event 0 is complete and inside the fixed 16 × 8 mm² window.
                for plane, z in enumerate(z_positions):
                    writer.writerow([0, plane, 0.0, 0.0])
                # Event 1 is complete and inside the 20 × 10 mm² sensor,
                # but its x intercept is outside the ±8 mm analysis window.
                for plane, z in enumerate(z_positions):
                    writer.writerow([1, plane, 9.0, 0.0])
                # Event 2 has hits on only two planes.
                writer.writerow([2, 0, 0.0, 0.0])
                writer.writerow([2, 1, 0.0, 0.0])

            tracks, audit = pilot.load_tracks(path)

        self.assertEqual(audit["events_with_any_hits"], 3)
        self.assertEqual(audit["events_missing_planes"], 1)
        self.assertEqual(audit["complete_six_plane_events_before_window"], 2)
        self.assertEqual(audit["complete_six_plane_tracks_in_window"], 1)
        self.assertEqual(tracks.shape, (1, 4))

    def test_metadata_rejects_wrong_alloy_model_or_nominal_composition(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            hit_path = self.write_run(root, "alsi10mg", "network4", 7, 0.5)
            metadata_path = hit_path.parent / "run_metadata.json"
            metadata = json.loads(metadata_path.read_text())
            metadata["nominal_composition_mass_fraction"]["Si"] = 0.11
            metadata_path.write_text(json.dumps(metadata))
            with self.assertRaisesRegex(ValueError, "composition"):
                pilot.validate_metadata(hit_path, "alsi10mg", "network4", 7)


    def test_paired_material_comparison_requires_same_seed_groups(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seeds = (201, 202, 203)
            self.make_material_bank(root, material="alsi10mg", seeds=seeds)
            self.make_material_bank(root, material="alumina", seeds=seeds)
            alsi = pilot.analyse_material(root, "alsi10mg", list(seeds))
            alumina = pilot.analyse_material(root, "alumina", list(seeds))
            paired = pilot.paired_material_differences(alsi, alumina)
            self.assertEqual(paired["sign_convention"], "alumina minus AlSi10Mg")
            architecture_x = paired["factor_contrasts"]["x"][
                "architecture_sheet_minus_network_mrad"
            ]
            self.assertEqual(architecture_x["n_independent_blocks"], 3)
            self.assertIn(
                "network4",
                paired["finite_specimen_response_differences"],
            )
            self.assertTrue(
                paired["finite_specimen_response_differences"]["network4"]["x"][
                    "ci95_student_t_mrad"
                ][0]
                < paired["finite_specimen_response_differences"]["network4"]["x"][
                    "mean_mrad"
                ]
            )

    def test_paired_material_comparison_rejects_different_seed_groups(self):
        with self.assertRaisesRegex(ValueError, "identical ordered seed groups"):
            pilot.paired_material_differences(
                {"independent_blocks": [{"seed": 1}]},
                {"independent_blocks": [{"seed": 2}]},
            )

    def test_metadata_rejects_nonzero_spread_for_frozen_material_pilot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            hit_path = self.write_run(root, "alsi10mg", "network4", 8, 0.5)
            metadata_path = hit_path.parent / "run_metadata.json"
            metadata = json.loads(metadata_path.read_text())
            metadata["beam_momentum_sigma_GeV_c"] = 0.0256
            metadata_path.write_text(json.dumps(metadata))
            with self.assertRaisesRegex(ValueError, "beam_momentum_sigma_GeV_c"):
                pilot.validate_metadata(hit_path, "alsi10mg", "network4", 8)

if __name__ == "__main__":
    unittest.main()
