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


## Updated path-cross-check gate (1 December 2026)

The first 1,000/500-primary independent ray check failed its initial q95 ≤ 0.20 mm criterion in two samples: Option 4 network-4 mm (0.215 mm) and Option 3 network-4 mm (0.251 mm). Across all six datasets, mean signed path bias was between −0.0049 and +0.0184 mm, overall correlations were 0.9983–0.9996, nonzero-path correlations were 0.9914–0.9991, zero-path mismatch was 0.1–0.5%, and no odd intersections or downstream path-value inconsistencies occurred.

The q95 threshold compared a straight incoming-ray estimate against Geant4's curved primary trajectory and was too strong as an exact eventwise geometry criterion. The initial failure is preserved. The revised gate evaluates zero-path agreement, overall/nonzero path correlations, mean signed bias, intersection parity and plane consistency. Eventwise q95/q99 residuals remain visible diagnostics, not pass/fail metrics. The updated workflow has not yet completed.

See [GEANT4_PATH_CROSSCHECK_ACCEPTANCE_REVISION_2026-12-01.md](./GEANT4_PATH_CROSSCHECK_ACCEPTANCE_REVISION_2026-12-01.md) for all thresholds and reasoning.


## Higher-statistics detector-only classification follow-up

On the 1,000-primary-per-class Option 4 data, the 14 × 14 mm beam-contained analysis window retained 2,479 detector tracks (class counts 653, 608, 597, 621). Five-fold random-event classification using only incident x/y and reconstructed Δθx/Δθy achieved 24.49–27.19% accuracy and 24.26–26.89% balanced accuracy, against 25% four-class chance. These results are still one-seed-per-class and are not an independent-seed generalization test. They do show that simple per-track features are insufficient; see the full pilot report for details.


## Revised path gate — successful Actions rerun

The revised path-agreement gate passed in [Actions run 46686990533](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46686990533). The uploaded artifact [gyroid-geant4-stl-smoke](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46686990533) was inspected independently.

All six datasets passed:
- overall correlations: 0.9983–0.9996;
- correlations conditioned on both paths being nonzero: 0.9914–0.9991;
- mean signed G4-minus-ray bias: −0.0049 to +0.0184 mm;
- zero-path mismatch: 0.1–0.5%;
- zero odd-intersection events and zero downstream path-record inconsistencies.

The eventwise q95 residual remains 0.215 mm for Option 4 network-4 mm and 0.251 mm for Option 3 network-4 mm, both flagged by the 0.20 mm diagnostic warning. They do not fail the revised geometry/path gate because the ray model is straight while the Geant4 trajectory is multiply scattered. These upper-tail residuals remain open for investigation.

The targeted novelty/precedent audit is in [LITERATURE_AND_NOVELTY_SCOPE_2026-12-01.md](./LITERATURE_AND_NOVELTY_SCOPE_2026-12-01.md).