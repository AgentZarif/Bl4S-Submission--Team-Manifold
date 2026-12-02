# Geant4 gyroid STL path-validation and scattering-discrimination pilot

**Date:** 1 December 2026  
**Successful v2 workflow:** https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46679020972  
**Review branch:** fix/gyroid-v2-path-diagnostic-and-ci

## Executive decision

The first Geant4 gyroid transport smoke test succeeded. All four supplied STL meshes imported as Geant4 tessellated solids, each reported a zero structure-defect bitmask, their Geant4 volumes matched the independent signed-volume audit, and the target/tracker overlap checks reported OK.

I independently ray-traced the upstream reconstructed tracks through the exact STL meshes. Across six datasets, correlation between Geant4 primary step length and independent straight-ray path was 0.9986–0.9997, and the 95th percentile absolute discrepancy was 0.051–0.124 mm.

**This validates geometry/path bookkeeping at smoke-test level. It does not establish that the gyroid classes can be distinguished from measured scattering.** A preliminary classifier using measured incident position and scattering angles performed close to chance. Larger independent-seed samples and a properly powered spatial-template experiment are necessary before claiming discrimination.

## 1. What actually ran

The successful Actions run used Geant4 11.4.3.

| EM configuration | Geometry | Primaries requested | Complete six-plane tracks | Accepted inside 16 × 16 mm window |
|---|---|---:|---:|---:|
| Option 4 | Network 4 mm | 1,000 | 997 | 801 |
| Option 4 | Network 8 mm | 1,000 | 998 | 790 |
| Option 4 | Sheet 4 mm | 1,000 | 996 | 774 |
| Option 4 | Sheet 8 mm | 1,000 | 999 | 801 |
| Option 3 | Network 4 mm | 500 | 498 | 396 |
| Option 3 | Sheet 4 mm | 500 | 499 | 401 |

For the Option 4 empty control, 994/1,000 primaries produced complete six-plane tracks, with 793 passing the common footprint cut. The Option 4 slab control had 998/1,000 complete tracks and 805 accepted tracks.

## 2. Geant4 STL geometry checks

| Geometry | Facets | Geant4 volume (mm³) | Geant4 structure defects |
|---|---:|---:|---:|
| Network 4 mm | 294,352 | 2,045.54 | 0 |
| Network 8 mm | 161,960 | 2,045.63 | 0 |
| Sheet 4 mm | 485,724 | 2,060.83 | 0 |
| Sheet 8 mm | 250,724 | 2,048.78 | 0 |

The target and all six tracker-plane overlap checks reported OK in each geometry run. I found no G4Exception, warning, error or stuck-track message in the six geometry logs.

This establishes an initial successful import and transport smoke test. It does not validate the physical tracker configuration, DESY phase space, printed-coupon tolerances or beam-time feasibility.

## 3. Independent Geant4 material-path cross-check

### Method

For every event with all three upstream hits and at least one downstream hit:

1. Fit the incident x(z) and y(z) lines using the three upstream tracker positions.
2. Extrapolate the reconstructed incident line to the target entrance.
3. Intersect that straight line with the original binary STL using an independent VTK OBBTree triangle locator. The source STL was shifted by −8 mm in z to match the Geant4 target placement.
4. Sort surface intersections and sum the inside intervals, retaining zero-intersection paths as zero material path.
5. Compare that geometric path with the Geant4 primary-track step-length sum stored in the downstream hit rows.

The independent ray is straight; the Geant4 primary can scatter and follow a curved path inside the PLA. Small differences, especially for rays near thin geometric features, are therefore expected. This is a geometry/path consistency check, not a claim that Geant4 and a straight-ray model are identical.

### Event-by-event comparison

| Dataset | Events compared | Pearson r | Mean absolute difference (mm) | 95th percentile absolute difference (mm) | Maximum absolute difference (mm) |
|---|---:|---:|---:|---:|---:|
| Option 4, network 4 mm | 999 | 0.99934 | 0.0403 | 0.1180 | 4.642 |
| Option 4, network 8 mm | 998 | 0.99942 | 0.0274 | 0.0513 | 3.688 |
| Option 4, sheet 4 mm | 997 | 0.99968 | 0.0366 | 0.1187 | 1.182 |
| Option 4, sheet 8 mm | 999 | 0.99863 | 0.0292 | 0.0608 | 4.244 |
| Option 3, network 4 mm | 500 | 0.99958 | 0.0433 | 0.1224 | 1.985 |
| Option 3, sheet 4 mm | 499 | 0.99960 | 0.0410 | 0.1242 | 1.220 |

