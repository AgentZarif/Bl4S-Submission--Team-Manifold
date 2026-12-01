# Benchmark v2 status

**Status: first Geant4 gyroid smoke transport executed; path-diagnostic correction is in the current review branch.**

## What has actually run (2026-12-01)

The committed workspace logs show successful execution with Geant4 11.4.3. These are workspace run records, **not a GitHub Actions v2 run**.

| Configuration | Geometry | Requested primaries | Complete six-plane tracks | Accepted in 16 × 16 mm analysis window |
|---|---|---:|---:|---:|
| EM Option 4 | Network, 4 mm | 300 | 300 | 240 |
| EM Option 4 | Network, 8 mm | 300 | 300 | 237 |
| EM Option 4 | Sheet, 4 mm | 300 | 300 | 239 |
| EM Option 4 | Sheet, 8 mm | 300 | 300 | 227 |
| EM Option 3 | Network, 4 mm | 250 | 250 | 184 |
| EM Option 3 | Sheet, 4 mm | 250 | 250 | 208 |

The corresponding empty controls produced 598/600 complete tracks in Option 4 and 298/300 in Option 3. The Option 4 homogeneous slab control produced 599/600 complete tracks.

## Geant4 geometry/runtime checks

- All four STL meshes imported as G4TessellatedSolid.
- G4TessellatedSolid::CheckStructure() returned 0 for all four geometries.
- Geant4 volumes matched the independent signed-volume audit to the displayed precision:
  - Network 4 mm: 2045.54 mm³
  - Network 8 mm: 2045.63 mm³
  - Sheet 4 mm: 2060.83 mm³
  - Sheet 8 mm: 2048.78 mm³
- Target and all six tracker plane overlap checks reported OK! in each run.
- The six geometry logs contain no G4Exception, warning, error or stuck-track message.
- The logged PLA model is still provisional C3H4O2 at 1.24 g/cm³; Geant4 reports X0 = 315.424 mm for that assumed material.

These checks establish an initial successful import and transport smoke test. They do **not** establish a validated detector model, realistic beam phase space, stable classification performance, or physical feasibility.

## Important bug found in the first smoke run

The first v2 SteppingAction compared GetVolume()->GetName() to TargetLV, which is the logical-volume name. GetVolume() returns the physical placement, named TargetPV. As a result, the first run's hit coordinates and angle summaries were recorded, but no valid target_path_mm values were accumulated; all path-length summaries are null.

The correction now compares against the physical placement name TargetPV in this branch. The previously committed results remain historical pre-fix outputs and must not be used for target path-length conclusions. A rerun is required to populate the path diagnostic.

## Interpreting the first scattering summaries

- Smoke samples contain only 250–300 generated primaries per geometry.
- Option 4 has preliminary central-68% widths of roughly 0.68–0.86 mrad by axis before any exact detector response model.
- Tail-sensitive RMS values vary substantially, especially in the Option 3 network-4 mm sample. This is consistent with unstable tail estimates at low statistics; do not present those RMS values as class signatures.
- The empty reference is a separate 600-event or 300-event sample, so the current results are descriptive, not a calibrated hypothesis test.
- No blinded four-class classifier, cross-validation, confusion matrix, or misclassification interval exists yet.

## Completed engineering work

- Binary STL import and facet checks.
- Geant4 tessellated-solid closure check and geometry overlap checks.
- Geant4 version, EM option, seed, geometry, event count, PLA density and radiation length metadata.
- Hit-only angle reconstruction with explicit generated-event denominators.
- Central-width and tail-quantile summaries separated.
- Six Python regression tests passed in the committed workspace run.
- Corrected target physical-volume name comparison applied in the current branch.

## Remaining release gates

1. Re-run the v2 smoke workflow with the corrected target-path diagnostic; require non-null, positive path summaries for the four meshes.
2. Compare Geant4 primary-track material path lengths against an independent ray-tracing calculation on the exact same STL geometry and source-plane distribution.
3. Check homogeneous-slab widths against the Geant4-logged X0, retaining core and tail metrics separately.
4. Run multiple independent seeds and larger statistics only after the path/geometry cross-check passes.
5. Create a preregistered, blind classifier and estimate class confusion/error rates with independent holdout seeds.
6. Confirm DESY telescope materials, plane positions, resolution, active area, beam profile, trigger/readout, rates and sample-holder constraints.
7. Replace provisional PLA composition/density with a cited filament specification and measured/credible printed-coupon density; weigh coupons and measure areal density.
8. Complete the targeted literature comparison before making a novelty claim.

**Current decision:** Geant4 STL import and low-statistics transport smoke test — passed provisionally. Target-path diagnostics — failed in first run and corrected in this branch, pending rerun. Gyroid classification and BL4S experimental feasibility — not yet validated.
