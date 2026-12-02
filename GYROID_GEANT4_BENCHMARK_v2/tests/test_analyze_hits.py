import csv
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"analysis"))
import analyze_hits


def write_run(path:Path, event_ids, add_path=True, path_by_event=None):
    fields=["event","plane","x_mm","y_mm"]
    if add_path: fields.append("target_path_mm")
    fields += ["truth_tx_mrad","truth_ty_mrad","truth_kinetic_GeV"]
    z=analyze_hits.PLANE_Z_MM
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for eid, kick in event_ids:
            for plane,zz in enumerate(z):
                x=0.0001*zz + (kick*max(0.0,(zz+25.0)/50.0) if plane>=3 else 0)
                y=-0.0001*zz + (-0.5*kick*max(0.0,(zz+25.0)/50.0) if plane>=3 else 0)
                row={"event":eid,"plane":plane,"x_mm":x,"y_mm":y,
                     "truth_tx_mrad":999,"truth_ty_mrad":999,"truth_kinetic_GeV":999}
                if add_path:
                    path_value = 8.0 if path_by_event is None else path_by_event[eid]
                    row["target_path_mm"] = path_value if plane >= 3 else 0.0
                w.writerow(row)

class TestAnalyzeHits(unittest.TestCase):
    def test_reconstruct_ignores_truth_columns_and_counts_no_hit_events(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"t.csv"; empty=Path(d)/"e.csv"
            ids=[(0,0.2),(1,0.4),(2,-0.3),(3,0.5)]
            write_run(target,ids); write_run(empty,[(i,0.0) for i,_ in ids])
            result=analyze_hits.analyze(target,empty,target_generated_events=6,empty_generated_events=6)
            self.assertEqual(result["target"]["generated_events"],6)
            self.assertEqual(result["target"]["zero_hit_events"],2)
            self.assertEqual(result["target"]["complete_six_plane_tracks"],4)
            self.assertEqual(result["target"]["n_tracks"],4)
            self.assertGreater(result["target"]["sigma_delta_theta_x_mrad"],0)
            self.assertTrue(result["target"]["complete_track_fraction_of_generated"] < 1)

    def test_target_path_diagnostic_is_not_angle_input(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"t.csv"; empty=Path(d)/"e.csv"
            ids=[(0,0.2),(1,0.4),(2,-0.3),(3,0.5)]
            write_run(target,ids,True); write_run(empty,[(i,0.0) for i,_ in ids],True)
            a=analyze_hits.analyze(target,empty,target_generated_events=4,empty_generated_events=4)
            self.assertIsNotNone(a["target_path_length"])
            self.assertAlmostEqual(a["target_path_length"]["median_mm"],8.0)
            self.assertAlmostEqual(a["empty_path_length"]["median_mm"],8.0)


    def test_zero_material_paths_are_retained_in_path_summary(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"t.csv"; empty=Path(d)/"e.csv"
            ids=[(0,0.2),(1,0.4),(2,-0.3),(3,0.5)]
            target_paths={0:0.0,1:0.0,2:4.0,3:8.0}
            empty_paths={i:0.0 for i,_ in ids}
            write_run(target,ids,True,target_paths)
            write_run(empty,[(i,0.0) for i,_ in ids],True,empty_paths)
            a=analyze_hits.analyze(target,empty,target_generated_events=4,empty_generated_events=4)
            tp=a["target_path_length"]
            ep=a["empty_path_length"]
            self.assertEqual(tp["n_observed_downstream_tracks"],4)
            self.assertEqual(tp["n_zero_material_path_tracks"],2)
            self.assertAlmostEqual(tp["zero_material_path_fraction"],0.5)
            self.assertAlmostEqual(tp["mean_mm_all_tracks_including_zero"],3.0)
            self.assertAlmostEqual(tp["median_mm_all_tracks_including_zero"],2.0)
            self.assertEqual(ep["n_zero_material_path_tracks"],4)
            self.assertEqual(ep["zero_material_path_fraction"],1.0)
            self.assertAlmostEqual(ep["mean_mm_all_tracks_including_zero"],0.0)

    def test_generated_count_cannot_be_below_recorded_events(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.csv"; write_run(p,[(0,0.2),(1,0.4)])
            events,_,_=analyze_hits.read_hits(p)
            with self.assertRaises(ValueError):
                analyze_hits.reconstruct(events,generated_events=1)

    def test_highland_reference_uses_supplied_beam_momentum(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"t.csv"; empty=Path(d)/"e.csv"
            ids=[(0,0.2),(1,0.4),(2,-0.3),(3,0.5),(4,-0.2)]
            write_run(target,ids); write_run(empty,[(i,0.0) for i,_ in ids])
            low=analyze_hits.analyze(target,empty,target_generated_events=5,empty_generated_events=5,
                                     highland_thickness_mm=8.0,pla_x0_mm=315.4,beam_momentum_gev_c=2.5)
            high=analyze_hits.analyze(target,empty,target_generated_events=5,empty_generated_events=5,
                                      highland_thickness_mm=8.0,pla_x0_mm=315.4,beam_momentum_gev_c=5.0)
            a=low["target_minus_empty"]["highland_projected_theta0_mrad_reference"]
            b=high["target_minus_empty"]["highland_projected_theta0_mrad_reference"]
            self.assertAlmostEqual(a/b,2.0,places=10)

    def test_inferred_generated_count_is_labelled_as_lower_bound(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.csv"; write_run(p,[(0,0.2),(1,0.4)])
            events,_,_=analyze_hits.read_hits(p)
            _,meta=analyze_hits.reconstruct(events)
            self.assertIn("lower-bound",meta["generated_count_basis"])
            self.assertEqual(meta["generated_events"],2)

    def test_slope_reconstruction_exact_line(self):
        z=analyze_hits.PLANE_Z_MM
        values=0.003*z+2.0
        self.assertAlmostEqual(analyze_hits.fit_slope(z,values),0.003)

if __name__=="__main__": unittest.main()
