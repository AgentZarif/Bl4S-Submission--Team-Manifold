# Gyroid BL4S — Geant4 STL transport benchmark (v2)

**Purpose:** import the four cleaned 16 mm gyroid STL geometries as actual Geant4 solids, test geometry closure/navigation, and produce event-level scattering and material-path diagnostics.

## Current execution status

The first low-statistics Geant4 gyroid smoke transport was executed in a workspace on 2026-12-01 using Geant4 11.4.3. The run logs, hit CSVs, metadata and analysis outputs are preserved under results/. This was **not** a GitHub Actions v2 run.

All four STL imports passed G4TessellatedSolid::CheckStructure() with defect bitmask 0; the target and tracker overlap checks reported OK. See BENCHMARK_STATUS.md for the actual sample counts and limitations.

A bug in the first run's target-path diagnostic was found: the code compared the physical volume name with the logical-volume name. The corrected comparison to TargetPV is in the current review branch. Re-run the workflow before relying on any target-path summaries; the committed first-run path summaries are null.

## What the model contains

- Primary: 2.5 GeV/c electron.
- Beam scenario: uniform 10 mm-radius disk at z = −100 mm and independent 1 mrad RMS x/y angular divergence; provisional, not confirmed DESY phase space.
- Six tracker planes: 20 × 20 mm², 50 μm silicon, z = −75, −50, −25, +25, +50, +75 mm; provisional assumptions.
- Hit smearing: 3 μm Gaussian; simplified assumed resolution.
- PLA model: C3H4O2 repeat-unit stoichiometry at 1.24 g/cm³; provisional, not a filament measurement.
- Electromagnetic configurations: Geant4 EM Option 3 and Option 4.

The four 16 × 16 × 16 mm³ coupons have about 50% CAD solid volume and are designed to approximate the material volume of a 16 × 16 × 8 mm³ homogeneous PLA slab. They are **nominally**, not physically verified, areal-density matched.

## Running in this repository

The active monorepo workflow is at .github/workflows/geant4-gyroid-smoke.yml (repository root). It sets its working directory to this folder and runs:
1. streamed STL file/facet checks and Python regression tests;
2. Geant4 Option 4 build, empty/slab controls and all four gyroid meshes;
3. Geant4 Option 3 build and network-4 mm / sheet-4 mm cross-checks;
4. path-diagnostic assertions and artifact upload, even when a later step fails.

The nested .github/workflows/geant4-gyroid-smoke.yml in this folder is retained as a standalone-project template; GitHub does not discover workflows nested below the repository's root .github/workflows.

Do not install Geant4 on a 4 GB machine. A workflow failure is useful diagnostic evidence; keep the full logs.

## CLI

```bash
./build-opt4/gyroid_g4 1000 empty 10001 2.5
./build-opt4/gyroid_g4 1000 slab 10002 2.5
./build-opt4/gyroid_g4 1000 network4 10003 2.5 geometry/network_4mm_submission_centered.stl
```

Command form:

`gyroid_g4 [events] [empty|slab|network4|network8|sheet4|sheet8] [seed] [momentum_GeV_c] [stl_path_for_mesh_modes]`

## Interpretation and release gates

Angle reconstruction uses only event ID, plane ID and smeared x/y hit positions. Truth columns and target path are excluded from classification. The target path is a separate Geant4 geometry diagnostic.

The 250–300-primary smoke samples are for geometry/import/navigation checks only. They do not establish tail probabilities or classification error rates.

Before treating gyroid results as evidence:
1. Require zero Geant4 tessellated-solid structure defects and verify reported volume/bounds.
2. Check target and tracker overlaps plus full logs for navigation warnings/stuck tracks.
3. Verify target path diagnostics against independent CAD ray tracing.
4. Recheck the homogeneous PLA slab using the Geant4-computed radiation length.
5. Increase statistics with independent seeds and use blinded holdout classification.
6. Confirm the facility/detector/beamline assumptions and actual printed coupon areal density.

## References

- Geant4 geometry documentation: https://geant4.web.cern.ch/documentation/dev/bfad_html/ForApplicationDevelopers/Detector/Geometry/geomSolids.html
- Geant4 G4TessellatedSolid source: https://github.com/Geant4/geant4/blob/master/source/geometry/solids/specific/include/G4TessellatedSolid.hh
- Geant4 11.4 release notes: https://geant4.web.cern.ch/download/release-notes/notes-v11.4.0.html
