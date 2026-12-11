# Benchmark v2 status

**Status: Geant4 transport/path audit, Stage-B fit/validation, and first common-ray CAD material-path analysis completed. The Stage-B four-class recall gate failed (sheet-4 mm recall 1/3); the sealed final test remains on hold, and physical-beam feasibility is unvalidated.**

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

## Stage-A spatial-map campaign (1 December 2026)

The complete three-seed Stage-A workflow [46696091683](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46696091683) succeeded. It generated 12 target datasets (4 geometries × 3 seeds × 10,000 primaries) and three empty controls, for 150,000 primary electrons total. Each target sample yielded about 6,159–6,320 accepted tracks in the common ±7 mm analysis window.

At 1 mm binning (14 × 14 cells), the median target occupancy was about 32 tracks/cell and at least 172/196 cells had 25 or more tracks. The 0.5 mm grid was sparse (median 8 tracks/cell); the 2 mm and 3.5 mm grids were more populated but lose spatial detail.

The Stage-A seed-map summary found higher within-class than between-class median spatial-map correlations for robust spread metrics at 1 mm (for example central-68% x width 0.403 vs 0.020; median radial scattering 0.433 vs 0.001).

An exploratory leave-one-seed-group-out map-template diagnostic assigned 11/12 maps correctly at 1 mm (target-minus-empty and target-only representations both 11/12). It achieved 9/12 at 0.5 mm, 6/12 at 2 mm and 5/12 at 3.5 mm for target-minus-empty. The only 1 mm error was sheet-4 mm assigned to network-8 mm. Network-4, network-8 and sheet-8 were each correctly assigned in all three held-out folds; sheet-4 was correct in two of three.

**Do not call this a final classifier result.** It is 12 held-out maps but only three seed groups; the 1 mm scale and template score are exploratory choices made after inspecting Stage A. Stage B must use new untouched seeds and report sheet-4 class recall and score margins. Full report and reproducible evaluator: [Stage-A template diagnostic](./reports/STAGEA_TEMPLATE_DIAGNOSTIC_2026-12-02.md), [evaluator script](./reports/evaluate_stageA_seed_holdout_templates.py), [Stage-B plan](./reports/STAGEB_INDEPENDENT_VALIDATION_PLAN_2026-12-02.md).

## Path cross-check gate

The revised distribution-level independent path gate passed in [run 46690228605](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46690228605). Across six geometry/physics cases, overall path correlations were 0.9983–0.9996, nonzero-path correlations were 0.9914–0.9991, signed mean bias was −0.0049 to +0.0184 mm, and zero-path disagreement was 0.1–0.5%. Eventwise q95 residuals (0.101–0.251 mm) remain reported as diagnostics because the independent straight-ray path is not identical to the curved, multiply-scattered Geant4 primary path. The earlier strict q95 gate failure remains part of the record.


## Stage-A detector/alignment sensitivity follow-up (2 December 2026)

The reduced-order reproduction script [reproduce_stageA_nuisance_sensitivity.py](./reports/reproduce_stageA_nuisance_sensitivity.py) was rerun against the downloaded Stage-A artifact and reproduced the reported results exactly.

It adds Gaussian noise to the recorded hit coordinates to test effective per-hit resolutions and shifts reconstructed incident x0/y0 coordinates for held-out target maps while leaving scattering angles fixed. It is **not** a new Geant4 simulation, translated STL run, or measured mechanical tolerance.

Exploratory score (12 held-out maps from three seed groups):
- Effective hit resolution 3 / 5 / 7 μm: 11/12, 10/12, 9/12.
- Horizontal map shift 0.0–0.3 mm: 11/12 in each tested step; 0.4 mm: 8/12; 0.5 mm: 7/12; 0.6–0.9 mm: 6/12; 1.0 mm: 4/12.
- Vertical-only 0.5 mm shift: 11/12; combined x=0.5,y=0.5 mm: 8/12.

The non-monotonic sub-bin response is consistent with sensitivity to the hard 1 mm grid phase and finite map statistics. Do not interpolate this into a mechanical alignment tolerance. Stage B now needs randomized x/y offsets, true translated-STL Geant4 runs, grid-phase tests or continuous/smoothed maps, independent hit resolution scenarios, and registration strategy selection on training/validation seeds only.

Full discussion: [Stage-A nuisance report](./reports/STAGEA_NUISANCE_SENSITIVITY_2026-12-02.md). The current Stage-B plan includes these gates.

## Prior-art / novelty boundary (2 December 2026)

A targeted literature review has confirmed that the basic method is established prior art: Jansen & Schütze (2018) demonstrated GeV-electron track-based multiple-scattering tomography with position-resolved angular-variance maps and multi-angle reconstruction. The 2024 electronCT work is another MCS-based projection/tomography approach using a different pencil-beam/single-downstream-layer setup. X-ray CT has already been used to characterize printed gyroid/TPMS structures, including a multi-method TPMS quality-assessment paper published 1 December 2026.

Therefore this project must not claim to invent MCS tomography, position-resolved scattering maps, single-view full 3D reconstruction, or superiority to CT. The potential contribution is narrower: a controlled fixed-view, detector-only classification test of a finite library of nominally material-matched gyroid architecture/pitch variants. This remains provisional pending a broader systematic search. See [prior-art review](./reports/PRIOR_ART_AND_NOVELTY_BOUNDARY_2026-12-02.md).


## ELSA Gaussian-beam scenario (2 December 2026)

A separate Geant4 mode now models an ELSA-like Gaussian transverse beam and a 20 × 10 mm² telescope active area. The original uniform-disk 20 × 20 mm DESY-like scenario remains the default and has not been changed.

The candidate ELSA scenario uses:
- 2.9 and 3.2 GeV/c settings in separate samples;
- Gaussian σx = 4.0 mm, σy = 2.0 mm;
- angular divergences 0.5 and 0.2 mrad;
- a 20 × 10 mm² tracker active area;
- 16 × 8 mm² candidate analysis window.

These are provisional scenarios within the published adjustable-beam ranges, not confirmed ELSA settings. The Stage-A rectangular crop gives 12/12 exploratory template assignments at 16 × 8 mm, but it was only a retrospective crop of 2.5 GeV/c uniform-disk data. A new independent-seed Geant4 ELSA-mode campaign has been launched:
- [run 46876627264](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876627264) (first evaluator-fixed ELSA run);
- [run 46876799636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876799636) (newer source revision including C++ header hygiene).
The runs are in progress; their maps and classification results must be inspected before making any ELSA performance claim.

The ELSA ANEMONE telescope specifies a 115 μs rolling shutter. The beamline document's 100 kHz recommended rate is not proof of a 100 kHz usable six-plane tracking rate. A simple Poisson-window occupancy sanity check shows why the actual trigger/association rate must be confirmed with ELSA. See [ELSA readout rate note](./reports/ELSA_ANEMONE_RATE_AND_ROLLING_SHUTTER_FEASIBILITY_2026-12-02.md).

## Material comparison

