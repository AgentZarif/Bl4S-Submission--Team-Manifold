#!/usr/bin/env python3
"""Rectangular active-area crop diagnostics with run-metadata validation.

Reads raw target/empty hit CSVs and their run_metadata.json files. Uses only
six tracker x/y hits for reconstruction; ignores truth and target_path_mm.
Beam, energy, detector and material configuration are read from metadata.
This is retrospective post-processing, not beam re-transport or final validation.
"""
from __future__ import annotations
import argparse, csv, json, hashlib
from collections import defaultdict
from pathlib import Path
import numpy as np

GEOMS=("network4","network8","sheet4","sheet8")
SEEDS=(202612101,202612102,202612103)
Z=np.array([-75.,-50.,-25.,25.,50.,75.])
METRICS=("median_dx_mrad","median_dy_mrad","central68_halfwidth_x_mrad",
         "central68_halfwidth_y_mrad","mad_scale_x_mrad","mad_scale_y_mrad",
         "median_radial_mrad")
WINDOWS=((8.,4.),(5.,4.),(4.,4.),(3.,3.),(8.,3.),(8.,2.))
CONFIG_KEYS=(
    "geant4_version_number", "em_option", "generated_events_requested",
    "momentum_GeV_c", "material_mode", "material_model",
    "material_density_g_cm3", "material_radiation_length_mm",
    "material_radiation_length_g_cm2", "beam_profile", "beam_sigma_x_mm",
    "beam_sigma_y_mm", "beam_divergence_x_mrad_rms",
    "beam_divergence_y_mrad_rms", "tracker_active_size_x_mm",
    "tracker_active_size_y_mm", "tracker_plane_z_mm",
    "tracker_plane_thickness_um", "hit_coordinate_smearing_um",
    "pla_model", "pla_density_g_cm3", "pla_radiation_length_mm",
)


def sha256_file(path:Path):
    digest=hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda:handle.read(1024*1024),b""):
            digest.update(block)
    return digest.hexdigest()


def inspect_run_metadata(results_dir:Path,seeds):
    """Verify one consistent configuration across every target and empty run."""
    records=[]
    reference=None
    for seed in seeds:
        expected=[("empty","empty")]
        expected.extend((geometry,geometry) for geometry in GEOMS)
        for directory_name,expected_geometry in expected:
            if expected_geometry=="empty":
                run_dir=results_dir/"empty"/f"seed-{seed}"
            else:
                run_dir=results_dir/"targets"/directory_name/f"seed-{seed}"
            metadata_path=run_dir/"run_metadata.json"
            if not metadata_path.is_file():
                raise FileNotFoundError(f"Missing run metadata: {metadata_path}")
            metadata=json.loads(metadata_path.read_text(encoding="utf-8"))
            if int(metadata.get("seed",-1))!=int(seed):
                raise ValueError(
                    f"{metadata_path}: seed {metadata.get('seed')} does not match requested {seed}"
                )
            if metadata.get("geometry")!=expected_geometry:
                raise ValueError(
                    f"{metadata_path}: geometry {metadata.get('geometry')} does not match {expected_geometry}"
                )
            missing=[key for key in CONFIG_KEYS if key not in metadata]
            if missing:
                raise ValueError(f"{metadata_path}: missing configuration keys {missing}")
            signature={key:metadata[key] for key in CONFIG_KEYS}
            if reference is None:
                reference=signature
            else:
                differences=[key for key in CONFIG_KEYS if signature[key]!=reference[key]]
                if differences:
                    raise ValueError(
                        f"Inconsistent run configuration in {metadata_path}: {differences}"
                    )
            records.append({
                "file":str(metadata_path),
                "sha256":sha256_file(metadata_path),
                "seed":int(seed),
                "geometry":expected_geometry,
                "stl_path":metadata.get("stl_path"),
            })

    return {
        "configuration":reference,
        "all_runs_match_configuration":True,
        "metadata_file_count":len(records),
        "metadata_files":records,
    }


