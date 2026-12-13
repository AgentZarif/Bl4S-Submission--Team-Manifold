# Stage-B training event-budget and sampling-precision audit

**Date:** 13 December 2026  
**Evidence layer:** Geant4 detector-hit-derived training data only  
**Purpose:** estimate how many accepted six-plane tracks are needed per coupon run to resolve the exploratory network-versus-sheet architecture contrast under the frozen Stage-B simulation model.

## Decision summary

The five-seed training simulation supports **10,000 accepted six-plane tracks per coupon run as an initial planning target**, with an option to increase toward **18,000** if the facility rate and available beam time allow.

At 10,000 tracks per coupon run, bootstrap track-sampling standard deviations for the two-axis architecture contrast were approximately 0.00676 mrad (x) and 0.00644 mrad (y), compared with a training-bank mean contrast of approximately +0.0263 mrad (x) and +0.0295 mrad (y). At 18,000 tracks, those sampling standard deviations fell to approximately 0.00480 and 0.00514 mrad.

This is a **simulation-only finite-track precision estimate**, not a physical beam-time guarantee or a final power calculation. It excludes real run-to-run beam changes, detector alignment/resolution uncertainty, readout effects, physical sample variability, material differences and facility-specific acceptance.

## Frozen quantity

For each coupon run, reconstruct complete six-plane tracks using only:
`event, plane, x_mm, y_mm`.

Inside the fixed reconstructed incident-position window, calculate the whole-window central-68% half-widths:

`W68_x = [Q84(Δθx) − Q16(Δθx)]/2`

`W68_y = [Q84(Δθy) − Q16(Δθy)]/2`

For each independent training seed group, define the balanced architecture contrast:

`A = [(W_sheet4 + W_sheet8) − (W_network4 + W_network8)]/2`

with x and y calculated separately.

The common empty-reference width cancels algebraically from this balanced within-block contrast when the same block reference is applied to all four coupon runs. Empty-reference runs remain required experimentally to quantify the no-sample baseline and monitor drift; this track-budget diagnostic does not read empty data.

## Reproducible track-count curve

Within each of the five training seed groups, tracks from each of the four coupon simulations were resampled **with replacement** to the same count per sample. For every count, 200 bootstrap replicates were used to calculate the architecture contrast. The reported sampling SD is the average of the five seed-specific bootstrap SDs.

| Accepted tracks per coupon run | Sampling SD x (mrad) | Sampling SD y (mrad) | Mean contrast x (mrad) | Mean contrast y (mrad) |
|---:|---:|---:|---:|---:|
| 1,000 | 0.02102 | 0.02023 | 0.02584 | 0.02932 |
| 2,000 | 0.01440 | 0.01469 | 0.02628 | 0.02982 |
| 4,000 | 0.01084 | 0.01077 | 0.02598 | 0.02953 |
| 6,000 | 0.00868 | 0.00842 | 0.02644 | 0.02988 |
| 10,000 | 0.00676 | 0.00644 | 0.02648 | 0.02974 |
| 14,000 | 0.00582 | 0.00584 | 0.02615 | 0.02968 |
| 18,000 | 0.00480 | 0.00514 | 0.02610 | 0.02954 |

The architecture contrast across the five complete training-seed samples had:
- mean x effect: +0.02631 mrad; seed-group SD: 0.00625 mrad;
- mean y effect: +0.02952 mrad; seed-group SD: 0.00617 mrad.

Thus the finite-track sampling noise at 10,000 tracks is of the same order as the observed seed-to-seed variation in this model. Increasing to 18,000 reduces track-sampling noise, but it cannot remove beam/detector/model variability.

## Implication for the provisional beam-time plan

For the provisional five-block schedule (four coupon runs plus two bracketing empty references per block):

| Target per acquisition run | Coupon tracks (20 coupon runs) | Empty-reference tracks (10 runs) | Total accepted tracks (30 runs) |
|---:|---:|---:|---:|
| 10,000 | 200,000 | 100,000 | 300,000 |
| 18,000 | 360,000 | 180,000 | 540,000 |

**Recommended planning basis:** start feasibility calculations around 10,000 accepted complete tracks per acquisition run, retaining 18,000 as a higher-statistics option. Do not translate these track counts into beam time until the assigned facility confirms the sustainable rate of unique complete six-plane tracks after triggers, rolling shutter, dead time and analysis cuts. The Stage-B campaign's roughly 18,000 accepted tracks from 20,000 simulated primaries is a Geant4 result, not a facility rate.

If the available beam time cannot support 10,000 tracks for all runs, preserve the independent block structure and reduce the number of tracks only after a facility-informed precision calculation. Do not substitute more tracks in one run for independent repeated blocks.

## Evidence boundaries and limitations

- Only the five Stage-B training seed groups were loaded. The validation folder was removed before analysis, and the sealed final-test seeds were never read.
- The classifier/effect feature choice is exploratory and came from the development bank; this is not independent confirmation.
- Bootstrap resampling is within-run track-level resampling. It estimates finite-event sampling noise conditional on each simulated distribution.
- It does not model physical coupon-to-coupon manufacturing variation, run-to-run alignment drift, beam phase space changes, tracker inefficiency/resolution changes, trigger/readout constraints, material formulation, or holder effects.
- The 10,000 / 18,000 figures count accepted complete six-plane tracks inside the 16 × 8 mm² fiducial window, not incident primary particles.
- The original Stage-B four-class validation gate remains failed (10/12 overall; sheet-4 recall 1/3). This analysis supports event-budget planning for the narrower architecture contrast; it does not validate four-way classification.

## Reproduction

Script: `estimate_stageB_training_event_budget.py`.

The script imports the frozen hit-only track reconstruction from `evaluate_stageB_fixed_window.py`, reads the five Stage-B training seed groups, hashes the 20 target hit CSV files and writes the full curve as JSON. It does not load empty, validation or final-test data because the shared empty-width term cancels from the balanced architecture contrast.

- Source Stage-B artifact: workflow [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636), ZIP SHA-256 `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`.
- Exact script commit: `4bf29bdd5401543ea1c5c1f1b66cf6a6ba7c2969`.
- Reproduction workflow: [49080008014](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49080008014).
- Workflow artifact: [16660894471 — training diagnostics and event-budget curve](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49080008014).

This report is a technical planning record, not proposal prose.