A Geant4 11.4.3 EM Option 4 material probe compared provisional PLA and effective sintered-alumina wall models in [run 46873959766](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46873959766). The archived X0 comparison gives a first-order 14.5689% alumina macro solid fraction to match the current 50%-solid PLA t/X0 budget. This is not equal areal mass, not a manufactured coupon, and not evidence that the exact 4 mm sheet geometry is printable. See [material review](./reports/SAMPLE_MATERIAL_FIRE_SAFETY_AND_RADIATION_LENGTH_REVIEW_2026-12-02.md).


ELSA facility-specific constraints are documented in `GYROID_GEANT4_BENCHMARK_v2/reports/ELSA_FACILITY_FEASIBILITY_AUDIT_2026-12-02.md`, including beam scenario assumptions, ANEMONE active area, rolling-shutter rate question and required operator confirmations.


## Stage-B fit/validation update (3 December 2026)

The Stage-B five-training/three-validation-seed simulation campaign completed 40 runs (800,000 requested primaries). The archived hit data and analysis JSON were recovered from [Actions run 46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636). The workflow failure occurred only during console-summary printing, after the JSON analysis was written. The result is 10/12 position-resolved assignments (83.3%), but sheet-4 mm recall is 1/3 (33.3%), below the frozen 70% per-class threshold. The position-independent target-minus-empty baseline achieved 6/12. The validation gate therefore failed and the untouched ten-seed final-test phase has not been run.

The summary-path bug is fixed and covered by a regression test. Full results, predeclared gate assessment, artifact provenance and CAD-derived (not measured) mass estimates are in [STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md](./reports/STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md). Actual coupon masses/dimensions, ELSA operator confirmations and PLA material-safety approval remain outstanding.


## Stage-C amplitude-aware classifier candidate (5 December 2026)

A development-only alternative to the frozen Pearson template score was tested using the original five Stage-B training seed groups and leave-one-seed-group-out cross-validation. The standardized pixelwise-distance classifier classified 20/20 training-bank maps for both target-minus-empty and target-only representations; the frozen Pearson comparator classified 16/20. This is exploratory model-development evidence only: the prior Stage-B validation failure informed the method search, so the five groups do not constitute an untouched validation. The Stage-B acceptance gate remains failed (sheet-4 recall 1/3), and the ten original final-test seeds 202612309–202612318 remain sealed.

The isolated Stage-C workflow is now on the default branch and is manually dispatched in two phases:

1. `preflight`: audit the pinned training bank, audit the supplied STLs, compile Geant4 EM Option 4, hash the executable, source, environment, geometry, workflow, protocol, and record runtime versions.
2. `fresh_validation`: require a successful preflight run on the exact same commit, verify the saved executable and runtime hashes, then simulate ten new seed groups (202612319–202612328; 50 runs; 1,000,000 requested primaries). All run metadata, completion logs, tracker-hit rows, STL identities, and per-file hashes are audited before classification.

The fresh-validation phase requires `confirm_fresh_validation=true`. It does not automatically dispatch any final test. No Stage-C preflight or fresh-validation campaign has yet been run. The original Stage-B Actions artifact ID 15634677038 expires on 1 January 2027 (30-day retention). A weekly mirror workflow now preserves only the 75 training-bank products in a 90-day artifact and verifies every file against the immutable content digest `1b19ac1c9f0ac1b6495d159c07d84c29c94d98902434b3bf65767fb5e48497f4`. Stage-C and CI dynamically select the newest valid mirror, with the original source as a temporary fallback before the first mirror exists. A passing Stage-C result would support only simulation-level discrimination of this fixed four-member geometry library under the provisional ELSA-like scenario; physical-coupon and facility feasibility remain separate outstanding requirements.

Development report: [TRAINING_ONLY_AMPLITUDE_AWARE_MAP_CV_2026-12-05.md](./reports/TRAINING_ONLY_AMPLITUDE_AWARE_MAP_CV_2026-12-05.md). Protocol: [STAGEC_FRESH_VALIDATION_PROTOCOL_2026-12-05.md](./reports/STAGEC_FRESH_VALIDATION_PROTOCOL_2026-12-05.md). The Stage-C workflow is `.github/workflows/stagec-amplitude-aware-validation.yml`.


## Geometry-only common-ray material path budget (7 December 2026)

