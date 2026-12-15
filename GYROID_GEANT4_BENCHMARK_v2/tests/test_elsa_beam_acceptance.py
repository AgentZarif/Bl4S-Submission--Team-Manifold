import importlib.util
import sys
import unittest
from pathlib import Path

ANALYSIS_DIR = Path(__file__).resolve().parents[1] / "analysis"
SCRIPT_PATH = ANALYSIS_DIR / "calculate_elsa_beam_acceptance.py"
sys.path.insert(0, str(ANALYSIS_DIR))
_spec = importlib.util.spec_from_file_location("calculate_elsa_beam_acceptance", SCRIPT_PATH)
if _spec is None or _spec.loader is None:
    raise RuntimeError(f"Unable to load analytic aperture module from {SCRIPT_PATH}")
_module = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _module
_spec.loader.exec_module(_module)

analysis_window_axis_acceptance = _module.analysis_window_axis_acceptance
six_plane_axis_acceptance = _module.six_plane_axis_acceptance
build_acceptance_report = _module.build_acceptance_report


class TestElsaBeamAcceptance(unittest.TestCase):
    def test_centered_analysis_window_reference(self):
        report = build_acceptance_report((0.0,))
        self.assertAlmostEqual(
            report["centered_reference"]["analysis_window_percent"],
            91.1043334156,
            places=8,
        )

    def test_centered_six_plane_empty_beam_reference(self):
        report = build_acceptance_report((0.0,))
        reference = report["centered_reference"]
        self.assertAlmostEqual(
            reference["six_plane_empty_beam_percent"], 97.4831772455, places=8
        )
        self.assertAlmostEqual(reference["six_plane_x_axis_percent"], 98.7307482125, places=8)
        self.assertAlmostEqual(reference["six_plane_y_axis_percent"], 98.7363906487, places=8)

    def test_one_millimetre_simultaneous_offset_matches_audit(self):
        report = build_acceptance_report((1.0,))
        row = report["offset_scenarios"][0]
        self.assertAlmostEqual(
            row["analysis_window_percent"]["x_and_y"], 87.848970, places=5
        )
        self.assertAlmostEqual(
            row["six_plane_empty_beam_percent"]["x_and_y"], 96.039868, places=5
        )

    def test_half_millimetre_single_axis_offsets(self):
        report = build_acceptance_report((0.5,))
        row = report["offset_scenarios"][0]
        self.assertAlmostEqual(
            row["analysis_window_percent"]["x_only"], 90.943070, places=5
        )
        self.assertAlmostEqual(
            row["analysis_window_percent"]["y_only"], 90.456840, places=5
        )
        self.assertAlmostEqual(
            row["six_plane_empty_beam_percent"]["x_only"], 97.414200, places=5
        )
        self.assertAlmostEqual(
            row["six_plane_empty_beam_percent"]["y_only"], 97.204740, places=5
        )

    def test_analysis_window_axis_uses_propagated_divergence(self):
        zero_slope = analysis_window_axis_acceptance(
            offset_mm=0.0,
            half_width_mm=8.0,
            source_sigma_mm=4.0,
            slope_sigma_mrad=0.0,
        )
        finite_slope = analysis_window_axis_acceptance(
            offset_mm=0.0,
            half_width_mm=8.0,
            source_sigma_mm=4.0,
            slope_sigma_mrad=0.5,
        )
        self.assertLess(finite_slope, zero_slope)

    def test_zero_divergence_reduces_to_one_axis_rectangle_probability(self):
        probability = six_plane_axis_acceptance(
            offset_mm=1.0,
            active_half_width_mm=10.0,
            source_sigma_mm=4.0,
            slope_sigma_mrad=0.0,
        )
        expected = (
            _module.ndtr((10.0 - 1.0) / 4.0)
            - _module.ndtr((-10.0 - 1.0) / 4.0)
        )
        self.assertAlmostEqual(probability, float(expected), places=12)

    def test_invalid_offsets_and_plane_order_are_rejected(self):
        with self.assertRaises(ValueError):
            build_acceptance_report((-0.1,))
        with self.assertRaises(ValueError):
            six_plane_axis_acceptance(
                offset_mm=0.0,
                active_half_width_mm=10.0,
                source_sigma_mm=4.0,
                slope_sigma_mrad=0.5,
                tracker_plane_z_mm=(-75.0, -25.0, -50.0),
            )


if __name__ == "__main__":
    unittest.main()
