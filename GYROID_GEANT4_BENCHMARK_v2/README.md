# Gyroid BL4S — Geant4 STL transport benchmark (v2)

**Purpose:** take the successful homogeneous-slab Geant4 benchmark to the next validation gate: import the four cleaned 16 mm gyroid STL geometries as actual Geant4 solids, test geometry closure/navigation, and produce first event-level scattering and material-path diagnostics.

**Important status:** this is a prepared remote-run package, **not yet compiled or executed**. Do not describe any gyroid result until the GitHub Actions workflow completes and its artifact is independently inspected.

## What changed from v1

1. Imports the four supplied binary STL meshes as `G4TessellatedSolid` objects.
2. Applies a z shift of −8 mm because the CAD meshes span x,y=[−8,8] mm and z=[0,16] mm; the transport target is centred at z=0.
3. Calls Geant4 `SetSolidClosed(true)` and `CheckStructure()` on each imported mesh. A non-zero defect bitmask aborts the run.
4. Prints mesh facet count, Geant4 solid volume and bounding extents.
5. Logs the Geant4 version, EM option, event count, seed, momentum and Geant4-computed PLA material radiation length / density in `run_metadata.json`.
6. Adds a primary-electron path-length diagnostic for the PLA target. The analysis uses only the six smeared x/y hits for angle reconstruction; truth columns and path length are not inputs to the angle fit.
7. Corrects generated-event accounting: the explicit run count is distinguished from the number of events that happened to produce at least one detector hit.
8. Reports central-68% widths and tail-sensitive RMS/quantiles separately. Quadrature subtraction of central quantile widths is explicitly marked as descriptive, not an exact non-Gaussian deconvolution.
9. Adds a reproducible percentile-bootstrap utility with explicit target/empty primary denominators and uncertainty-scope warnings.
10. Preserves CMake configure/build logs and uploads partial results even if a later workflow step fails.

## Supplied geometry

| Geometry | STL triangles | CAD solid volume (independent signed-volume audit) | Fill fraction of 16 mm cube |
|---|---:|---:|---:|
| Network, 4 mm pitch | 294,352 | 2,045.53 mm³ | 49.94% |
| Network, 8 mm pitch | 161,960 | 2,045.63 mm³ | 49.94% |
| Sheet, 4 mm pitch | 485,724 | 2,060.83 mm³ | 50.31% |
| Sheet, 8 mm pitch | 250,724 | 2,048.78 mm³ | 50.02% |

The CAD volumes are close to, but not mathematically identical to, a 50%-solid design. Physical coupons must be weighed and their areal density measured; “mass-matched” must remain “nominally matched” until then.

The included `analysis/audit_stls.py` performs a streamed binary-STL screen of file length, facet count, bounds, degenerate facets, stored-normal/winding consistency and signed volume. This screen **does not prove edge closure**. The Geant4 `CheckStructure()` result is an additional independent geometry check at runtime.

## Simulation configuration inherited from v1

- Primary: 2.5 GeV/c electron.
- Initial beam model: uniform 10 mm-radius disk and independent 1 mrad RMS x/y angular divergence at the source plane; provisional, not confirmed DESY phase space.
- Six tracker planes: 20 × 20 mm², 50 μm silicon, z = −75, −50, −25, +25, +50, +75 mm; provisional, not confirmed DESY tracker details.
- Hit smearing: 3 μm Gaussian; a simplified assumed resolution, not a detector digitisation model.
- PLA model: C3H4O2 repeat-unit stoichiometry at 1.24 g/cm³; provisional. The code logs the Geant4-computed radiation length of this model. It is not a substitute for the filament datasheet or measured density.
- Electromagnetic configurations: Geant4 EM Option 3 and Option 4.

The gyroid coupons are 16 × 16 × 16 mm³ solids with about 50% CAD solid volume, so they are designed to have approximately the same nominal PLA volume as an 8 mm-thick, 16 × 16 mm² homogeneous PLA control. This is an areal-density matching *design target*, not proof that fabricated coupons will match.

## Run using GitHub Actions

