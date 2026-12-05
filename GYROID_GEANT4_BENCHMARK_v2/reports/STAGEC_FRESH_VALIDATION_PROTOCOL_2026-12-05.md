# Fresh independent validation protocol for the amplitude-aware map classifier

**Protocol date:** 5 December 2026
**Status:** proposed protocol for review; no simulation dispatched
**Candidate:** standardized pixelwise distance on the seven existing detector-derived scattering maps

## 1. Purpose and decision boundary

This protocol tests whether the standardized pixelwise-distance classifier, developed using the five Stage-B training seed groups, distinguishes the four fixed gyroid classes on genuinely fresh Geant4 seed groups.

The prior Stage-B validation seeds 202612306–202612308 are spent: their class labels and failures have already informed the method search. They must not be used again as validation or final-test data for this candidate. The ten Stage-B final-test seeds 202612309–202612318 remain untouched and sealed.

This is a new validation stage. It does not retroactively make the original Stage-B gate pass, and it does not establish performance on physical printed coupons or at ELSA.

## 1.1 Simulation-source compatibility audit

The Stage-B fit/validation campaign records simulation source commit `1fd9bc3f7bbd8f2122d065580e2cbee0a3caec68`. A GitHub commit comparison against the repository baseline used for this Stage-C branch (`9c955efd068521b51b127fb658cb72b4e0d45b75`) showed no changes to the Geant4 C++ source directory, STL geometry files, `CMakeLists.txt`, or `environment.yml`; changes in that interval were documentation, the Stage-B evaluator/report, and its tests. The classifier-development and Stage-C files do not alter the transport code or geometry. The workflow nevertheless hashes all simulation sources, geometry, environment specification, evaluator, tests, protocol, and Stage-C workflow during preflight and requires the same hashes before fresh validation.

## 2. Locked training bank and candidate classifier

Use only the original five training seed groups: 202612301, 202612302, 202612303, 202612304, and 202612305.

Fit four cell-wise class templates from these five groups. Fit one pooled standard deviation per feature from valid cells in the training groups only. Do not use any fresh-validation map to fit, normalize, register, center, scale, weight, select, or calibrate the classifier.

For candidate class c and observed map set M, use the fixed score:

    S(c) = -(1/7) * sum over features f of [ mean over valid pixels p of ((M_f(p) - T_c,f(p)) / s_f)^2 ].

Choose the class with the largest score. The seven observables remain exactly those documented in TRAINING_ONLY_AMPLITUDE_AWARE_MAP_CV_2026-12-05.md. No additional features, feature weights, hyperparameter choices, cell reweighting, grid shifts, or image registration are allowed during this validation.

Primary input: target-minus-empty maps. Sensitivity output: target-only maps. The primary acceptance gate is evaluated only on target-minus-empty results; target-only is reported as a sensitivity analysis, not used to rescue a failed primary result.

## 3. Fresh validation sample

Proposed new seed groups: 202612319 through 202612328 inclusive.

For each seed group, generate exactly five runs: one empty control and one run for each of network gyroid 4 mm, network gyroid 8 mm, sheet gyroid 4 mm, and sheet gyroid 8 mm.

Use 20,000 requested primary electrons per run. This is 50 runs and 1,000,000 requested primary electrons total. The seed group is the independent resampling and withholding unit; four target predictions within the same seed group must not be counted as four independent experiments.

Use the same provisional Stage-B simulation scenario unless a documented facility-confirmed configuration requires a change before the protocol is frozen: Geant4 11.4.3, electromagnetic Option 4; 3.2 GeV/c electrons; Gaussian incident beam with sigma-x 4 mm and sigma-y 2 mm; RMS angular divergences 0.5 mrad (x) and 0.2 mrad (y); six 50 micrometer silicon tracker planes at z = -75, -50, -25, +25, +50, +75 mm; 20 x 10 mm2 tracker active area and 3 micrometer coordinate smearing; fixed analysis window x in [-8, 8] mm and y in [-4, 4] mm; 1 mm bins, minimum five tracks per cell, fixed origin/no registration.

These are simulation settings, not confirmed ELSA operating parameters. A change to beam, tracker, material, geometry, or analysis window requires a versioned protocol review before the fresh validation data are examined.

## 3.1 Training-bank retention and identity

The original Stage-B fit/validation Actions artifact (run 46912760636, artifact 15634677038) has a 30-day retention setting and is scheduled to expire on 1 January 2027. It contains both training and previously spent validation partitions; Stage-C must never extract the validation partition.

