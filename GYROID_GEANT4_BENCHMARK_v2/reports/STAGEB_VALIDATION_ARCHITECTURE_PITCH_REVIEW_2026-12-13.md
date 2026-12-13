# Stage-B validation-bank architecture/pitch contrast review

**Date:** 13 December 2026  
**Evidence layer:** Geant4 detector-hit-derived Stage-B validation data  
**Source cohort:** the three validation seed groups (202612306–202612308) from the completed Stage-B campaign  
**Purpose:** evaluate a training-selected architecture/pitch contrast without fitting a model or changing the four-class classifier.

## Result in one sentence

The matched-reference central-68% scattering-width contrast was larger for sheet than network architecture in **all three Stage-B validation seed groups and in both projected axes**. The 4 mm-versus-8 mm pitch contrast was not consistent across axes and its nominal small-sample intervals included zero.

This supports the architecture-level hypothesis in the archived simulation holdout, but it is a secondary post-hoc analysis—not prospective preregistration, physical measurement, or a repair of the failed four-class validation gate.

## Frozen contrast definition

For each target run, the global projected scattering width is

`W_{68,x} = [Q_{0.84}(\Delta\theta_x)-Q_{0.16}(\Delta\theta_x)]/2`

and likewise for y. The matched-reference response is the target-run width minus the corresponding empty-run width. This is a **target-versus-empty width contrast**, not a deconvolved sample-only variance. Widths do not generally subtract linearly under convolution.

For each independent seed group, the architecture contrast is

`A = [(S4 + S8) - (N4 + N8)]/2`

and the pitch contrast is

`P = [(N4 + S4) - (N8 + S8)]/2`.

The architecture-by-pitch interaction is `(S4-S8)-(N4-N8)`. No classifier is fitted and no decision threshold is optimized.

## Validation-cohort results

| Observable | Architecture contrast, sheet − network | Across-seed SD | Nominal 95% t interval |
|---|---:|---:|---:|
| Central-68 x half-width | +0.03189 mrad | 0.00664 mrad | [0.01540, 0.04838] |
| Central-68 y half-width | +0.03039 mrad | 0.00329 mrad | [0.02221, 0.03856] |

Per-seed architecture contrasts:

| Validation seed | x contrast (mrad) | y contrast (mrad) |
|---|---:|---:|
| 202612306 | +0.02458 | +0.03135 |
| 202612307 | +0.03754 | +0.02672 |
| 202612308 | +0.03355 | +0.03309 |

Pitch contrast, defined as 4 mm minus 8 mm:

| Observable | Mean pitch contrast | Nominal 95% t interval |
|---|---:|---:|
| Central-68 x half-width | −0.00685 mrad | [−0.01754, +0.00384] |
| Central-68 y half-width | +0.00327 mrad | [−0.00745, +0.01400] |

Both pitch intervals include zero; the two axes also have opposite point-estimate signs. The architecture-by-pitch interaction intervals likewise include zero for the central-68 x and y features.

The intervals are nominal Student-t intervals from only three seed groups (two degrees of freedom). They are extremely imprecise and should not be interpreted as formal proof of significance or as physical uncertainty estimates.

## What makes this an independent check—and what it does not mean

- The two central-68 width features and the 2 × 2 factor contrasts were chosen from the five-seed training-bank analysis.
- The validation data were not used to fit a new classifier, select a feature, optimize a threshold, or revise the analysis.
- This workflow reads only the three Stage-B validation seed groups. It deletes the training directory before executing the script and never accesses the ten sealed final-test groups.
- The Stage-B validation cohort had already been used for the original four-class classifier assessment. This factor analysis is therefore a **post-hoc secondary holdout review**, not a prospectively preregistered confirmatory experiment.
- The original Stage-B four-class gate remains failed: 10/12 overall and sheet-4 recall 1/3. This analysis does not change that result.
- Results are from the 3.2 GeV/c Geant4 scenario with idealized PLA and assumed beam/detector settings. They are not measurements of physical coupons.

## Reproduction through the public GyroidMCS API

The same three validation seed groups were independently reprocessed through the public `reconstruct_hit_only_csv` and `analyze_architecture_pitch_blocks` APIs. The API reproduces the fixed-contrast script's values to rounding:

| Contrast | Public API mean (mrad) | 95% t interval (mrad) |
|---|---:|---:|
| Architecture x | +0.031888 | [+0.015400, +0.048377] |
| Architecture y | +0.030386 | [+0.022212, +0.038561] |
| Pitch x | −0.006849 | [−0.017540, +0.003843] |
| Pitch y | +0.003273 | [−0.007454, +0.014000] |
| Architecture × pitch x | −0.004470 | [−0.017738, +0.008799] |
| Architecture × pitch y | +0.005776 | [−0.030204, +0.041756] |

All 15 validation hit CSV files were hashed and reconstructed. The training directory was deleted before this validation-only workflow ran; no training bank or sealed final-test data was read by the API reproduction job. The separate no-refit factor script and the GyroidMCS API therefore agree on the fixed main effects and pitch contrasts for this cohort.

The same single historical empty-control run per seed was supplied as both the API's `empty_pre` and `empty_post` arguments solely to match the API input structure. It is not two independent empty measurements and provides no drift estimate. The balanced contrasts cancel the shared reference algebraically. This is a post-hoc software reproduction of an already-used Stage-B validation cohort, **not** a new or prospective validation.

- Exact repository commit: `6c56ce69d9999b440583bd735a005a6e8f641534`.
- Workflow: [49082739032](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082739032).
- Output artifact: [16662614465 — validation factor effects review](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082739032).
- Artifact SHA-256: `444d1f6370e99d96ede0ec8d62ee16b3f28bcb7328755648035fe2c809c9c814`.

## Decision for the proposal's scientific scope

The present simulation evidence is now more consistent with this hierarchy:

1. **Primary candidate:** test whether network and sheet architectures have different matched-reference projected scattering-width responses.
2. **Secondary candidate:** test whether nominal pitch (4 mm versus 8 mm) adds a resolvable effect after accounting for architecture.
3. **Spatial maps:** retain as a secondary analysis because sheet-4 map repeatability remains poor in the training bank.
4. **Four-class classification:** do not present as validated or make it the success criterion.

The response must still be interpreted with the known CAD material-budget caveat and, ultimately, measured physical coupon masses and dimensions. The experiment should be designed to distinguish a structural response from simple density/areal-mass differences and run-to-run beam drift.

## Reproduction and provenance

The exact script is `diagnose_stageB_validation_factor_effects.py`. It imports the frozen Stage-B hit reconstruction and whole-window summary functions, but reads only detector hit columns `event`, `plane`, `x_mm` and `y_mm`. The script hashes all 15 input hit CSV files.

- Source artifact: Stage-B run [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636), artifact ZIP SHA-256 `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`.
- Exact repository commit used: `0b3de9db506eb56e34d124589bb50a5e0d36963b`.
- Reproduction workflow: [49078211887](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078211887).
- Output artifact: [16661460964 — stageb-validation-factor-effects-review](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078211887).

This report is a technical analysis record, not proposal text.
