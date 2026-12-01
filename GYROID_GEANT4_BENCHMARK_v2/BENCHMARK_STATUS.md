# Benchmark v2 status

**Status: initial Geant4 gyroid transport and independent geometry/path audit completed; measured-scattering discrimination remains unproven.**

## Successful v2 transport run

The first complete v2 GitHub Actions run is [46679020972](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46679020972). It built Geant4 11.4.3 with EM Options 3 and 4, imported all four supplied STL meshes, and generated low-statistics hit datasets.

All four geometries reported Geant4 tessellated-solid structure defect bitmask 0. Geant4 volumes matched the independent signed-volume audit to displayed precision. Target and all six tracker-plane overlap checks reported OK. No G4Exception, warning, error or stuck-track message was found in the six geometry logs.

## Samples

| EM option | Geometry | Primaries requested | Complete six-plane tracks | Accepted in 16 × 16 mm window |
|---|---|---:|---:|---:|
| 4 | Network 4 mm | 1,000 | 997 | 801 |
| 4 | Network 8 mm | 1,000 | 998 | 790 |
| 4 | Sheet 4 mm | 1,000 | 996 | 774 |
| 4 | Sheet 8 mm | 1,000 | 999 | 801 |
| 3 | Network 4 mm | 500 | 498 | 396 |
| 3 | Sheet 4 mm | 500 | 499 | 401 |

## Independent path-length validation

A separate VTK OBBTree ray/triangle-intersection calculation used the incident line fitted from the three upstream tracker hits and the exact supplied STL. It was compared event-by-event with the Geant4 primary target step-length sum.

Across all six datasets, Pearson correlations were 0.9986–0.9997. Mean absolute differences were 0.027–0.043 mm and the 95th-percentile absolute differences were 0.051–0.124 mm. Larger rare discrepancies are expected because Geant4 tracks scatter and curve inside the target whereas the independent comparison uses the straight incoming line.

The reproducible script analysis/crosscheck_path_lengths.py and its root-level Actions workflow integration are in the review branch; the workflow rerun is pending.

## Analysis correction

The old path reader discarded target_path_mm=0. That omitted electrons which passed entirely through void. The review branch now retains zero-material paths, reports their fraction, and distinguishes all-track from conditional-on-material path summaries. A regression test was added for this case.

## Preliminary discrimination result

An exploratory 5-fold random-event classifier using only incident x/y and reconstructed Δθx/Δθy achieved 24.7–28.1% accuracy for four classes, against 25% chance. A simple position-binned covariance model was similarly near chance.

This is not a final negative result: one smoke seed per class and 1,000 primaries are insufficient for stable spatial maps. It is nevertheless a critical warning: reliable discrimination is **not yet demonstrated**, and global RMS differences are tail-dominated and unstable.

## Current gate decision

- **Geant4 STL import / closure / overlap:** provisional pass.
- **Primary path bookkeeping:** independently cross-checked at q95 level.
- **Zero-material path accounting:** corrected in review branch; CI rerun pending.
- **Detector-observable classification:** open; preliminary results near chance.
- **Real DESY and physical-coupon feasibility:** unvalidated.

See [GEANT4_GYROID_PATH_AND_DISCRIMINATION_PILOT_2026-12-01.md](./GEANT4_GYROID_PATH_AND_DISCRIMINATION_PILOT_2026-12-01.md) for the full numerical report and [SCATTERING_CLASSIFICATION_MULTI_SEED_PLAN.md](./SCATTERING_CLASSIFICATION_MULTI_SEED_PLAN.md) for the next dataset design.