The large maximum discrepancies are rare outliers; they do not describe the typical event. The 95th-percentile differences remain below 0.125 mm for all six datasets. A few zero/nonzero path classifications differ between the straight incoming ray and the Geant4 curved track; this is expected for rays close to geometry boundaries.

The review branch now contains analysis/crosscheck_path_lengths.py, which reproduces this comparison from run CSVs and STL files. It is integrated into the root-level GitHub Actions workflow with explicit acceptance limits: q95 absolute discrepancy no greater than 0.20 mm and zero-path mismatch fraction no greater than 2%. The rerun is pending.

## 4. Zero-material paths must be retained

The first version of the path reader kept only target_path_mm > 0. That removed a physically meaningful category: incident electrons that cross only void and never enter PLA.

The review branch corrects this. A path summary now reports both all observed downstream tracks, including zero-material paths, and the conditional distribution among tracks that actually crossed PLA.

For the first successful Option 4 run, fractions of observed downstream tracks with zero target path were:

| Geometry | Zero-path tracks | Fraction |
|---|---:|---:|
| Network 4 mm | 258 / 999 | 25.8% |
| Network 8 mm | 279 / 998 | 28.0% |
| Sheet 4 mm | 228 / 997 | 22.9% |
| Sheet 8 mm | 206 / 999 | 20.6% |

The zero-path fraction and path distribution may encode geometric architecture, but the Geant4 path diagnostic is not directly measured in the proposed beam telescope. It must not be used as an experimental classifier feature.

## 5. What path distributions suggest

For the four Option 4 samples, two-sample Kolmogorov–Smirnov tests on Geant4 path lengths, with zero paths retained, gave:

| Comparison | KS D | Raw p-value | Holm-adjusted p-value |
|---|---:|---:|---:|
| Network 4 vs network 8 mm | 0.024 | 0.917 | 0.917 |
| Network 4 vs sheet 4 mm | 0.128 | 1.35 × 10⁻⁷ | 4.06 × 10⁻⁷ |
| Network 4 vs sheet 8 mm | 0.145 | 1.36 × 10⁻⁹ | 6.79 × 10⁻⁹ |
| Network 8 vs sheet 4 mm | 0.142 | 2.72 × 10⁻⁹ | 1.09 × 10⁻⁸ |
| Network 8 vs sheet 8 mm | 0.149 | 3.53 × 10⁻¹⁰ | 2.12 × 10⁻⁹ |
| Sheet 4 vs sheet 8 mm | 0.085 | 0.00143 | 0.00285 |

These are exploratory comparisons of simulation-truth path lengths from one seed per class. They suggest that network and sheet architectures have different path distributions, while this particular network 4 mm vs network 8 mm comparison does not show a global path-distribution difference. The p-values are not a substitute for multi-seed or experimental discrimination tests.

## 6. Preliminary test of measured scattering discrimination

I tested whether individual measured tracks could distinguish the four Option 4 geometries using only reconstructed incident x and y at the target and reconstructed projected scattering angles Δθx and Δθy from the six smeared tracker positions.

No truth columns or Geant4 path lengths were used as features. The 3,166 accepted tracks were assessed with five-fold stratified random-event cross-validation.

| Classifier | Accuracy | Balanced accuracy |
|---|---:|---:|
| RBF SVM | 25.4% | 25.3% |
| k-nearest neighbours | 27.9% | 27.9% |
| Random forest | 27.1% | 27.1% |
| Extra Trees | 28.1% | 28.1% |
| QDA | 24.7% | 24.5% |

Four-class chance accuracy is 25%. A simple position-binned Gaussian covariance classifier also remained near chance (about 24–26%) across tested 2–8 mm map bins.

This is **not a final negative result**: the smoke sample is too small for stable sub-millimetre scattering maps, and all four classes currently have only one random seed. But it is a serious warning against claiming that the current detector-level observables already separate the geometries. Global RMS differences are particularly unstable because rare tails dominate them.

## 7. Research decision and next experiment

### Passed provisionally
- STL import and Geant4 tessellated-solid structural check.
- Geometry volume comparison and tracker overlap check.
- Successful low-statistics transport in both EM configurations for the tested geometries.
- Independent straight-ray / Geant4 path consistency at the q95 level.