def select_windows(window_hx=None,window_hy=None):
    """Use the exploratory default sweep or one explicitly locked rectangle."""
    if (window_hx is None)!=(window_hy is None):
        raise ValueError("window_hx and window_hy must be supplied together")
    if window_hx is None:
        return WINDOWS
    hx,hy=float(window_hx),float(window_hy)
    if not np.isfinite(hx) or not np.isfinite(hy) or hx<=0 or hy<=0:
        raise ValueError("Locked window half-widths must be finite and positive")
    return ((hx,hy),)


def describe_configuration(configuration):
    momentum=float(configuration["momentum_GeV_c"])
    profile=str(configuration["beam_profile"])
    option=int(configuration["em_option"])
    material=str(configuration["material_model"])
    return (
        f"Retrospective rectangular-window crops of {momentum:g} GeV/c "
        f"{profile} Geant4 simulations using EM Option {option} and material "
        f"model {material}. Existing hit files only; no particle re-transport. "
        "Not a physical beamline measurement or independent final validation."
    )




def slope(z,y):
    z0=z-z.mean()
    return float(np.dot(z0,y-y.mean())/np.dot(z0,z0))


def read_reconstruct(path:Path,offset_x_mm:float=0.,offset_y_mm:float=0.):
    events=defaultdict(dict)
    with path.open(newline="",encoding="utf-8") as f:
        rd=csv.DictReader(f)
        if not {"event","plane","x_mm","y_mm"}.issubset(rd.fieldnames or []):
            raise ValueError(f"Missing tracker-hit columns: {path}")
        for row in rd:
            e,p=int(row["event"]),int(row["plane"])
            if not 0<=p<6: continue
            if p in events[e]: raise ValueError(f"Duplicate event/plane {e}/{p} in {path}")
            events[e][p]=(float(row["x_mm"]),float(row["y_mm"]))
    out=[]
    for pp in events.values():
        if not all(i in pp for i in range(6)): continue
        x=np.array([pp[i][0] for i in range(6)])
        y=np.array([pp[i][1] for i in range(6)])
        tx,ty=slope(Z[:3],x[:3]),slope(Z[:3],y[:3])
        x0=float(x[:3].mean()-tx*Z[:3].mean())
        y0=float(y[:3].mean()-ty*Z[:3].mean())
        dtx=slope(Z[3:],x[3:])-tx
        dty=slope(Z[3:],y[3:])-ty
        out.append((x0,y0,dtx*1000.,dty*1000.))
    a=np.asarray(out,dtype=float).reshape((-1,4))
    # Translate target and its empty reference into the same target-relative frame
    # before applying the largest analysis-window cut.
    a[:,0]-=float(offset_x_mm)
    a[:,1]-=float(offset_y_mm)
    # Largest candidate rectangle; smaller windows are filtered from this cache.
    return a[(np.abs(a[:,0])<=8.)&(np.abs(a[:,1])<=4.)]


def make_map(tracks,hx,hy,bw,min_n):
    nx,ny=int(round(2*hx/bw)),int(round(2*hy/bw))
    if not np.isclose(nx*bw,2*hx) or not np.isclose(ny*bw,2*hy):
        raise ValueError("Window dimensions must be divisible by bin width")
    counts=np.zeros((nx,ny),int)
    maps={m:np.full((nx,ny),np.nan) for m in METRICS}
    if len(tracks):
        ix=np.clip(np.floor((tracks[:,0]+hx)/bw).astype(int),0,nx-1)
        iy=np.clip(np.floor((tracks[:,1]+hy)/bw).astype(int),0,ny-1)
        groups=defaultdict(list)
        for q,(i,j) in enumerate(zip(ix,iy)): groups[(int(i),int(j))].append(q)
        for (i,j),ids in groups.items():
            a=tracks[np.asarray(ids,dtype=int)]
            dx,dy=a[:,2],a[:,3]; rr=np.hypot(dx,dy)
            counts[i,j]=len(a)
            if len(a)<min_n: continue
            maps["median_dx_mrad"][i,j]=np.median(dx)
            maps["median_dy_mrad"][i,j]=np.median(dy)
            maps["median_radial_mrad"][i,j]=np.median(rr)
            maps["central68_halfwidth_x_mrad"][i,j]=(np.quantile(dx,.84)-np.quantile(dx,.16))/2
            maps["central68_halfwidth_y_mrad"][i,j]=(np.quantile(dy,.84)-np.quantile(dy,.16))/2
            maps["mad_scale_x_mrad"][i,j]=1.4826*np.median(np.abs(dx-np.median(dx)))
            maps["mad_scale_y_mrad"][i,j]=1.4826*np.median(np.abs(dy-np.median(dy)))
    return {"counts":counts,"metrics":maps,"tracks":len(tracks)}


