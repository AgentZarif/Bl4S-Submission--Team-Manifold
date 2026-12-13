# Stage-B training-bank factor-effects audit

**Date:** 13 December 2026  
**Evidence layer:** Geant4 detector-hit-derived training data only  
**Purpose:** determine whether the current development bank suggests a stronger primary factor than four-class classification.

## Main exploratory finding

A grouped leave-one-seed-out diagnostic using the five Stage-B training seeds suggests a clear separation by **architecture (network versus sheet)** in whole-window, target-minus-empty scattering-width summaries, while pitch (4 mm versus 8 mm) is not consistently separated.

Using only the two central-68% half-widths of the projected scattering-angle distributions (`Δθx` and `Δθy`), the training-only architecture diagnostic classified 20/20 run records correctly across five held-out seed groups. A five-feature robust-spread sensitivity set also classified 20/20. This is an exploratory development result, not an independent validation estimate: the feature sets were selected after inspecting the training bank, and only five seed groups exist.

The corresponding pitch checks were weak:

| Factor test | Central-68 x/y features | Five-feature robust-spread set |
|---|---:|---:|
| Network: 4 mm vs 8 mm | 4/10 | 3/10 |
| Sheet: 4 mm vs 8 mm | 5/10 | 5/10 |

These small-sample results do not establish that pitch is fundamentally unobservable. They do show that the current evidence is much stronger for an architecture-level hypothesis than for four-way identification or pitch classification.

## Detector-observable effect sizes in the training bank

Whole-window target-minus-empty robust summaries, averaged over five seed groups and two pitches per architecture:

| Architecture | Central-68 x half-width (mrad) | Central-68 y half-width (mrad) | MAD x scale (mrad) | MAD y scale (mrad) | Median radial (mrad) |
|---|---:|---:|---:|---:|---:|
| Network | 0.4254 ± 0.0077 | 0.4244 ± 0.0069 | 0.3864 ± 0.0075 | 0.3868 ± 0.0070 | 0.4772 ± 0.0066 |
| Sheet | 0.4517 ± 0.0057 | 0.4539 ± 0.0060 | 0.4434 ± 0.0065 | 0.4434 ± 0.0086 | 0.5206 ± 0.0053 |

Values are mean ± sample standard deviation across ten run summaries (five seeds × two pitches). They are descriptive simulation values, not physical measurement estimates.

For each of the five training seed groups, the paired sheet-minus-network difference in central-68 width was positive in both projections:

- x: mean +0.0263 mrad; range +0.0153 to +0.0308 mrad.
- y: mean +0.0295 mrad; range +0.0222 to +0.0366 mrad.

By contrast, paired 4 mm-minus-8 mm differences changed sign across seeds and projections. The training bank therefore suggests that the architecture factor has a more stable global scattering-width signature than the pitch factor.

## Observable interpretation and robustness

The target-minus-empty central-68% values in this report are **matched-reference width contrasts**, not a deconvolved estimate of the sample's intrinsic scattering variance. Widths do not generally add linearly under convolution, so these contrasts must not be described as a direct material-only scattering width.

A training-only check of ordinary sample-variance subtraction showed substantially larger seed-to-seed spread than the robust central-68% width contrasts (for example, the network-8 x-projection variance difference had a sample SD of about 1.02 mrad² across five seeds). This is consistent with sensitivity to distribution tails and makes the robust width a more promising candidate summary for the current dataset. It does not prove the robust width is universally superior. A future protocol should compare predeclared robust-width and covariance/variance observables on a fresh independent validation bank.

## How this relates to the Stage-B failure

The four-class position-map validation gate remains failed: 10/12 overall, sheet-4 mm recall 1/3, with both sheet-4 errors assigned to network-8 mm. The new result does **not** override that failure.

The two findings are compatible:
- The global training-bank scattering widths suggest a network-versus-sheet effect.
- The sheet-4 position-resolved maps remain poorly repeatable across seeds, which makes a four-class spatial-template classifier unstable.
- Pitch-level separation is weak in the current training bank.

The existing Stage-B validation errors are exactly the sheet-4-to-network-8 confusion, so the validation bank does not independently establish a robust architecture classifier either. No new classifier has been tested on a fresh independent validation set.

## Proposal implication — a candidate scope, not a final decision

A more defensible scientific objective to discuss with the team is:

**Primary question:** can position-resolved GeV-electron multiple-scattering measurements distinguish network from sheet gyroid architectures under a fixed exposure and matched empty-reference protocol?

**Secondary question:** does changing the nominal pitch from 4 mm to 8 mm produce a detector-observable effect beyond run-to-run variability?

This framing still uses all four physical samples but separates the main architecture comparison from the weaker pitch question. It is not yet validated. The team should not promise 20/20 performance or claim that pitch cannot be measured.

## Important confounds and next scientific checks

1. **Material budget:** the idealized CAD sheet-4 solid fraction is about 0.693% higher than the mean of the other three. The physical coupons have not been weighed or dimensionally measured. A scattering-width difference cannot automatically be attributed to architecture.
2. **Beam and detector systematics:** beam profile, divergence, alignment, detector resolution, trigger matching and usable track rate are not yet confirmed for the assigned facility.
3. **Simulation-to-measurement gap:** the 3.2 GeV/c Geant4 model uses idealized PLA and assumed detector/beam settings. It is not a physical sample measurement.
4. **Fresh validation:** the feature set and architecture-level hypothesis must be frozen before any new independent validation. Do not reuse the Stage-B held-out labels to tune it, and keep the sealed final-test seeds untouched.
5. **Physical repeatability:** repeated runs, interleaved empty references, randomized sample order and run-level uncertainty are essential to distinguish a true sample effect from drift.

## Reproduction

The companion script is `diagnose_stageB_training_factor_effects.py`. It imports the frozen Stage-B hit-only reconstruction and global-summary routines, reads only the training bank, and explicitly does not load validation or sealed final-test data. It was executed end-to-end from the exact repository checkout in CI workflow [49078602470](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078602470); the validation folder was deleted before any training diagnostic ran. The same workflow also ran the separate truth-path mechanism check, keeping Geant4 truth out of the factor classifier.

```bash
python GYROID_GEANT4_BENCHMARK_v2/reports/diagnose_stageB_training_factor_effects.py \
  --train-dir /path/to/stageb-artifact/training \
  --output stageb_training_factor_effects.json
```

Input artifact: Stage-B workflow run [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636), artifact ZIP SHA-256 `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`.

Frozen evaluator: [evaluate_stageB_fixed_window.py](./evaluate_stageB_fixed_window.py). This is a development diagnostic, not proposal text and not independent validation. Its committed script and the associated training-only repeatability and truth-path scripts all passed end-to-end reproduction in workflow [49078602470](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078602470). The metrics were calculated by a separate local reprocessing of the recovered artifact. The companion script has been committed but has **not yet been executed end-to-end from a clean checkout**; run that reproduction before treating the script itself as verified.