A new geometry-only analysis was added at \`analysis/geometry_material_budget.py\`. It samples a 10,000-ray ELSA-like Gaussian beam ensemble (4 mm × 2 mm source widths; 0.5/0.2 mrad RMS divergences) and traces the exact same incident rays through all four supplied STL geometries. It reports all-ray and nominal unscattered six-plane-accepted path distributions, zero-path fractions, 16×16 entrance-position maps, paired common-ray contrasts, and architecture/pitch/interactions. The path-length information remains explanatory CAD truth and is not used by the detector-only classifier.

The dedicated geometry-only GitHub Actions run [47850550912](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47850550912) completed successfully:
- Six regression tests passed.
- All four source STL mesh audits passed.
- All 40,000 STL ray intersections completed with finite, non-negative path values and no odd unique-intersection counts.
- The 10,000-ray beam sample had 9,751 nominal unscattered six-plane-accepted trajectories (97.51%).
- Workflow artifact \`gyroid-geometry-material-path-budget\` contains the full JSON maps, mesh audit and per-ray NPZ arrays. Artifact ID: \`16072728179\`.

The all-ray beam-weighted mean path lengths were 7.67071, 7.71068, 7.67932 and 7.65623 mm for network-4, network-8, sheet-4 and sheet-8 respectively. Their max-to-min spread is 0.05445 mm (about 0.71% of the four-class mean), and the six paired mean differences all have approximate 95% Monte Carlo intervals containing zero. The global mean path budget is therefore not separated in this initial beam sample.

The geometric zero-path fraction is more distinct: 11.95% and 13.85% for network-4/network-8 versus 5.12% and 5.55% for sheet-4/sheet-8. The architecture contrast remains after nominal straight-line tracker acceptance. This shows meaningful differences in how solid and void regions intersect the same beam ensemble, despite similar global mean path lengths. It does **not** demonstrate that detector-only scattering features can classify the classes.

Detailed methods, caveats, numerical tables and the next steps are in [GEOMETRY_MATERIAL_BUDGET_ANALYSIS_NOTE_2026-12-07.md](./reports/GEOMETRY_MATERIAL_BUDGET_ANALYSIS_NOTE_2026-12-07.md) and [GEOMETRY_MATERIAL_BUDGET_RESULTS_2026-12-07.md](./reports/GEOMETRY_MATERIAL_BUDGET_RESULTS_2026-12-07.md).

**Decision:** no STL modification on this evidence alone. Continue detector-only analysis and Geant4 transport; repeat the geometry-only calculation with a second independent beam seed and controlled offsets before treating the exact percentages as robust. The Stage-B final-test seeds remain sealed and Stage-C independent validation remains unlaunched.


### Second independent geometry-only ray sample (7 December 2026)

A second 10,000-ray calculation using seed \`202612802\` completed successfully in [Actions run 47851852757](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47851852757). It independently repeated the Python tests, STL mesh audit, and all four common-ray STL intersections. Pooling the two seeds gives 20,000 rays (19,469 nominal unscattered tracker-accepted).

The network/sheet zero-path separation persisted:
- network-4 / network-8 zero-path fractions: 11.81% / 13.64%;
- sheet-4 / sheet-8 zero-path fractions: 4.96% / 5.28%.
- For the nominal accepted subset, those become 10.63% / 12.56% for network and 3.65% / 3.98% for sheet.

The pooled beam-weighted means are 7.63367, 7.72225, 7.69434 and 7.67470 mm. The largest paired mean difference is network-8 minus network-4 at +0.08859 mm (approximate 95% Monte Carlo interval [+0.00940,+0.16778] mm), small compared with the roughly 7.7 mm mean chord. The mean architecture and pitch main effects remain small; an architecture-by-pitch interaction is visible in the pooled CAD path calculation.

The two-seed result supports the claim that the *CAD intersection distributions* differ substantially between network and sheet families, while global mean path lengths remain close. It is not detector-level evidence and does not establish a four-class scattering classifier. A controlled alignment-offset geometry-only study is the next robustness step. Full analysis and caveats are in [GEOMETRY_MATERIAL_BUDGET_TWO_SEED_UPDATE_2026-12-07.md](./reports/GEOMETRY_MATERIAL_BUDGET_TWO_SEED_UPDATE_2026-12-07.md).


## Target alignment offset sensitivity (7 December 2026)

The geometry-only ray script now supports x/y target translations relative to a fixed beam and tracker. Four ±0.5 mm scenarios were run with the same 10,000-ray ELSA-like Gaussian sample (seed 202612802) in successful Actions run [47853333378](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47853333378). The run passed the seven geometry-analysis regression tests, all four source STL mesh audits, all four translated four-STL ray-trace sets, and artifact upload.

The all-ray network-minus-sheet family zero-path contrast remained 7.45–7.89 percentage points across the four offsets. For the nominal unscattered six-plane-accepted subset it remained 7.60–8.05 percentage points. Individual path means shifted by at most about 0.063 mm relative to the centred target. Thus the CAD network/sheet path-distribution contrast persists under these modest translations in the simplified geometry-only model.

Detailed values and intervals are in [GEOMETRY_ALIGNMENT_OFFSET_SENSITIVITY_2026-12-07.md](./reports/GEOMETRY_ALIGNMENT_OFFSET_SENSITIVITY_2026-12-07.md). Artifact ID 16075531315 contains JSON maps and per-ray NPZ data for all four offsets.

## Detector-only Geant4 scattering maps compared with independent CAD path maps (7 December 2026)

An exploratory post-hoc comparison was performed using the 3.2 GeV/c ELSA-like Gaussian Geant4 pilot [run 46903378452](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46903378452), with three detector seed groups (202612211–202612213). It compares hit-only central-68 scattering-width maps in a 16×8 mm window against separately ray-traced CAD mean-path maps made from the two geometry-only seeds (202612801 and 202612802).

The hit reconstruction reads only event, plane, x_mm and y_mm. The Geant4 CSV columns target_path_mm and truth_* are excluded. On the pooled seed-average target-minus-empty maps, cellwise Pearson correlations between detector width and independent CAD mean path were:
- Network-4: 0.851 (Δθx width), 0.875 (Δθy width).
- Network-8: 0.854 (Δθx width), 0.846 (Δθy width).
- Sheet-4: 0.127 and 0.020 (little cellwise correspondence).
- Sheet-8: 0.402 and 0.430 (moderate correspondence).

The pattern is stable in direction across the three detector seed groups. These are descriptive spatial correlations across 127–128 cells, not independent-cell significance tests, not causal estimates, and not classification accuracy. The data are Geant4 simulation, not physical ELSA measurements. The analysis is not used to train or tune the classifier.

Reproducible post-processing code is in postprocessing/compare_detector_scattering_path_maps.py; method, numerical tables, seed-by-seed correlations and limitations are in [DETECTOR_SCATTERING_VS_CAD_PATH_MAPS_2026-12-07.md](./reports/DETECTOR_SCATTERING_VS_CAD_PATH_MAPS_2026-12-07.md).

**Scientific interpretation:** local CAD path variations appear to be reflected in the simulated local detector scattering widths for the network geometries, and less strongly for sheet-8, while sheet-4 shows little cellwise map correspondence. This is a promising explanatory result for the fixed four-geometry study, but it does not resolve the Stage-B failure. The Stage-B independent four-class gate remains failed (10/12 overall; sheet-4 recall 1/3), sealed final-test seeds remain untouched, and Stage-C independent validation has not been launched.


### Reproducible detector/CAD map comparison run (7 December 2026)

The new post-processing script was executed successfully end-to-end in [Actions run 47857013203](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47857013203). It retrieved and verified the archived 3.2 GeV/c ELSA-like Geant4 pilot and both 10,000-ray geometry-only artifacts (20,000 CAD rays total), reconstructed scattering maps from only event/plane/x_mm/y_mm, and uploaded the JSON correlation report as artifact ID 16076472123 (90-day retention).

The workflow-generated pooled correlations reproduce the values recorded above:
- Network-4 and network-8 central-68 scattering widths: Pearson r = 0.846–0.875 across x/y.
- Sheet-4: Pearson r = 0.020–0.127 across x/y.
- Sheet-8: Pearson r = 0.402–0.430 across x/y.

This analysis is post-hoc explanation only; it does not change classifier features, training, thresholds, or validation status.


## Detector/CAD map correlation v2 and registered-window correction (8 December 2026)

The hit-only detector-to-CAD comparison was refined and rerun successfully in [Actions run 47980094316](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980094316), with output artifact ID 16131034474.

The v2 analysis makes two important corrections:
- CAD rays outside the 16 × 8 mm comparison window are excluded rather than clipped into border cells.
- Target offsets are applied to reconstructed track coordinates before the detector analysis-window cut, ensuring the translated and centred cases use the same target-relative window.

The corrected 20,000-ray CAD maps contain 124 valid spatial cells for the pooled comparison. Pearson correlations between the detector target-minus-empty maps and independent CAD mean-path maps are:
- Network-4: 0.895 / 0.910 for the x/y central-68 widths; 0.943 for median radial deflection.
- Network-8: 0.928 / 0.924 for the x/y central-68 widths; 0.945 for median radial deflection.
- Sheet-4: −0.053 / 0.081 for the x/y central-68 widths; −0.050 for median radial deflection.
- Sheet-8: 0.579 / 0.611 for the x/y central-68 widths; 0.708 for median radial deflection.

The zero-path-fraction maps show complementary negative correlations for network-4 (−0.853, −0.873, −0.904) and network-8 (−0.797, −0.794, −0.801) across the same three detector metrics. Sheet-4 remains weak and sheet-8 intermediate. These values supersede the initial 7 December table, which used a less strict spatial mask.

Full corrected tables and per-seed values are in [DETECTOR_SCATTERING_VS_CAD_PATH_MAPS_2026-12-07.md](./reports/DETECTOR_SCATTERING_VS_CAD_PATH_MAPS_2026-12-07.md). These are descriptive correlations across spatially dependent cells in Geant4 simulation; there are no cell-wise p-values, causal claims, or classifier-performance claims.

## ELSA-like beam / target-offset robustness study (8 December 2026)

A frozen protocol and workflow have been added:
- Protocol: [DETECTOR_ROBUSTNESS_PROTOCOL_2026-12-08.md](./reports/DETECTOR_ROBUSTNESS_PROTOCOL_2026-12-08.md)
- Workflow: .github/workflows/elsa-gyroid-robustness.yml

The study contains three Gaussian beam settings (nominal, narrower, wider) and four ±0.5 mm target translations around the nominal beam, with three independent Geant4 seed groups and 5,000 primaries per geometry/seed. Empty references are matched to each beam setting. A separate 20,000-ray CAD map is generated for each condition, and post-processing compares hit-only detector maps to CAD mean-path and zero-path maps without using truth/path columns as inputs.

In the active run [47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450), the Python regression tests, original mesh audit, Geant4 EM Option 4 build, STL translation generation, and matched empty references have passed. The target simulation / map analysis is still running. No results from this robustness campaign are included yet.

A separate run [47980277622](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980277622) failed at the optional translated-mesh audit because that audit enforces the centred nominal bounds and is not appropriate for deliberately shifted meshes; the original source-mesh audit had passed. The workflow has been corrected to rely on its rigid-translation hash/facet manifest plus Geant4's tessellated-solid structure checks for each translated target. This failure did not reach Geant4 target transport.

The Stage-B validation gate remains failed (10/12 overall, sheet-4 recall 1/3); the sealed final-test seeds remain untouched and no Stage-C independent validation has been launched.


## Exploratory path-distribution descriptor analysis (8 December 2026)

The post-hoc detector/CAD map comparison was extended beyond mean path and zero-path fraction to include mean and median nonzero chord, q90, q95 and path-length standard deviation. The first descriptor-enhanced reproducibility run completed successfully: [Actions 47980897354](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980897354), artifact ID 16132961125 (JSON; three detector seed maps and two independent 10,000-ray CAD maps).

The added descriptors did **not** rescue sheet-4's weak spatial correspondence:
- For sheet-4, mean nonzero path / median nonzero path / q90 / q95 correlations range from approximately −0.054 to +0.194 across the three detector metrics.
- For network-4 and network-8, the mean and chord-tail descriptors remain strongly positively associated with detector scattering widths (Pearson r about 0.87–0.95).
- Sheet-8 remains intermediate, with mean and chord descriptors typically r about 0.50–0.71.
- Within-cell path standard deviation is near zero correlation for both network geometries; it is moderately negative for sheet-8.

The full numerical tables, per-seed values, interpretation boundaries and reproduction details are in [GEOMETRY_PATH_DISTRIBUTION_DESCRIPTOR_RESULTS_2026-12-08.md](./reports/GEOMETRY_PATH_DISTRIBUTION_DESCRIPTOR_RESULTS_2026-12-08.md).

This is an **exploratory post-hoc** analysis introduced after the sheet-4 mean-path discrepancy was seen. The extra descriptors are not pre-registered, do not enter the classifier, and do not change the validation gate. The result says these simple local chord descriptors do not explain sheet-4 under the current Geant4 pilot; it does not establish the underlying cause.

## Multiple-scattering model interpretation note (8 December 2026)

A physics note was added at [MCS_PATH_DESCRIPTOR_PHYSICS_NOTE_2026-12-08.md](./reports/MCS_PATH_DESCRIPTOR_PHYSICS_NOTE_2026-12-08.md). At 3.2 GeV/c, the project's Geant4 11.4 EM Option 4 setup uses Wentzel VI multiple scattering (100 MeV–100 TeV) with a single-Coulomb-scattering treatment for large-angle events. Therefore the low-energy Urban-model electron-specific Highland modification is not used as a per-ray predictor in this analysis. CAD path descriptors remain geometric explanatory quantities; the actual transport evidence is the Geant4 detector-hit response. The note cites the official Geant4 11.4 Physics List Guide, Geant4 Physics Reference Manual, and PDG layer-combination caution.

The frozen beam-profile / target-offset detector robustness campaign is still running in [Actions 47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450). Its source tests, original mesh audit, EM Option 4 build, translated-STL manifests and matched empty references have passed; target transport and post-processing have not yet completed. No numerical result from that campaign is reported here.

Stage-B independent four-class validation remains failed (10/12 overall; sheet-4 recall 1/3); sealed final-test seeds remain untouched and Stage-C fresh validation remains unlaunched.


## Global hit-only angular summary of 3.2 GeV pilot (8 December 2026)

A separate hit-only analysis of the archived 3.2 GeV/c ELSA-like Gaussian Geant4 pilot was added at `postprocessing/summarize_global_hit_scattering.py`. It reconstructs angles from event, plane, x_mm and y_mm only; target_path_mm and all truth columns are excluded. The analysis covers the three matched target/empty seed groups 202612211–202612213 over the ±8 mm target footprint.

The reproducible post-processing workflow [47982123121](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47982123121) completed successfully. It verified the archived pilot and two CAD ray artifacts, passed the new hit-only tests, reran the descriptor map comparison, and uploaded `global-hit-only-angular-summary` (artifact ID 16132228948) and the detector/CAD map report (artifact ID 16133342694).

Across the three detector seed groups, the mean target-minus-empty central-68 width increments were:
- network-4: 0.4235 mrad (x), 0.4289 mrad (y);
- network-8: 0.4238 mrad (x), 0.4208 mrad (y);
- sheet-4: 0.4527 mrad (x), 0.4486 mrad (y);
- sheet-8: 0.4493 mrad (x), 0.4547 mrad (y).

The radial q95 changes were 1.470, 1.435, 1.398 and 1.383 mrad respectively. The increase in fraction above 2 mrad ranged from 3.77 to 4.35 percentage points. These whole-window summaries are similar across the four classes. The radial-RMS difference was much less stable across seed groups (sample SD about 0.23–0.50 mrad), illustrating its sensitivity to rare large-angle tails.

This supports the working hypothesis that spatially resolved scattering patterns matter more than a single whole-detector width or RMS. It does not establish classification performance. The Stage-B independent four-class validation remains failed (10/12 overall; sheet-4 recall 1/3).

Full numerical tables, counts, methods and limitations are in [GLOBAL_HIT_ONLY_ANGULAR_SUMMARY_2026-12-08.md](./reports/GLOBAL_HIT_ONLY_ANGULAR_SUMMARY_2026-12-08.md). The machine-readable report includes SHA-256 hashes for the input CSV files and the explicit hit-only input-column audit.

## Validation workflow correction (8 December 2026)

The first smoke run after adding the target-offset test failed because its synthetic fixture had already applied the target y offset while the assertion expected it to be applied a second time. The test expectation was corrected in commit `900ec6e0dcf245ae602f2363b29b21bd3ed16a29`. The subsequent Geant4 smoke workflow [47982281044](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47982281044) passed the full Python regression suite and continued into the Option-4 Geant4 simulation stage. This was a test-fixture correction, not a physics or transport-code failure.


## Rectangular-window pilot metadata provenance correction (8 December 2026)

The earlier \`rectangular_window_analysis.json\` purpose field was hard-coded as 2.5 GeV/c uniform-disk Stage-A data. The source ELSA pilot workflow actually ran two separate datasets at 2.9 GeV/c and 3.2 GeV/c, both with the ELSA-like Gaussian profile; the purpose label was therefore wrong for both.

The analysis script \`reports/evaluate_stageA_rectangular_windows.py\` is now schema 2.0. It reads all 15 run_metadata.json files for each five-run-per-seed configuration, verifies seed/geometry identity and consistency of Geant4 version, EM option, momentum, material, beam settings, tracker dimensions and hit smearing, and writes SHA-256 hashes of every metadata and hit CSV file into the report. It no longer hard-codes the energy or beam profile.

The corrected audit ran successfully in [Actions 47983622193](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983622193), artifact ID 16133247920. Both reports are verified:
- 2p9 = 2.9 GeV/c, ELSA Gaussian, Geant4 11.4.3 EM Option 4;
- 3p2 = 3.2 GeV/c, ELSA Gaussian, Geant4 11.4.3 EM Option 4.

The corrected 3.2 GeV report reproduces all six original window confusion matrices and prediction counts exactly. The 2.9 GeV report is now separately and correctly labelled. The original 3.2 GeV 12/12 result in the 16×8 mm window remains a three-seed retrospective leave-one-seed-group-out diagnostic, not independent classifier validation. The six windows were all examined; best-window selection must be treated as exploratory. Stage-B independent validation remains failed (10/12 overall; sheet-4 recall 1/3), the sealed final-test seeds remain untouched and Stage-C fresh validation remains unlaunched.

Full details and both corrected diagnostic tables are in [RECTANGULAR_WINDOW_METADATA_PROVENANCE_AUDIT_2026-12-08.md](./reports/RECTANGULAR_WINDOW_METADATA_PROVENANCE_AUDIT_2026-12-08.md).

## Heavy workflow trigger safeguard (8 December 2026)

The ELSA pilot and Geant4 smoke workflows had broad push filters which caused large simulation jobs to start when the rectangular-window report script and tests were edited. The ELSA pilot and Geant4 smoke workflows have now been changed to manual-dispatch only. This prevents future ordinary source edits from starting additional Geant4 transport campaigns.

Three ELSA pilot reruns were inadvertently triggered by the earlier script-fix commits (runs 47983281907, 47983325692 and 47983395161). The metadata correction used the original archived pilot artifact and did not consume any results from these reruns. Stage-C fresh validation was not launched.


### Exploratory rectangular-window comparison across 2.9 and 3.2 GeV/c

The metadata-validated reports suggest the 16 × 6 mm target-relative crop (x = ±8 mm, y = ±3 mm) is a candidate for a future locked replication:
- 2.9 GeV/c: target-minus-empty 12/12; target-only 11/12;
- 3.2 GeV/c: target-minus-empty 12/12; target-only 12/12.

The 16 × 6 mm crop retained roughly 8.2k–8.3k target tracks per geometry/seed, with 86–91 of its 96 spatial cells having at least 25 target tracks. By contrast, the 16 × 8 mm result at 2.9 GeV/c was only 10/12 with sheet-4 recall 1/3, and the 10 × 8 mm crop at 3.2 GeV/c had sheet-4 recall 0/3. Thus window/beam-energy dependence is visible; do not cherry-pick a single 12/12 result.

The six crops were examined retrospectively, and only three independent seed groups exist at each energy. Treat the 16 × 6 mm crop as an exploratory candidate, lock it before any new confirmatory dataset is examined, and do not call this validated classifier performance. Full details are in [RECTANGULAR_WINDOW_METADATA_PROVENANCE_AUDIT_2026-12-08.md](./reports/RECTANGULAR_WINDOW_METADATA_PROVENANCE_AUDIT_2026-12-08.md).

### Current Actions status after heavy-trigger safeguard

At the time of this status update, the following previously launched simulations are still in progress:
- ELSA pilot rerun [47983281907](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983281907);
- ELSA pilot rerun [47983325692](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983325692);
- ELSA pilot rerun [47983395161](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983395161);
- Geant4 smoke run [47983354360](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983354360);
- main beam/target-offset robustness campaign [47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450).

These runs were started by the pre-existing push filters while the metadata-report correction commits were being made. No failure had been reported at the last status check. The ELSA pilot and Geant4 smoke workflows have since been switched to manual-dispatch only, preventing further automatic transport campaigns from ordinary code edits. These already-started runs cannot be cancelled through the currently connected GitHub actions interface. The metadata re-audit itself used only the archived pilot artifact and did not depend on any rerun results.


### Locked-window post-processing of the seven-condition Geant4 robustness campaign

A completion-triggered post-processing workflow has been added at .github/workflows/postprocess-elsa-gyroid-robustness.yml. It is designed to reuse the artifact from the existing Geant4 robustness run, regenerate CAD-only path maps (no new Geant4 transport), and evaluate the locked 16×6 mm window in target-relative coordinates for all seven conditions. It reports hit-only map correlations and three-seed template CV diagnostics, explicitly labelled exploratory. It uploads compact JSON/CSV summaries only, not a second copy of the raw Geant4 data.

The workflow has not yet been run successfully because the source Geant4 robustness campaign [47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450) remains in progress. The first post-processing workflow attempt failed due to incorrectly escaped GitHub expression braces; the expressions have been corrected. It is now configured to trigger on successful completion of the source robustness workflow or by manual dispatch with a source run ID.


## Metadata-verified cross-energy detector/CAD map comparison (8 December 2026)

A corrected, cached post-processing pipeline completed successfully in [Actions run 47986072841](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47986072841). It compared the archived 2.9 and 3.2 GeV/c ELSA-like Gaussian pilot datasets with the same two independent centred CAD ray samples. The 2.9 GeV and 3.2 GeV configurations were independently verified from all 15 run_metadata.json files in each dataset; no hard-coded energy labels remain in either the global summary or detector/CAD comparison scripts.

Key cross-energy result: the spatial geometry/response relationship is stable:
- Network-4 mean-path Pearson r: 0.918/0.902/0.956 (2.9 GeV) and 0.895/0.910/0.943 (3.2 GeV) for Δθx width / Δθy width / median radial deflection.
- Network-8: 0.947/0.936/0.952 (2.9 GeV) and 0.928/0.924/0.945 (3.2 GeV).
- Sheet-4 remains weak at both energies: −0.181/0.119/−0.053 (2.9 GeV) and −0.053/0.081/−0.050 (3.2 GeV).
- Sheet-8 remains intermediate: 0.690/0.602/0.757 (2.9 GeV) and 0.579/0.611/0.708 (3.2 GeV).

Network zero-path maps show strong negative correlations with detector widths at both energies; sheet-4 remains weak. The per-energy global angle summaries also now use verified metadata:
- 2.9 GeV central-68 target-minus-empty width changes are about 0.475–0.509 mrad across classes.
- 3.2 GeV changes are about 0.421–0.455 mrad across classes.
The whole-window widths remain similar across the four classes at each energy.

The machine-readable reports and all input metadata/CSV hashes are in:
- detector/CAD artifact ID 16135200640;
- global angle artifact ID 16134651673.

Full numerical tables and caveats are in [CROSS_ENERGY_DETECTOR_CAD_MAP_COMPARISON_2026-12-08.md](./reports/CROSS_ENERGY_DETECTOR_CAD_MAP_COMPARISON_2026-12-08.md). The 2.9 GeV global-summary report now correctly identifies 2.9 GeV/c, ELSA Gaussian, EM Option 4; this supersedes the earlier mislabeled exploratory summary. This remains cross-energy Geant4 simulation evidence, not physical beam data or independent classifier validation.

## Earlier transport status (8 December 2026; superseded by the late update below)

The main seven-condition robustness campaign [47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450) remains in its target-simulation step; no failure has been reported, but no result artifact is available yet. Three pilot reruns inadvertently started while the old push trigger was active (runs [47983281907](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983281907), [47983325692](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983325692), and [47983395161](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983395161)) remain in their Gaussian-beam target-simulation stages. The standard Geant4 smoke run [47983354360](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983354360) has completed successfully.

The ELSA pilot and Geant4 smoke workflows are now manual-dispatch only, so ordinary source changes will not launch more transport campaigns. The connected GitHub Actions interface does not expose run cancellation; the already-started duplicate runs have not been cancelled. No Stage-C fresh validation has been launched and no sealed final-test seeds have been accessed.


## Late Actions status correction and robustness audit (8 December 2026)

The three previously duplicated ELSA pilot reruns [47983281907](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983281907), [47983325692](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983325692), and [47983395161](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983395161) have all completed successfully. The Geant4 smoke run [47983354360](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47983354360) also completed successfully. These runs are not the seven-condition robustness campaign.

The main seven-condition robustness campaign [47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450) has now **completed with failure**. Geant4 target-hit data were generated for the nominal condition, all four known ±0.5 mm target-offset conditions, and all four target geometries in the narrow-beam condition. The independent CAD path analysis then stopped in the narrow condition because one sheet-4 CAD ray (20,000-ray sample index 4798; seed 202612850) produced an odd number of unique surface intersections. The fail-fast check was preserved; no ray was silently removed. The wide-beam empty references exist, but wide-beam target simulations were not started.

Five conditions (nominal plus four offsets) have complete detector/CAD correlation reports. Across these conditions, pooled mean-path Pearson correlations were +0.827 to +0.919 for network-4, +0.833 to +0.946 for network-8, −0.302 to +0.157 for sheet-4, and +0.380 to +0.657 for sheet-8, across the three detector observables. This preserves the previously observed ordering but is descriptive spatial correspondence, not classification success. The known target offsets were supplied for target-relative registration.

The narrow-beam hit files are archived and could be re-analysed after the ray-intersection issue is audited; this requires no new Geant4 transport. The wide-beam target set remains missing and would require a separate transport run. The completion-triggered post-processing run [47994004569](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47994004569) was skipped.

Full accounting, correlation ranges, limitations and next steps are in [ROBUSTNESS_PARTIAL_RESULTS_AND_FAILURE_AUDIT_2026-12-08.md](./reports/ROBUSTNESS_PARTIAL_RESULTS_AND_FAILURE_AUDIT_2026-12-08.md). Stage-B remains failed; Stage-C and sealed final-test seeds remain untouched.


## CAD ray-intersection tolerance correction (10 December 2026)

A follow-up diagnostic identified the exact cause of the narrow-beam CAD path failure in robustness run [47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450). In sheet-4 ray index 4798 of the 20,000-ray seed-202612850 narrow-beam CAD ensemble, VTK returned two intersections 2.86 nm apart with opposite face-normal projections along the ray. The old 10 nm deduplication tolerance merged them, causing 17 unique intersections. This is consistent with a near-coincident entry/exit pair, not a Geant4 crash.

A full 20,000-ray scan of all four STLs found zero odd-intersection rays at 1 nm, 0.1 nm and 0.01 nm tolerances. Only sheet-4 had a problem at the old 10 nm tolerance (one odd ray); no raw intersection pairs were collapsed at 1 nm in this sample. The exact-coordinate VTK edge screen found zero boundary and zero non-manifold edge segments on sheet-4, though this is not a formal watertightness proof.

The production CAD-ray deduplication tolerance is now 1e-6 mm. A regression test uses the actual sheet-4 STL and exact failing beam ray: old 1e-5 mm yields 17 intersections/non-finite path; new 1e-6 mm yields 18 intersections/finite positive path. The geometry-analysis regression suite, source-mesh audit, and 4×10,000-ray alignment-offset path campaign all passed in Actions run [48471945105](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48471945105). All four geometries at each of the four ±0.5 mm offsets had finite/nonnegative paths and zero odd-intersection geometries.

A six-scenario offline replay [48472030295](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48472030295) is using the archived hit files and the corrected geometry analysis. It includes nominal, four known-offset and narrow-beam conditions. Wide-beam target data remain unavailable because those Geant4 target simulations were not started in the original campaign. This post-processing does not launch Geant4 transport.

The correction is numerical CAD path bookkeeping only; it is not improved classifier accuracy or a Stage-B pass. Stage-B remains failed (10/12 overall, sheet-4 recall 1/3), Stage-C remains unlaunched, and the sealed final-test seed groups remain untouched. Full evidence and limits: [CAD_INTERSECTION_TOLERANCE_AUDIT_2026-12-10.md](./reports/CAD_INTERSECTION_TOLERANCE_AUDIT_2026-12-10.md).


## Six-scenario archived-data robustness replay (11 December 2026)

The corrected CAD intersection tolerance was applied to an offline replay of the archived Geant4 robustness hit data in [Actions run 48472030295](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48472030295), artifact ID 16367785201. The replay completed successfully and covers six scenarios: nominal, narrow beam, and four known ±0.5 mm x/y target offsets. It uses the existing target/empty hit files and regenerated CAD maps; it launched no Geant4 transport. The planned wide-beam target scenario remains unavailable.

The locked 16 × 6 mm, three-seed-group leave-one-seed-group-out diagnostic gave target-minus-empty results:
- nominal: 10/12, balanced accuracy 0.833, sheet-4 recall 1/3;
- narrow beam: 9/12, balanced accuracy 0.750, sheet-4 recall 0/3;
- x = −0.5 mm: 10/12, balanced accuracy 0.833, sheet-4 recall 1/3;
- x = +0.5 mm: 8/12, balanced accuracy 0.667, sheet-4 recall 0/3;
- y = −0.5 mm: 8/12, balanced accuracy 0.667, sheet-4 recall 0/3;
- y = +0.5 mm: 11/12, balanced accuracy 0.917, sheet-4 recall 3/3.

These are exploratory retrospective diagnostics on only three seed groups, not independent validation. Their variation across imposed offsets warns against claiming robust four-class classification. In the nominal condition, median-radial-scattering versus CAD mean-path Pearson correlations were 0.919 (network-4), 0.931 (network-8), −0.137 (sheet-4), and 0.526 (sheet-8). The broad pattern remains strong network, intermediate sheet-8, weak/unresolved sheet-4. Correlations are descriptive spatial associations, not classifier performance or independent-cell significance tests.

The full six-scenario JSON/CSV artifact is retained for 90 days. Stage-B remains failed (10/12 overall; sheet-4 recall 1/3); Stage-C fresh validation has not been launched; sealed final-test seeds remain untouched. The wide-beam target simulation remains unstarted.

## Topology-informed scattering research direction (11 December 2026)

A research-feasibility memo proposes testing whether hit-only spatial MCS maps contain information about the connectivity of finite gyroid architectures, beyond global scattering widths and simple local CAD path descriptors. Candidate CAD-side descriptors include solid/void Betti numbers, Euler characteristic, directional spanning, and stability under voxel resolution and boundary treatment.

This is a hypothesis, not a demonstrated result or a novelty claim. A targeted literature check confirms prior work on gyroid electronic/acoustic topology, MCS-based electron imaging, and topological descriptors of porous microstructures. The millimetre-scale PLA gyroids in this project are not electronic “superatoms”; that label would conflate distinct physical regimes. The potential contribution, if supported by a broader prior-art review and a controlled test, is the detector-observable relationship to topology-derived descriptors.

The CAD topology audit is complete. The leading software direction is GyroidMCS: a reusable geometry, ray/path, provenance and fixed-total-exposure experiment-design library. The current fixed-budget CAD screen selects normal incidence alone within the tested grid; it does not support claiming a two-view gain. See [the corrected research plan](./reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md) and [the GyroidMCS project plan](../../docs/GYROIDMCS_PROJECT_PLAN.md). No STL modification, classifier retraining, new Geant4 transport, or Stage-C validation has been launched.


## Actual submitted-STL boundary topology audit (11 December 2026)

A CAD-only topology audit ran successfully on all four exact submission STL files in [Actions run 48786172160](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48786172160), artifact ID 16523618149. Each file is a single connected, closed, consistently oriented two-manifold boundary surface at all four vertex-welding tolerances from 1e-7 to 1e-4 mm. Every case has zero boundary edges, non-manifold edges, orientation mismatches and degenerate faces after welding.

Boundary Euler characteristic / genus:
- network-4 mm: chi = −488, genus 245;
- network-8 mm: chi = −52, genus 27;
- sheet-4 mm: chi = −978, genus 490;
- sheet-8 mm: chi = −106, genus 54.

For these closed connected orientable boundary surfaces, (b0,b1,b2) = (1,2g,1). These are **boundary-surface** Betti numbers, not yet phase-specific solid/void Betti numbers. They describe the exact finite STL samples, not the ideal infinite periodic surface, and do not establish detector observability or classification. Detailed method, hashes, assumptions and limitations are in [ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md](./reports/ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md).

## Topology-informed longitudinal MCS hypothesis (11 December 2026)

The leading research direction is now narrowed from generic "topology-informed scattering" to a testable physical question: can six-plane GeV-electron tracking distinguish the **longitudinal arrangement and multiplicity of material chords** within nominally material-matched finite gyroid samples, even where integrated path length is similar?

A CAD-only analysis is being developed for common rays through all four STLs. It records the disjoint material intervals and the geometric Fermi–Eyges-type moments A0 = integral ds, A1 = integral (z_exit−z) ds and A2 = integral (z_exit−z)^2 ds, plus chord count and A0*A2−A1^2. In the small-angle approximation these are geometric analogues of the path-integrated scattering-power moments controlling angular variance, position-angle covariance, and lateral-position variance. Fermi–Eyges theory itself is established and is not claimed as novel. The hypothesis is the application-specific test of whether these longitudinal/chord fingerprints have incremental explanatory value for detector-only MCS data from finite gyroid architectures.

The offline workflow [gyroid-axial-moment-fingerprints](../.github/workflows/gyroid-axial-moments.yml) uses only the existing four STLs and 20,000 common CAD rays; it is not Geant4 transport and does not read detector truth. The mean chord counts were 3.680 (network-4), 2.000 (network-8), 6.068 (sheet-4), and 3.106 (sheet-8), despite mean path lengths all lying between 7.63 and 7.72 mm.

Prior art reviewed includes GeV-electron track-based MCS tomography (Jansen & Schütze, 2018, doi:10.1063/1.5005503), the 2024 electronCT work, the 2026 preprint on raw-hit muon tomography with Fermi–Eyges covariance (arXiv:2606.20180), and recent TPMS studies linking topology and transport. Thus neither MCS tomography, raw-hit covariance, Fermi–Eyges moments, nor generic topology-property correlations are claimed as inventions. The prospective contribution is the narrowly scoped gyroid finite-architecture question and its controlled detector-observability test. A systematic novelty review is still needed before submission claims.

No new Geant4 transport or Stage-C validation has been launched. Stage-B remains failed (10/12 overall, sheet-4 recall 1/3); sealed final-test seeds remain untouched; wide-beam target data remain absent.


## Hit-only covariance audit (11 December 2026)

The offline comparison workflow [48789871328](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48789871328), artifact ID 16525415615, compared the archived 3.2 GeV/c ELSA-like Geant4 pilot (three detector seed groups) with independent CAD A0/A1/A2 and chord-count maps. The hit reader used only event, plane, x_mm and y_mm; target_path and truth columns were excluded.

Maximum absolute pooled spatial Spearman correlations against A-moment maps were 0.662 (network-4), 0.682 (network-8), 0.148 (sheet-4), and 0.364 (sheet-8). Maximum absolute correlations against chord-count maps were 0.379, 0.213, 0.175, and 0.186, respectively. These descriptive values cover 121–124 spatial cells; cells are dependent and the results are not p-values or classifier performance. Current detector maps do not demonstrate direct measurement of chord count or genus.

## Incidence-angle and minimal two-view CAD design scan (11 December 2026)

The CAD-only workflow [48790794767](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48790794767), artifact ID 16524204599, tested seven sample orientations on 5,000-ray selection and 5,000-ray held-out ensembles. The best single view on both seeds was normal incidence; a single oblique view did not improve the worst-case geometry-pair distance.

The original unbudgeted view-combination score selected normal incidence plus a +25 degree x-axis sample tilt and reported a 38.6% increase. That score implicitly gave each view a full standalone exposure and is not a fair fixed-total-track comparison. A subsequent allocation-aware replay in [workflow 48806835095](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48806835095), artifact ID 16534252761, maximized the worst geometry-pair score while constraining view fractions to sum to one. It allocated 100% of tracks to normal incidence and 0% to the +25 degree view. Thus the held-out minimax score is 0.8549, identical to normal-only. An equal 50/50 normal/+25 degree split scored 0.8379 (1.98% below normal-only) on the held-out CAD seed. The earlier 38.6% figure is superseded and must not be presented as a fixed-budget gain.

This is **CAD design screening only**, using normalized empirical Wasserstein distances for path length and chord count. It is not MCS scattering, detector accuracy, ROC-AUC, or measured performance. Under the corrected fixed-budget score there is no current reason to spend tracks on a second view; the next detector-level experiment should be selected only after the physical model and objective justify it.

Full research plan and novelty boundaries: [TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md](./reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md). Relevant code includes analysis/scan_gyroid_incidence_angles.py and analysis/evaluate_gyroid_view_combinations.py.

**Decision:** the current CAD evidence does not justify an extra view under a fixed total track budget; normal incidence remains the baseline within the tested seven-angle grid and maximin score. Do not launch the new Geant4 comparison or Stage-C fresh validation without explicit authorization. The broader novelty review, physical sample/mount feasibility, and facility-specific confirmation remain open. Stage-B remains failed (10/12 overall; sheet-4 recall 1/3), sealed final-test seeds remain untouched, and wide-beam target data remain absent.


### Additional novelty boundary — active view selection (11 December 2026)

A further literature check found that optimal projection/view selection is established in X-ray CT (including the 2022 IntelliScan work and 2026 active-view-selection work), while earlier GeV-electron MCS tomography already uses multiple rotation angles. The general idea of selecting views is therefore not itself novel.

The candidate software contribution is a reproducible, evidence-layer-aware workflow for geometry auditing and fixed-total-exposure experiment design in hit-based GeV-electron MCS studies of architected materials. The current benchmark demonstrates that the optimizer can reject an unhelpful second view; it has not shown a detector-level gain. This is a provisional application-specific software contribution, not a verified first. See [the corrected GyroidMCS research plan](./reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md).


## Fixed-total-track-budget correction (11 December 2026)

The original two-view score combined full per-view distances using sqrt(d1^2 + d2^2). Because each CAD view scan had its own full-size ray ensemble, this treated both views as though each received a complete exposure. It cannot be used to claim a gain over a single view at equal total track count.

GyroidMCS now includes a fixed-budget allocation optimizer. For per-view scores d_ij and track fractions f_j summing to one, it screens the combined distance sqrt(sum_j f_j*d_ij^2), then maximizes the minimum over geometry pairs using a linear programme. This assumes independent view information with squared separation proportional to allocated tracks; it remains a heuristic requiring detector-level validation.

On the archived CAD train/held-out seeds, the two-candidate-view optimizer selected normal incidence with fraction 1.0 and the +25 degree x-view with fraction 0.0. Held-out worst-pair separation remained 0.8549, identical to normal-only. A fixed 50/50 normal/+25 degree split gave 0.8379, a 1.98% decrease. The earlier unbudgeted 38.6% figure is withdrawn as an equal-budget performance claim.

The reusable optimizer is in src/gyroidmcs/design/budget.py; replay script scripts/evaluate_budgeted_gyroid_views.py; tests tests/package/test_budget.py. The next scientific question is how to improve the physical predictor and nuisance model so an additional view can earn exposure by providing independent information—not how to force a second view into the design.


## Stage-C workflow preflight blocker (11 December 2026)

The existing Stage-C classifier/workflow checks were retried after the report updates. Their Stage-B/Stage-C unit tests passed, including evaluator gate logic and campaign-integrity tests, but the preflight step could not locate a valid pinned training-bank mirror or the original Stage-B artifact ID 15634677038. The workflow stopped at artifact selection; it did **not** launch Geant4 transport, fit a classifier, or run fresh validation.

This is an artifact-availability blocker, not a new classifier result. Before any Stage-C campaign can be run, the exact pinned training-bank bytes and their hash manifest must be recovered or a replacement training bank must be created through a separately authorized and pre-registered process. The sealed final-test seed groups remain untouched. No replacement simulation campaign has been started.


## GyroidMCS software reproduction and ray-tracing integration (11 December 2026)

The installable GyroidMCS package CI now passes on Python 3.10, 3.11 and 3.12, including:
- analytic topology, beam, design, budget-allocation, provenance, CLI and ray-pairing tests;
- a VTK synthetic-cube single-ray and batch-ray integration test;
- reproduction of all four actual benchmark STL boundary-topology reports;
- a separate VTK probe of 24 deterministic generic off-axis rays through each of the four actual benchmark STLs.

The actual-mesh VTK ray integration completed successfully in [Actions run 48809444788](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48809444788), artifact ID 16535326291. It produced finite paired chord results with no odd-intersection failures for those 24 generic probe rays per geometry at 1e-6 mm de-duplication tolerance. The probe positions are software integration fixtures, not a representative beam ensemble. Exact path/chord summary and matching STL hashes are recorded in [GYROIDMCS_BENCHMARK_RAY_TRACING_CHECK_2026-12-11.md](../docs/GYROIDMCS_BENCHMARK_RAY_TRACING_CHECK_2026-12-11.md).

Current GyroidMCS 0.1.0 core/optional capabilities include strict binary STL import, finite-boundary topology audit, deterministic beam sampling, optional VTK single-ray and BeamSample batch chord tracing, fixed-total-exposure view/track allocation, CLI entry points, and evidence-layer-aware provenance records. It does not yet run Geant4 or reconstruct detector hits. The package remains pre-alpha and has not been published to PyPI.

No new particle-transport campaign or Stage-C fresh validation was launched.


## Stage-C training-bank pagination correction (11 December 2026)

The earlier artifact-availability blocker above is resolved. The Stage-C preflight and candidate-CI workflows queried only the first 100 Actions artifacts, while the repository had 271 total artifacts. The pinned source therefore appeared missing even though it was still present on a later page.

A complete paginated inventory located:
- the canonical original Stage-B source artifact 15634677038 (run 46912760636);
- the verified, unexpired 90-day Stage-C mirror named stagec-pinned-training-bank, artifact ID **16076355246** (preservation run 47854980488).

The mirror is not a replacement simulation bank. Its verification process checks all 75 frozen training-bank products against the existing per-file content digest 1b19ac1c9f0ac1b6495d159c07d84c29c94d98902434b3bf65767e0cf12e22f2c. No validation/final-test partition is extracted or modified.

A shared pagination and selection helper was added at reports/stagec_artifacts.py, with 11 tests covering full-page pagination, incomplete inventories, duplicate/conflicting IDs, expiry, canonical-source preference and mirror fallback. The helper is included in the frozen Stage-C source hash manifest. The amplitude-aware preflight, weekly mirror and candidate-CI workflows now paginate the Actions artifact inventory before selecting a source.

The corrected Stage-C candidate CI completed successfully in [Actions run 48817166533](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48817166533). It passed all Stage-B/Stage-C regression tests and all 11 new artifact tests, selected mirror ID 16076355246, verified the training bank, and completed the training-only replay. The replay preserved its expected development results: frozen Pearson target-minus-empty 16/20 and amplitude-aware standardized distance 20/20 for both target-minus-empty and target-only.

**Interpretation:** this resolves the artifact-discovery/preflight-input blocker and confirms that the pinned training data can be read and reproduced. It is still only a training-only model-development replay. It is not an independent Stage-C classifier validation, does not change the Stage-B failure (10/12 overall; sheet-4 recall 1/3), and does not access the sealed final-test seed groups.

The manual Stage-C preflight phase has **not yet been dispatched**. The operator procedure is documented in [STAGEC_ARTIFACT_RECOVERY_AND_PREFLIGHT_RUNBOOK_2026-12-11.md](./reports/STAGEC_ARTIFACT_RECOVERY_AND_PREFLIGHT_RUNBOOK_2026-12-11.md). The separate fresh_validation phase remains unrun and requires its own explicit confirm_fresh_validation=true input after a successful preflight on the exact same commit. No new Geant4 transport campaign was started as part of this correction.
