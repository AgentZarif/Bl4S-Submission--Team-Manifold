# Geometry-only material path budget analysis

**Date:** 7 December 2026  
**Project:** GeV-electron multiple-scattering classification of four gyroid CAD targets  
**Status:** Completed. The first 10,000-ray common-ensemble calculation passed all regression tests, the four-mesh audit, and all four STL ray-traces. Numerical findings for the first seed are recorded in [GEOMETRY_MATERIAL_BUDGET_RESULTS_2026-12-07.md](./GEOMETRY_MATERIAL_BUDGET_RESULTS_2026-12-07.md). A second independent 10,000-ray seed and pooled 20,000-ray comparison are recorded in [GEOMETRY_MATERIAL_BUDGET_TWO_SEED_UPDATE_2026-12-07.md](./GEOMETRY_MATERIAL_BUDGET_TWO_SEED_UPDATE_2026-12-07.md). Full JSON maps and per-ray arrays are retained in Actions artifacts [47850550912](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47850550912) and [47851852757](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47851852757).

## Purpose

The current mesh audit shows that the four CAD solids are close in total solid volume, but it does not show how material is distributed along the incident beam trajectories. The existing analysis/crosscheck_path_lengths.py checks selected Geant4 paths against independent straight-ray intersections event by event. This new tool answers a different question: under one fixed incident-beam ensemble, what path-length distributions and spatial path maps do the four CAD geometries produce?

The comparison uses common random numbers: one deterministic set of incident positions and slopes is passed through each STL. Thus pairwise path differences are evaluated ray by ray, rather than being confounded by independent beam samples.

## Geometry audit values already in the repository

The supplied meshes share a 16 × 16 × 16 mm³ bounding box.

| CAD geometry | Solid volume (mm³) | Solid fraction | Uniform normal-incidence reference mean path V/256 (mm) |
|---|---:|---:|---:|
| Network, 4 mm | 2045.5377 | 49.9399% | 7.99038 |
| Network, 8 mm | 2045.6337 | 49.9422% | 7.99076 |
| Sheet, 4 mm | 2060.8340 | 50.3133% | 8.05013 |
| Sheet, 8 mm | 2048.7793 | 50.0190% | 8.00304 |

Sheet-4 mm is approximately 0.693% above the mean solid volume of the other three CAD targets. The final column follows the volume-integral identity for a uniform, normally incident parallel beam sampled over the full 16 × 16 mm² square: mean chord length equals solid volume divided by projected area. It is a global reference only; it is not the expected mean for the nonuniform ELSA Gaussian beam.

These are CAD-derived values. They are not measured coupon masses, printed densities, or physical areal radiation lengths.

## Implemented method

The script analysis/geometry_material_budget.py:

1. Reproduces the current primary-generator phase space. Its default is the provisional ELSA Gaussian setting: source plane z = −100 mm; σx = 4 mm; σy = 2 mm; divergence RMS 0.5 and 0.2 mrad.
2. Propagates each incident ray to the target entrance plane z = −8 mm.
3. Applies a nominal unscattered six-plane tracker acceptance using x = ±10 mm and y = ±5 mm for the ELSA profile. This is a straight-line geometric acceptance cut, not a full detector-efficiency or post-scattering acceptance calculation.
4. Loads each binary STL, translates it from CAD z = [0,16] mm to the Geant4 target frame z = [−8,8] mm, optionally shifts all four targets by a common x/y alignment offset, and intersects every common ray with the mesh using VTK's OBBTree.
5. Sorts and merges coincident surface intersections and sums the lengths of inside intervals. Zero-material trajectories are retained. An odd number of unique crossings causes an explicit failure rather than silently dropping the ray.
6. Reports all-generated and nominal-tracker-accepted path distributions, target-relative entrance-position maps, pairwise paired differences, and two-factor architecture/pitch contrasts.
7. Records each STL SHA-256 and, when supplied, joins the existing mesh-audit volume and hash metadata.

Target alignment offsets are positive translations of the sample meshes relative to the fixed beam and tracker. For offset studies, the same random beam rays are reused across the centred and translated cases; map coordinates are transformed into the target-relative frame. This is an alignment sensitivity of CAD ray paths only, not a detector-registration simulation.

The two-factor contrasts are:
- architecture: mean sheet path minus mean network path, averaged over the two pitches;
- pitch: mean 8 mm pitch path minus mean 4 mm pitch path, averaged over the two architectures;
- interaction: (sheet-8 − sheet-4) − (network-8 − network-4).

All contrasts are computed ray-by-ray before their distributions are summarized.

## Reproduction

From GYROID_GEANT4_BENCHMARK_v2/:

~~~bash
python -m unittest discover -s tests -v
python analysis/audit_stls.py --geometry-dir geometry --output results/geometry_material_budget/mesh_audit.json
python analysis/geometry_material_budget.py \
  --geometry-dir geometry \
  --mesh-audit results/geometry_material_budget/mesh_audit.json \
  --rays 10000 \
  --seed 202612801 \
  --profile elsa_gaussian \
  --target-offset-x-mm 0.0 \
  --target-offset-y-mm 0.0 \
  --output results/geometry_material_budget/material_budget.json \
  --ray-data-npz results/geometry_material_budget/ray_data.npz
~~~

The required Python dependencies (NumPy and VTK) are included in environment.yml. The GitHub Actions workflow at .github/workflows/gyroid-material-path-budget.yml runs the geometry-only regression tests and four common-ray scans at target offsets (−0.5,0), (+0.5,0), (0,−0.5), and (0,+0.5) mm, using one identical beam seed for all scenarios. It does not build Geant4 or launch a beam-transport campaign.

## Interpretation boundaries

- The ray tracer follows a straight line through each CAD target. It does not model multiple scattering, energy loss, secondary particles, or curved in-material paths. Geant4 remains the transport model.
- The nominal tracker acceptance is based on the straight incident trajectory through all six active planes. In a real target run, scattering can move a track outside the downstream active area.
- The path-length maps are geometric explanatory diagnostics. target_path_mm and any maps derived from it are truth information and must not be used as features in the detector-only classifier.
- The 315.423 mm radiation length default is the provisional Geant4 PLA C3H4O2 repeat-unit model already recorded in the project audit. It is only a conversion from path length to nominal t/X0. Replace it with the exact approved material's Geant4 run metadata and measured as-built density before making physical material-budget claims.
- Matching CAD total solid volume does not guarantee matching path distributions. Conversely, a path-distribution difference does not by itself prove classifier identifiability; that must be established with detector-only observables and independent validation.
- The existing mesh audit checks bounds, triangle degeneracy, normals/winding and signed volume, but does not formally prove watertight edge closure. The new ray tracer treats odd unique intersection counts as a failure, but even parity alone is not a complete topology proof.
- No STL has been modified. Geometry redesign should be considered only after this comparison identifies whether global volume or spatial distribution is likely to be the dominant confound.

## Next scientific decision

After the four-STL report is generated, compare:
1. the volume-derived uniform-beam reference with the ELSA beam-weighted means;
2. the zero-path fractions and nonzero conditional distributions;
3. the entrance-position path maps, especially network-8 versus sheet-4;
4. architecture, pitch and interaction contrasts;
5. sensitivity to plausible beam offsets/divergences and to a uniform-beam control.

Only then decide whether to rework CAD volume fractions, maintain the meshes and control material quantity by measured coupons, or narrow the class-identification claim. No result from this geometry-only stage should be promoted into a classifier-performance claim.