def corr(a,b,mask):
    m=mask&np.isfinite(a)&np.isfinite(b)
    if int(m.sum())<8: return -2.
    x,y=a[m],b[m]
    if np.std(x)<1e-12 or np.std(y)<1e-12: return -2.
    return float(np.corrcoef(x,y)[0,1])


def feature_pair(t,e,source):
    if source=="target_only": return t["metrics"],t["counts"]>=5
    d={m:t["metrics"][m]-e["metrics"][m] for m in METRICS}
    return d,(t["counts"]>=5)&(e["counts"]>=5)


def evaluate_window(tt,ee,hx,hy,bw):
    result={}
    for source in ("target_minus_empty","target_only"):
        rows=[]
        for held in SEEDS:
            train=[s for s in SEEDS if s!=held]
            templates={}
            for candidate in GEOMS:
                pairs=[feature_pair(tt[(candidate,s)],ee[s],source) for s in train]
                templates[candidate]={}
                for m in METRICS:
                    vals=np.stack([p[0][m] for p in pairs])
                    masks=np.stack([p[1]&np.isfinite(p[0][m]) for p in pairs])
                    n=masks.sum(axis=0)
                    avg=np.divide(np.nansum(np.where(masks,vals,np.nan),axis=0),n,
                                  out=np.full(vals.shape[1:],np.nan),where=n>0)
                    templates[candidate][m]=(avg,n>0)
            for actual in GEOMS:
                obs,om=feature_pair(tt[(actual,held)],ee[held],source)
                scores={}
                for candidate in GEOMS:
                    vals=[]
                    for m in METRICS:
                        temp,tm=templates[candidate][m]
                        v=corr(obs[m],temp,om&tm)
                        if v>-1.5: vals.append(v)
                    scores[candidate]=float(np.mean(vals)) if vals else -2.
                pred=max(scores,key=scores.get)
                rows.append({"seed":held,"actual":actual,"predicted":pred,
                             "correct":pred==actual,"scores":scores})
        cm=[[0]*4 for _ in GEOMS]
        for r in rows: cm[GEOMS.index(r["actual"])][GEOMS.index(r["predicted"])]+=1
        recall=[cm[i][i]/sum(cm[i]) if sum(cm[i]) else 0. for i in range(4)]
        result[source]={"correct":sum(r["correct"] for r in rows),"total":len(rows),
            "accuracy":sum(r["correct"] for r in rows)/len(rows),
            "balanced_accuracy":float(np.mean(recall)),
            "confusion_matrix_actual_rows_predicted_columns":cm,
            "per_class_recall":dict(zip(GEOMS,recall)),"fold_predictions":rows}
    occupancy={}
    for g in GEOMS:
        occupancy[g]={}
        for s in SEEDS:
            m=tt[(g,s)]
            occupancy[g][str(s)]={"tracks_in_window":m["tracks"],
                "median_tracks_per_cell_including_empty_cells":float(np.median(m["counts"])),
                "cells_at_least_25_tracks":int((m["counts"]>=25).sum()),
                "total_cells":int(m["counts"].size)}
    return {"window_mm":{"x":[-hx,hx],"y":[-hy,hy]},"shape_cells":[int(2*hx/bw),int(2*hy/bw)],
            "bin_width_mm":bw,"occupancy":occupancy,"classification":result}