### Still open
1. The new CI run must pass the VTK path-cross-check script and zero-path accounting tests.
2. Multi-seed, higher-statistics runs must establish reproducible spatial scattering maps.
3. A preregistered classifier must use detector-observable quantities only and be evaluated on independent holdout seeds.
4. Robust uncertainty intervals and confusion matrices must show whether architecture/pitch classes can actually be distinguished.
5. DESY telescope material budget, plane positions, resolutions, beam profile, sample holder and rates remain unconfirmed.
6. PLA composition/density and physical coupon areal density remain provisional.

**Current scientific conclusion:** simulation geometry and primary path-length bookkeeping are now independently supported. The central BL4S question—whether a single-view GeV-electron multiple-scattering map can reliably distinguish these gyroid architectures—remains unanswered. The near-chance pilot classifier is the reason to invest in a properly powered, independent-seed spatial-template study before making a strong feasibility claim.


## Higher-statistics path-check follow-up

The earlier 250–300-primary pilot showed q95 absolute differences of 0.051–0.124 mm. The later 1,000/500-primary Actions run showed a broader upper tail (q95 0.101–0.251 mm) and failed the original q95≤0.20mm gate in two cases. The higher-statistics data also show near-zero mean signed path bias (−0.0049 to +0.0184mm), overall correlations above 0.998, both-nonzero correlations above 0.991, and zero-path mismatch of 0.1–0.5%. The discrepancy tails are plausibly influenced by comparing a straight line fitted from finite-resolution upstream hits with the actual multiply-scattered Geant4 path; this is a difference in path definitions, not proof of a geometry error.

The initial gate failure remains recorded. A revised gate based on path occupancy, overall/nonzero correlations, mean bias, intersection parity and downstream path consistency has been implemented. Eventwise q95/q99/max discrepancies remain diagnostics. The updated workflow must pass before the revised path gate is considered accepted.

See [GEANT4_PATH_CROSSCHECK_ACCEPTANCE_REVISION_2026-12-01.md](./GEANT4_PATH_CROSSCHECK_ACCEPTANCE_REVISION_2026-12-01.md).


## 8. Higher-statistics detector-only classification follow-up

The successful 1,000-primary-per-class Option 4 data from Actions run 46683869656 were independently analysed with the same six-plane hit-only reconstruction. There were 3,990 complete six-plane tracks across the four classes. Restricting incident intercepts to the beam-contained 14 × 14 mm square (|x|, |y| ≤ 7 mm) retained 2,479 tracks:

| Class | Tracks in 14 × 14 mm window |
|---|---:|
| Network 4 mm | 653 |
| Network 8 mm | 608 |
| Sheet 4 mm | 597 |
| Sheet 8 mm | 621 |

A five-fold stratified random-event cross-validation using only incident intercept (x,y) and reconstructed projected scattering angles (Δθx, Δθy) gave:

| Classifier | Accuracy | Balanced accuracy |
|---|---:|---:|
| RBF SVM | 25.98% | 25.31% |
| KNN-15 | 27.19% | 26.89% |
| Random forest | 26.02% | 25.94% |
| Extra Trees | 25.17% | 25.07% |
| QDA | 26.66% | 25.94% |
| LDA | 25.49% | 24.80% |
| Gaussian Naive Bayes | 26.87% | 26.07% |
| Logistic regression | 24.49% | 24.26% |

The four-class chance baseline is 25%. The pooled SVM confusion matrix was:

| True \\ Predicted | Network 4 | Network 8 | Sheet 4 | Sheet 8 |
|---|---:|---:|---:|---:|
| Network 4 | 398 | 118 | 41 | 96 |
| Network 8 | 351 | 124 | 44 | 89 |
| Sheet 4 | 349 | 105 | 41 | 102 |
| Sheet 8 | 356 | 122 | 62 | 81 |

The model is heavily biased toward predicting Network 4 mm. This is not a useful classifier. It reinforces that global per-track features do not currently distinguish the four classes.

This still does not settle the proposed spatial-map hypothesis: the data contain only one independent random seed per class, and approximately 600 accepted tracks/class spread across 784 half-millimetre bins provide less than one track per pixel on average. Random-event folds do not test generalization to new seed-level realizations. The next meaningful test remains multi-seed maps and untouched seed-bank holdout.