The scheduled workflow `.github/workflows/stagec-training-bank-mirror.yml` refreshes a separate `stagec-pinned-training-bank` artifact weekly with 90-day retention. While the original archive remains available, the mirror is rebuilt from that archive after verifying its full ZIP SHA-256. After the original expires, the refresh workflow rolls forward from the newest non-expired mirror. The Stage-C validation and CI workflows prefer the newest non-expired mirror and fall back to the original only before the first mirror exists.

Each source or mirror archive is safely filtered to the 75 files under `training/`. The data must pass the structural audit and the canonical SHA-256 digest of all 75 individual files must equal `1b19ac1c9f0ac1b6495d159c07d84c29c94d98902434b3bf65767fb5e48497f4`. Mirrors also carry the full audit JSON, which must match the extracted data. No archived validation or final-test data is extracted or used.

## 4. Pre-run source and data-integrity lock

Before dispatch, freeze and record SHA-256 hashes for: the standalone amplitude-aware evaluator; the seven-feature map builder and dependencies; the four submitted STL geometries; the simulation executable/source and physics-list configuration; the workflow definition and run configuration; the original Stage-B training archive provenance and the exact per-file training-bank digest; this protocol; and the acceptance-gate implementation.

The validation workflow must refuse to proceed if required source or geometry hashes differ from the frozen manifest. After simulation, create a manifest with an individual SHA-256 digest for every hit CSV, run log, and run-metadata file, plus the aggregate artifact digest. Verify all 50 expected runs and all metadata before classifier evaluation. A failed or incomplete simulation campaign is not an interpretable validation result.

The classifier may read only detector-observable columns event, plane, x_mm, and y_mm. Geant4 target-path fields, truth kinematics, target identity, seed labels, run names, and any other truth or bookkeeping field are forbidden as classifier inputs.

The preflight manifest records the installed Geant4 version, CMake version, Ninja version, C++ compiler version, Python analysis-package versions, and a sorted identity manifest for every installed conda package (name, version, build, channel, and available package checksums/URLs). Fresh validation compares these complete environment fingerprints with preflight and stops on any mismatch; Geant4 must be exactly 11.4.3.

## 5. Predeclared acceptance gates

There are 40 primary predictions: four classes for each of ten fresh seed groups. Evaluate the following on the target-minus-empty predictions:

| Criterion | Required result |
|---|---:|
| Overall accuracy | at least 80% (at least 32/40) |
| Balanced accuracy | at least 75% |
| Recall for each of the four classes | at least 70% (at least 7/10 for every class) |
| Seed-group bootstrap 95% lower bound for accuracy | greater than 25% |
| Within-seed label-permutation upper-tail p-value | less than 0.05 |

Use 10,000 bootstrap resamples of the ten complete seed groups, not individual class records. Use 10,000 permutations that shuffle the four class labels only within each seed group while keeping predictions fixed. Record the random generators and seeds used for these diagnostic procedures.

All five gates must pass. Report the full confusion matrix, per-class precision and recall, per-seed-group accuracy, score margins, missing-cell counts, and the target-only sensitivity results. Score margins are classifier scores, not calibrated probabilities.

## 6. Stop rules

Do not examine any fresh-validation labels or metrics until the simulation files, metadata audit, hashes, and frozen evaluator are complete.

Do not adjust the classifier, scales, threshold, map origin, bin width, feature set, or acceptance gates after seeing validation results.

If any gate fails, stop. The fresh validation set becomes development-informed and cannot be reused as an untouched validation set for a redesigned classifier. A redesigned method requires another new independent seed bank.

If all gates pass, archive the frozen analysis and validation artifact. Only then may the still-sealed seed bank 202612309–202612318 be run once as a final test using a separately locked evaluator/workflow hash. Do not use the old Stage-B final-test phase unchanged, because it locks the old Pearson evaluator.

Never run the final test when the fresh validation gate fails or is incomplete.

## 7. What passing would and would not establish

Passing would support simulation-level four-class discrimination under this fixed ELSA-like scenario and this predefined four-member geometry library. It would not establish arbitrary 3D reconstruction, general MCS tomography, superiority to XCT, material equivalence of the printed samples, robustness to all real beam/registration changes, or actual ELSA feasibility.

Written facility confirmation, exact filament/SDS/TDS documentation, and measured physical-coupon masses/dimensions remain independent requirements before the proposal can describe the experiment as feasible.
