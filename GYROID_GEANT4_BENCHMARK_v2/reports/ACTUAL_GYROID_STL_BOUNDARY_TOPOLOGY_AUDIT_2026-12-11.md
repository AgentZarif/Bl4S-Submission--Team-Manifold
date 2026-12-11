# Actual finite-gyroid STL boundary-topology audit

**Date:** 11 December 2026  
**Workflow:** [Gyroid STL topology audit, Actions run 48786172160](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48786172160)  
**Artifact:** `gyroid-stl-topology-audit`, ID `16523618149`  
**Scope:** CAD-only boundary mesh audit. No Geant4 transport, STL modification, detector-data fitting, or Stage-C validation.

## Main result

All four submitted STL files pass the edge-incidence and orientation screens for a single, closed, orientable two-manifold boundary surface. The topology signature is exactly stable over coordinate-welding tolerances from (10^{-7}) mm through (10^{-4}) mm.

| Submitted finite STL | Triangles | V | E | F | Euler χ = V − E + F | Boundary genus g |
|---|---:|---:|---:|---:|---:|---:|
| Network 4 mm | 294,352 | 146,688 | 441,528 | 294,352 | −488 | 245 |
| Network 8 mm | 161,960 | 80,928 | 242,940 | 161,960 | −52 | 27 |
| Sheet 4 mm | 485,724 | 241,884 | 728,586 | 485,724 | −978 | 490 |
| Sheet 8 mm | 250,724 | 125,256 | 376,086 | 250,724 | −106 | 54 |

For each STL at each of the four weld tolerances:
- one connected boundary-surface component;
- zero boundary edges;
- zero non-manifold edges;
- zero orientation-mismatch edges;
- zero degenerate triangles created by vertex welding;
- genus calculated as (g=(2-chi)/2), consistent with a connected closed orientable surface.

The corresponding boundary-surface Betti numbers are ((b_0,b_1,b_2)=(1,2g,1)): network-4 (1,490,1), network-8 (1,54,1), sheet-4 (1,980,1), sheet-8 (1,108,1). These are Betti numbers of the **2D STL boundary surface**, not yet the Betti numbers of separately voxelized solid and void phases.

## Why this is useful

The finite submitted meshes have genuinely different boundary topology despite similar gross material volumes (approximately 2.046–2.061 × 10³ mm³). At both pitches the sheet boundary genus is twice the corresponding network genus; the 4 mm specimens have much higher genus than the 8 mm specimens.

This is an exact topological statement about the uploaded finite triangulated boundaries, stable under the tested welding scale. It is not an assertion that a beam detector can infer genus, that the ideal infinite periodic gyroid has these finite-sample values, or that a classifier has succeeded.

## Method and limitations

The audit reads each binary STL, rounds vertex coordinates to a tolerance-dependent integer grid, welds duplicate vertices, forms the edge incidence table, counts boundary and non-manifold edges, checks opposite orientation along paired edges, finds connected surface components, and computes (V-E+F). It only reports genus when the surface is connected, closed and consistently oriented. Tests use analytic tetrahedron meshes, disjoint components, a finite vertex gap, and a reversed face to verify the implementation.

This audit has three important limits:
1. The result is a boundary-surface invariant. Solid-phase and void-phase Betti numbers require a separate volumetric/phase-aware analysis with explicit boundary conventions.
2. Finite crop faces and printed mesh details matter. These values describe the actual supplied finite STL, not an infinite periodic gyroid unit cell.
3. Topological difference is not detector observability. A separate physical forward model and hit-only test must determine whether the distinction survives MCS, beam profile, alignment, detector resolution and finite sample statistics.

## Next research test

The next transport-free test computes the distribution of disconnected solid chords along common incident rays and their depth-weighted Fermi–Eyges geometric moments:
[
A_0=int_{mathrm{solid}} ds,quad
A_1=int_{mathrm{solid}}(z_{mathrm{exit}}-z),ds,quad
A_2=int_{mathrm{solid}}(z_{mathrm{exit}}-z)^2,ds.
]
It also records chord multiplicity and (A_0A_2-A_1^2). (A_0) is the total path budget; (A_1,A_2) encode longitudinal placement of the scattering material in the small-angle Fermi–Eyges approximation. Whether these quantities predict any additional hit-only signal remains to be tested. They are not being introduced as novel scattering theory.

## Reproducibility

- Source: `analysis/audit_gyroid_topology.py`
- Tests: `tests/test_topology_audit.py`
- Workflow: `.github/workflows/gyroid-topology-audit.yml`
- Uploaded JSON: `topology_audit.json`, artifact ID `16523618149`
- Input hashes are recorded separately for each STL in the JSON artifact.

All changes are analysis-only. No physical geometry, classifier, Stage-B gate, sealed validation set, or Geant4 simulation was changed.