def main():
    global SEEDS
    p=argparse.ArgumentParser()
    p.add_argument("--results-dir",type=Path,required=True,
                   help="Extracted Stage-A artifact root containing targets/ and empty/")
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--bin-width-mm",type=float,default=1.)
    p.add_argument("--min-cell-tracks",type=int,default=5)
    p.add_argument("--seeds",type=int,nargs="+",default=list(SEEDS))
    p.add_argument("--window-hx",type=float,default=None,help="Optional locked x half-width in mm; must be paired with --window-hy")
    p.add_argument("--window-hy",type=float,default=None,help="Optional locked y half-width in mm; must be paired with --window-hx")
    p.add_argument("--target-offset-x-mm",type=float,default=0.,help="Known rigid target translation in x; tracks are registered into target coordinates before cropping")
    p.add_argument("--target-offset-y-mm",type=float,default=0.,help="Known rigid target translation in y; tracks are registered into target coordinates before cropping")
    a=p.parse_args()
    SEEDS=tuple(a.seeds)
    WINDOWS=select_windows(a.window_hx,a.window_hy)
    metadata_audit=inspect_run_metadata(a.results_dir,SEEDS)
    configuration=metadata_audit["configuration"]
    targets,empty={},{}
    input_hit_files=[]
    for s in SEEDS:
        empty_path=a.results_dir/"empty"/f"seed-{s}"/"hits_empty.csv"
        empty[s]=read_reconstruct(empty_path,a.target_offset_x_mm,a.target_offset_y_mm)
        input_hit_files.append({"file":str(empty_path),"sha256":sha256_file(empty_path),"seed":int(s),"geometry":"empty"})
        for g in GEOMS:
            target_path=a.results_dir/"targets"/g/f"seed-{s}"/"hits_target.csv"
            targets[(g,s)]=read_reconstruct(target_path,a.target_offset_x_mm,a.target_offset_y_mm)
            input_hit_files.append({"file":str(target_path),"sha256":sha256_file(target_path),"seed":int(s),"geometry":g})
    tracker_x=float(configuration["tracker_active_size_x_mm"])
    tracker_y=float(configuration["tracker_active_size_y_mm"])
    report={"schema_version":"rectangular-window-diagnostic-2.0",
        "purpose":describe_configuration(configuration),
        "simulation_configuration":configuration,
        "target_registration_offset_mm":{"x":float(a.target_offset_x_mm),"y":float(a.target_offset_y_mm)},
        "analysis_coordinate_frame":"target_relative",
        "run_metadata_audit":metadata_audit,
        "input_hit_file_audit":input_hit_files,
        "seeds":list(SEEDS),"geometries":list(GEOMS),"bin_width_mm":a.bin_width_mm,
        "features":list(METRICS),"holdout_unit":"entire seed group across all four geometries",
        "window_selection_mode":"single_locked_window" if a.window_hx is not None else "exploratory_six_window_sweep",
        "forbidden_inputs":["truth_*","target_path_mm","target identity","seed identity as feature"],
        "detector_geometry":{"tracker_active_area_mm":[tracker_x,tracker_y],
            "gyroid_sample_xy_mm":[16,16],
            "analysis_window_margins_to_tracker_mm":{f"{2*hx:g}x{2*hy:g}mm":[(tracker_x-2*hx)/2,(tracker_y-2*hy)/2] for hx,hy in WINDOWS},
            "beam_profile_warning":"A crop fitting the assumed tracker active area does not prove that the facility can supply the required spatial profile or that the beam illuminates every cell with adequate uniformity."},
        "windows":[]}
    for hx,hy in WINDOWS:
        tt,ee={},{}
        for s in SEEDS:
            e=empty[s][(np.abs(empty[s][:,0])<=hx)&(np.abs(empty[s][:,1])<=hy)]
            ee[s]=make_map(e,hx,hy,a.bin_width_mm,a.min_cell_tracks)
            for g in GEOMS:
                t=targets[(g,s)]
                t=t[(np.abs(t[:,0])<=hx)&(np.abs(t[:,1])<=hy)]
                tt[(g,s)]=make_map(t,hx,hy,a.bin_width_mm,a.min_cell_tracks)
        report["windows"].append(evaluate_window(tt,ee,hx,hy,a.bin_width_mm))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps([{"window_mm":w["window_mm"],"shape_cells":w["shape_cells"],
        "target_minus_empty":w["classification"]["target_minus_empty"]["correct"],
        "target_only":w["classification"]["target_only"]["correct"],"total":12}
        for w in report["windows"]],indent=2))

if __name__=="__main__": main()
