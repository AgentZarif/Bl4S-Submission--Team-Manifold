import csv
import sys
import tempfile
import unittest
from pathlib import Path

ANALYSIS = Path(__file__).resolve().parents[1] / "analysis"
sys.path.insert(0, str(ANALYSIS))
from audit_elsa_commissioning_data import audit_commissioning_tables


class ElsaCommissioningAuditTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.triggers = self.root / "triggers.csv"
        self.time_reference = self.root / "time_reference.csv"
        self.tracks = self.root / "tracks.csv"

    def tearDown(self):
        self.tempdir.cleanup()

    def write_csv(self, path, headers, rows):
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)

    def write_tables(self, triggers=None, references=None, tracks=None):
        trigger_rows = triggers if triggers is not None else [
            {"trigger_id": "0001", "timestamp_ns": "1000"},
            {"trigger_id": "0002", "timestamp_ns": "2000"},
            {"trigger_id": "0003", "timestamp_ns": "3000"},
            {"trigger_id": "0004", "timestamp_ns": "4000"},
        ]
        reference_rows = references if references is not None else [
            {"hit_id": "h1", "trigger_id": "0001", "timestamp_ns": "1010"},
            {"hit_id": "h1b", "trigger_id": "0001", "timestamp_ns": "1012"},
            {"hit_id": "h2", "trigger_id": "0002", "timestamp_ns": "2010"},
            {"hit_id": "h3", "trigger_id": "0003", "timestamp_ns": "3010"},
        ]
        track_rows = tracks if tracks is not None else [
            {"track_id": "tr1", "trigger_id": "0001", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
            {"track_id": "tr2", "trigger_id": "0002", "plane_count": "6", "association_status": "associated", "x0_mm": "8", "y0_mm": "-4"},
            {"track_id": "tr3", "trigger_id": "0003", "plane_count": "6", "association_status": "associated", "x0_mm": "8.01", "y0_mm": "0"},
            {"track_id": "tr4", "trigger_id": "0004", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
            {"track_id": "tr5", "trigger_id": "0001", "plane_count": "6", "association_status": "ambiguous", "x0_mm": "0", "y0_mm": "0"},
            {"track_id": "tr6", "trigger_id": "", "plane_count": "6", "association_status": "unassociated", "x0_mm": "", "y0_mm": ""},
            {"track_id": "tr7", "trigger_id": "0001", "plane_count": "5", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
            {"track_id": "tr8", "trigger_id": "9999", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
            {"track_id": "tr9", "trigger_id": "", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
        ]
        self.write_csv(self.triggers, ["trigger_id", "timestamp_ns"], trigger_rows)
        self.write_csv(self.time_reference, ["hit_id", "trigger_id", "timestamp_ns"], reference_rows)
        self.write_csv(self.tracks, ["track_id", "trigger_id", "plane_count", "association_status", "x0_mm", "y0_mm"], track_rows)

    def audit(self, **kwargs):
        return audit_commissioning_tables(
            self.triggers,
            self.time_reference,
            self.tracks,
            **kwargs,
        )

    def test_counts_only_unique_complete_associated_tracks_inside_inclusive_window(self):
        self.write_tables()
        report = self.audit(acquisition_seconds=10.0)
        metrics = report["metrics"]
        self.assertEqual(report["status"], "audit_completed_with_warnings")
        self.assertEqual(metrics["associated_tracks_with_valid_trigger_and_time_reference"], 4)
        self.assertEqual(metrics["associated_complete_six_plane_tracks"], 3)
        self.assertEqual(metrics["analysis_usable_unique_complete_six_plane_tracks"], 2)
        self.assertEqual(metrics["complete_six_plane_tracks_outside_analysis_window"], 1)
        self.assertEqual(metrics["associated_tracks_missing_time_reference"], 1)
        self.assertEqual(metrics["associated_tracks_with_unknown_trigger"], 1)
        self.assertEqual(metrics["associated_tracks_missing_trigger_id"], 1)
        self.assertEqual(metrics["ambiguous_tracks"], 1)
        self.assertEqual(metrics["unassociated_tracks"], 1)
        self.assertEqual(metrics["incomplete_track_candidates"], 1)
        self.assertAlmostEqual(report["rates"]["associated_complete_six_plane_tracks_per_second"], 0.3)
        self.assertAlmostEqual(report["rates"]["analysis_usable_tracks_per_second"], 0.2)

    def test_multiple_unique_reference_hits_per_trigger_are_allowed(self):
        self.write_tables()
        report = self.audit()
        self.assertEqual(report["integrity"]["valid_time_reference_hits"], 4)
        self.assertEqual(report["integrity"]["triggers_with_multiple_time_reference_hits"], 1)

    def test_duplicate_trigger_ids_are_not_used_for_association(self):
        self.write_tables(
            triggers=[
                {"trigger_id": "a", "timestamp_ns": "1"},
                {"trigger_id": "a", "timestamp_ns": "2"},
                {"trigger_id": "b", "timestamp_ns": "3"},
            ],
            references=[
                {"hit_id": "ha", "trigger_id": "a", "timestamp_ns": "4"},
                {"hit_id": "hb", "trigger_id": "b", "timestamp_ns": "5"},
                {"hit_id": "hx", "trigger_id": "missing", "timestamp_ns": "6"},
            ],
            tracks=[
                {"track_id": "ta", "trigger_id": "a", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
                {"track_id": "tb", "trigger_id": "b", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
            ],
        )
        report = self.audit()
        self.assertEqual(report["integrity"]["duplicate_trigger_id_values"], 1)
        self.assertEqual(report["integrity"]["time_reference_hits_on_duplicated_trigger_ids"], 1)
        self.assertEqual(report["integrity"]["orphan_time_reference_hits"], 1)
        self.assertEqual(report["metrics"]["associated_tracks_with_duplicated_trigger_id"], 1)
        self.assertEqual(report["metrics"]["associated_complete_six_plane_tracks"], 1)

    def test_duplicate_time_reference_hit_ids_are_excluded(self):
        self.write_tables(
            triggers=[{"trigger_id": "a", "timestamp_ns": "1"}],
            references=[
                {"hit_id": "same", "trigger_id": "a", "timestamp_ns": "2"},
                {"hit_id": "same", "trigger_id": "a", "timestamp_ns": "3"},
            ],
            tracks=[
                {"track_id": "t", "trigger_id": "a", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"}
            ],
        )
        report = self.audit()
        self.assertEqual(report["integrity"]["duplicate_time_reference_hit_id_values"], 1)
        self.assertEqual(report["integrity"]["duplicate_time_reference_rows_excluded"], 2)
        self.assertEqual(report["integrity"]["triggers_without_time_reference"], 1)
        self.assertEqual(report["metrics"]["associated_tracks_missing_time_reference"], 1)
        self.assertEqual(report["metrics"]["analysis_usable_unique_complete_six_plane_tracks"], 0)

    def test_duplicate_track_ids_exclude_all_rows_with_that_id(self):
        self.write_tables(
            triggers=[{"trigger_id": "a", "timestamp_ns": "1"}],
            references=[{"hit_id": "h", "trigger_id": "a", "timestamp_ns": "2"}],
            tracks=[
                {"track_id": "dup", "trigger_id": "a", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
                {"track_id": "dup", "trigger_id": "a", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
                {"track_id": "ok", "trigger_id": "a", "plane_count": "6", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"},
            ],
        )
        report = self.audit()
        self.assertEqual(report["metrics"]["duplicate_track_id_values"], 1)
        self.assertEqual(report["metrics"]["duplicate_track_rows_excluded"], 2)
        self.assertEqual(report["metrics"]["unique_track_ids"], 1)
        self.assertEqual(report["metrics"]["analysis_usable_unique_complete_six_plane_tracks"], 1)
        self.assertTrue(any("track ID value(s) are duplicated" in warning for warning in report["warnings"]))

    def test_missing_intercept_is_not_silently_counted_as_usable(self):
        self.write_tables(
            triggers=[{"trigger_id": "a", "timestamp_ns": "1"}],
            references=[{"hit_id": "h", "trigger_id": "a", "timestamp_ns": "2"}],
            tracks=[
                {"track_id": "t", "trigger_id": "a", "plane_count": "6", "association_status": "associated", "x0_mm": "", "y0_mm": "0"}
            ],
        )
        report = self.audit()
        self.assertEqual(report["metrics"]["complete_six_plane_tracks_missing_intercept"], 1)
        self.assertEqual(report["metrics"]["analysis_usable_unique_complete_six_plane_tracks"], 0)

    def test_empty_inputs_return_warning_not_false_success(self):
        self.write_tables(triggers=[], references=[], tracks=[])
        report = self.audit()
        self.assertEqual(report["status"], "audit_completed_with_warnings")
        self.assertEqual(report["metrics"]["unique_track_ids"], 0)
        self.assertTrue(any("No unique reconstructed" in warning for warning in report["warnings"]))

    def test_acquisition_seconds_must_be_positive_and_finite(self):
        self.write_tables()
        for value in (0.0, -1.0, float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "acquisition_seconds"):
                    self.audit(acquisition_seconds=value)

    def test_malformed_status_plane_count_and_timestamp_are_rejected(self):
        self.write_tables()
        with self.assertRaisesRegex(ValueError, "association_status"):
            self.write_tables(tracks=[
                {"track_id": "t", "trigger_id": "0001", "plane_count": "6", "association_status": "maybe", "x0_mm": "0", "y0_mm": "0"}
            ])
            self.audit()
        self.write_tables(tracks=[
            {"track_id": "t", "trigger_id": "0001", "plane_count": "7", "association_status": "associated", "x0_mm": "0", "y0_mm": "0"}
        ])
        with self.assertRaisesRegex(ValueError, "plane_count must be between"):
            self.audit()
        self.write_tables(triggers=[{"trigger_id": "t", "timestamp_ns": "nan"}])
        with self.assertRaisesRegex(ValueError, "non-finite timestamp_ns"):
            self.audit()

    def test_required_csv_headers_are_checked(self):
        self.write_tables()
        self.write_csv(self.triggers, ["trigger_id"], [{"trigger_id": "a"}])
        with self.assertRaisesRegex(ValueError, "missing required column"):
            self.audit()


if __name__ == "__main__":
    unittest.main()