1. Create a public GitHub repository.
2. Upload the **contents** of this folder to its root, including `.github/workflows/geant4-gyroid-smoke.yml` and the four files in `geometry/`.
3. Commit and push.
4. Open **Actions → Geant4 gyroid STL transport smoke test → Run workflow**.
5. Download the artifact named `gyroid-geant4-stl-smoke` and send it for review.

The workflow first audits the STL files and runs Python tests, then builds both Geant4 EM options. Option 4 runs the empty/slab controls and all four meshes (300 primaries per mesh); Option 3 cross-checks network-4 mm and sheet-4 mm (250 primaries each). These are geometry/transport smoke samples, **not final-statistics samples**.

Do not install Geant4 locally on a 4 GB machine. The remote workflow is intended for that constraint. A workflow failure is useful diagnostic evidence; save the full log rather than relabelling it as a physics result.

## CLI

```bash
# Empty control
./build-opt4/gyroid_g4 1000 empty 10001 2.5

# Homogeneous PLA slab
./build-opt4/gyroid_g4 1000 slab 10002 2.5

# Actual STL geometry
./build-opt4/gyroid_g4 1000 network4 10003 2.5 geometry/network_4mm_submission_centered.stl
```

The command form is:

`gyroid_g4 [events] [empty|slab|network4|network8|sheet4|sheet8] [seed] [momentum_GeV_c] [stl_path_for_mesh_modes]`

## Output fields and interpretation

The hit CSV contains event ID, plane index, smeared x/y positions, a target-material path-length diagnostic, and truth-level direction/energy diagnostics. Only event ID, plane index and x/y hit positions enter the angle reconstruction. For downstream planes, `target_path_mm` stores the accumulated primary-track step length inside the PLA target; it is a geometry diagnostic and is not used to classify the structure. The optional `--beam-momentum-gev-c` sets the momentum used in a homogeneous-slab Highland reference; its default is 2.5 GeV/c.

The `analysis/bootstrap_hits.py` utility can be run on target/empty hit files to obtain percentile-bootstrap intervals. Always supply `--target-generated-events` and `--empty-generated-events`; inferring a denominator from hit event IDs cannot detect zero-hit primaries after the last recorded event. The mesh `angle_analysis.json` outputs are first-look distributions. With only a few hundred generated events they cannot establish a classification error rate, stable 99th-percentile tails, or experimental feasibility. A larger event campaign and blind template evaluation are separate gates after geometry closure/navigation passes.

## Release gates before treating a gyroid result as evidence

1. Geant4 import succeeds for every STL; `CheckStructure()` returns zero; reported volume and bounding box agree with the independently audited CAD file.
2. No geometry-navigation warnings, stuck tracks, or abnormal target-path distributions occur. Inspect full Actions logs.
3. Target/empty complete-track efficiency and acceptance are reported using the actual requested primary count, including zero-hit events.
4. The homogeneous slab still passes its central-width cross-check using the **logged Geant4 X0**, with RMS and tails reported separately.
5. Target path-length distributions are compared against independent CAD ray integration / prior reduced-order maps.
6. Only then increase statistics and run preregistered, blind template classification.

## References

- Geant4 `G4TessellatedSolid` documentation: a tessellated solid is a closed volume defined by triangular/quadrangular facets, with `AddFacet`, `SetSolidClosed`, and `CheckStructure` available. Geant4 requires facet vertices in anti-clockwise order when viewed from outside. See the official Geant4 documentation and source header linked below.
- Geant4 11.4 release notes.

https://geant4.web.cern.ch/documentation/dev/bfad_html/ForApplicationDevelopers/Detector/Geometry/geomSolids.html
https://github.com/Geant4/geant4/blob/master/source/geometry/solids/specific/include/G4TessellatedSolid.hh
https://geant4.web.cern.ch/download/release-notes/notes-v11.4.0.html

## Baseline audit supplements

The `reports/` folder contains a corrected analysis of the earlier uploaded v1 slab outputs, reproducible 1,000-replicate bootstrap summaries, and a streamed STL facet audit. The raw v1 hit CSVs are not bundled again. See `reports/README.md` and `reports/SLAB_REANALYSIS_NOTE.md`.
