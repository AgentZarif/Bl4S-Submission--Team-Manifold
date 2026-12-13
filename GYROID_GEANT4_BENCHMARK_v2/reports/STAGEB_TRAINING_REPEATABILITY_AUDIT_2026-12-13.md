# Stage-B training-bank spatial-map repeatability audit

**Date:** 13 December 2026  
**Evidence layer:** Geant4 detector-hit-derived training data  
**Purpose:** diagnose the weak sheet-4 mm Stage-B result without using held-out validation labels for method development.

## Decision-relevant finding

The weak sheet-4 mm result is not confined to the three Stage-B validation seed groups. A leave-one-seed-group-out diagnostic on the five training seeds reproduces the problem: the frozen seven-feature Pearson-template classifier identifies sheet-4 mm correctly in only **1 of 5** held-out training folds. The other four sheet-4 mm folds are assigned to network-4 mm (three) or sheet-8 mm (one).

The training-bank spatial maps show markedly lower within-class repeatability for sheet-4 mm than for the network classes: the API's mean pair-level correlation is slightly negative for sheet-4, versus about 0.53 and 0.61 for the two network designs.

| Geometry | Mean cross-seed, cross-feature Pearson correlation | Median | Valid cells per seed |
|---|---:|---:|---:|
| Network 4 mm | 0.527 | 0.524 | 128/128 |
| Network 8 mm | 0.607 | 0.609 | 128/128 |
| Sheet 4 mm | -0.017 | -0.033 | 128/128 |
| Sheet 8 mm | 0.168 | 0.165 | 128/128 |

These are descriptive averages over ten seed pairs. For each seed pair, the API calculates Pearson correlation separately for each of the seven feature maps over common valid cells, averages the valid feature correlations, then reports the mean and median across the ten pair-level averages. Pairwise correlations share maps and are not independent replicates; these are not confidence intervals.

**Correction to the first version of this report:** its headline mean/median row did not match the committed repeatability API's aggregation. Those summary numbers have been replaced with the values reproduced by the committed script and CI workflow. The feature-level correlation table below was independently reproduced and is unchanged.

## Feature-level pattern

Mean within-class cross-seed correlations by feature:

| Geometry | Median Δθx | Median Δθy | Central-68 x | Central-68 y | MAD x | MAD y | Median radial |
|---|---:|---:|---:|---:|---:|---:|---:|
| Network 4 mm | -0.013 | -0.035 | 0.763 | 0.707 | 0.722 | 0.730 | 0.818 |
| Network 8 mm | 0.002 | 0.019 | 0.861 | 0.850 | 0.817 | 0.779 | 0.920 |
| Sheet 4 mm | 0.020 | -0.013 | -0.038 | -0.024 | -0.054 | 0.007 | -0.020 |
| Sheet 8 mm | -0.013 | 0.083 | 0.172 | 0.227 | 0.170 | 0.188 | 0.349 |

The spatial spread features that are repeatable for network-4 and network-8 are not repeatable for sheet-4 in this training bank. The two median-deflection maps are poorly repeatable for all four classes, so their near-zero correlations are not specific to sheet-4.

All five training maps for every geometry had 128/128 valid cells under the frozen occupancy rule. Therefore, the sheet-4 repeatability issue is not explained by missing spatial cells or a sparse map mask.

## Leave-one-seed-group-out classifier check

Each of the five training seeds was held out once. Templates were built from the other four seeds, and the frozen Stage-B Pearson-template method was applied without changing its seven features, 16 × 8 mm window, 1 mm bins, or five-track cell threshold.

| Actual class | Predicted network-4 | Predicted network-8 | Predicted sheet-4 | Predicted sheet-8 | Recall |
|---|---:|---:|---:|---:|---:|
| Network 4 mm | 5 | 0 | 0 | 0 | 100% |
| Network 8 mm | 0 | 5 | 0 | 0 | 100% |
| Sheet 4 mm | 3 | 0 | 1 | 1 | 20% |
| Sheet 8 mm | 0 | 0 | 0 | 5 | 100% |

Overall leave-one-seed-out accuracy is 16/20 (80%), but that headline hides a severe class-specific failure. This is a small development-bank diagnostic, not an independent estimate of future performance.

## Interpretation — what this does and does not establish

**Established by this audit:**
- The current sheet-4 mm detector-map representation is not reproducible across the five available training seed groups.
- The Stage-B sheet-4 failure is already visible in the training bank; it is not solely an unexpected validation-set anomaly.
- Full cell coverage does not solve the issue.
- A four-class accuracy headline is misleading without per-class repeatability and recall.

**Not established:**
- The physical sheet-4 sample is intrinsically indistinguishable.
- The gyroid geometry itself is the cause.
- The detector telescope cannot distinguish the sample.
- A new classifier or different binning would solve the issue.
- Any real printed sample has the same response as the idealized Geant4 model.

Possible explanations still requiring controlled tests include weak spatial modulation for this architecture, finite-statistics noise in cellwise robust-width estimates, map registration/alignment sensitivity, residual differences in simulated material budget, and limitations of the chosen feature representation.

## Consequences for the experiment design

1. Do not claim that four-way identification has been validated.
2. Make repeatability and pairwise observability primary scientific outputs.
3. Retain network/sheet and pitch as separate factors in analysis; do not collapse them into one accuracy score.
4. Measure physical coupon mass and dimensions before calling samples material-matched. The CAD-only idealized model has a small but nonzero sheet-4 solid-fraction offset.
5. Acquire matched empty-reference data and repeated sample runs. Randomize or interleave sample order where practical to expose beam and alignment drift.
6. Use whole independent run groups—not individual tracks—as the unit for uncertainty and validation.
7. Freeze any revised analysis on development data before collecting a fresh validation bank. Keep the sealed Stage-B final-test seeds untouched.

The most defensible proposal question is therefore about **which pairwise structural distinctions are observable, with what repeatability and uncertainty, under a constrained position-resolved electron-scattering measurement**. A negative result for one distinction remains scientifically useful.

## Reproduction

The companion script is `diagnose_stageB_training_repeatability.py`. It imports the frozen Stage-B hit-only reconstruction and feature-map routines, then applies the public GyroidMCS `summarize_map_repeatability` API to the actual training maps. It reads only the training bank and explicitly does not load validation or final-test directories. It was reproduced end-to-end in workflow [49078602470](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078602470), which also ran the training-only factor and separate truth-path diagnostics.

Example:

```bash
python -m pip install -e .
python GYROID_GEANT4_BENCHMARK_v2/reports/diagnose_stageB_training_repeatability.py \
  --train-dir /path/to/stageb-artifact/training \
  --output stageb_training_repeatability.json
```

Input artifact: Stage-B workflow run [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636), artifact ZIP SHA-256 `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`.

Frozen evaluator: [evaluate_stageB_fixed_window.py](./evaluate_stageB_fixed_window.py). The validation analysis is reported separately in [STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md](./STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md).

This report is a technical research record, not proposal prose.
