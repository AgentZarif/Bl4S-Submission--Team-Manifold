#!/usr/bin/env python3
"""Fast structural audit for supplied binary STL files (streamed via numpy memmap)."""
from __future__ import annotations
import argparse, hashlib, json, struct
from pathlib import Path
import numpy as np

EXPECTED = {
    "network_4mm_submission_centered.stl": {"triangles":294352,"volume_mm3":2045.5337},
    "network_8mm_submission_centered.stl": {"triangles":161960,"volume_mm3":2045.6273},
    "sheet_4mm_submission_centered.stl": {"triangles":485724,"volume_mm3":2060.8328},
    "sheet_8mm_submission_centered.stl": {"triangles":250724,"volume_mm3":2048.7786},
}
DTYPE=np.dtype([("normal","<f4",(3,)),("v1","<f4",(3,)),("v2","<f4",(3,)),("v3","<f4",(3,)),("attribute","<u2")])


def audit_one(path: Path) -> dict:
    size=path.stat().st_size
    if size < 84:
        raise ValueError(f"{path}: file shorter than binary STL header")
    with path.open("rb") as f:
        f.seek(80)
        count=struct.unpack("<I",f.read(4))[0]
    if count <= 0 or size != 84+50*count:
        raise ValueError(f"{path}: not a standard binary STL (size/count mismatch)")
    mesh=np.memmap(path,dtype=DTYPE,mode="r",offset=84,shape=(count,))
    lo=np.full(3,np.inf); hi=np.full(3,-np.inf)
    signed_vol6=0.0; degenerate=0; zero_normals=0; winding_mismatch=0; min_normal_cos=1.0
    for start in range(0,count,50000):
        c=mesh[start:start+50000]
        v1=c["v1"].astype(np.float64); v2=c["v2"].astype(np.float64); v3=c["v3"].astype(np.float64)
        verts=np.stack((v1,v2,v3),axis=1)
        lo=np.minimum(lo,verts.min(axis=(0,1))); hi=np.maximum(hi,verts.max(axis=(0,1)))
        cross=np.cross(v2-v1,v3-v1)
        norm_cross=np.linalg.norm(cross,axis=1)
        n=c["normal"].astype(np.float64); norm_n=np.linalg.norm(n,axis=1)
        degenerate += int(np.sum(norm_cross < 1e-10))
        zero_normals += int(np.sum(norm_n < 1e-6))
        mask=(norm_cross>=1e-10)&(norm_n>=1e-6)
        cos=np.sum(cross[mask]*n[mask],axis=1)/(norm_cross[mask]*norm_n[mask])
        if len(cos):
            winding_mismatch += int(np.sum(cos<=0.0))
            min_normal_cos=min(min_normal_cos,float(cos.min()))
        signed_vol6 += float(np.einsum("ij,ij->",v1,np.cross(v2,v3)))
    volume=signed_vol6/6.0
    expected=EXPECTED.get(path.name)
    result={
        "file":path.name,"size_bytes":size,"triangle_count":count,
        "bounds_mm_min":lo.tolist(),"bounds_mm_max":hi.tolist(),
        "signed_volume_mm3":volume,"solid_fraction_of_16mm_cube":volume/4096.0,
        "degenerate_triangles":degenerate,"zero_normal_triangles":zero_normals,
        "normal_winding_mismatch_triangles":winding_mismatch,
        "minimum_normal_alignment_cosine":min_normal_cos,
        "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    if expected:
        result["expected_triangle_count_match"]=(count==expected["triangles"])
        result["expected_volume_abs_difference_mm3"]=abs(volume-expected["volume_mm3"])
    ok=(degenerate==0 and zero_normals==0 and winding_mismatch==0 and volume>0 and
        np.allclose(lo,[-8,-8,0],atol=2e-4) and np.allclose(hi,[8,8,16],atol=2e-4))
    if expected:
        ok=ok and count==expected["triangles"] and abs(volume-expected["volume_mm3"])<0.1
    result["streamed_structure_screen_pass"]=bool(ok)
    return result


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--geometry-dir",type=Path,default=Path("geometry"))
    p.add_argument("--output",type=Path,default=Path("mesh_audit.json"))
    a=p.parse_args()
    results=[audit_one(a.geometry_dir/name) for name in EXPECTED]
    report={"method":"binary-STL facet/bounds/winding/signed-volume screening; no edge-closure claim",
            "results":results,"all_screen_pass":all(r["streamed_structure_screen_pass"] for r in results)}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    if not report["all_screen_pass"]: raise SystemExit("At least one STL structural screen failed")
if __name__=="__main__": main()
