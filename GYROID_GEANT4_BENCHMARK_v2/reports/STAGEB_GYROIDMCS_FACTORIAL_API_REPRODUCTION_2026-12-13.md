# GyroidMCS factorial API reproduction on Stage-B training data

**Date:** 13 December 2026  
**Package API:** `analyze_architecture_pitch_blocks` in GyroidMCS 0.1.0 pre-alpha  
**Evidence layer:** Geant4 detector-hit-derived development data  
**Purpose:** exercise the new public proposal-endpoint API on actual archived hit CSVs and check that its results reproduce the separately written training analysis.

## Result

The public GyroidMCS hit-only reconstruction and blocked factorial API processed all **25 Stage-B training hit CSV files** (five independent seed groups × four target geometries plus one empty reference per seed). The workflow removed the validation directory before any analysis and did not access the ten sealed final-test groups.

The public API reproduced the expected balanced network-versus-sheet contrast:

| Contrast | Mean across five training seed groups | Nominal 95% Student-t interval |
|---|---:|---:|
| Architecture, x | +0.026314 mrad | [+0.018556, +0.034072] mrad |
| Architecture, y | +0.029523 mrad | [+0.021857, +0.037188] mrad |
| Pitch, x | +0.004540 mrad | [−0.002102, +0.011183] mrad |
| Pitch, y | −0.000098 mrad | [−0.013391, +0.013195] mrad |
| Architecture × pitch, x | −0.004180 mrad | [−0.015435, +0.007076] mrad |
| Architecture × pitch, y | −0.004983 mrad | [−0.015092, +0.005126] mrad |

The architecture contrasts and confidence intervals agree with the separate training-bank factor-effects analysis up to floating-point precision. The pitch and interaction intervals include zero.

These are exploratory results from five Monte Carlo seed groups in the Geant4 development cohort. They are **not** independent physical validation, not a prospectively preregistered analysis, and not evidence that four-class classification succeeded.

## Exact input and software handling

- Each raw CSV was passed through `gyroidmcs.detector.reconstruct_hit_only_csv`.
- Track reconstruction used only `event`, `plane`, `x_mm` and `y_mm`.
- The public API calculated whole-run central-68% half-widths for reconstructed `Δθx` and `Δθy`, matched target-minus-empty contrasts, and block-level architecture, pitch and interaction effects.
- Confidence intervals used the five complete seed groups as independent blocks. Individual tracks were not treated as independent experimental replicates.
- The output retained the reconstruction audit and SHA-256 for each input file through its `TrackBatch` provenance.

**Empty-reference caveat:** the historical Stage-B training campaign contains only one empty-control run per seed group, not separate before/after controls. To exercise the new API's input contract, the same empty `TrackBatch` was supplied in both the `empty_pre` and `empty_post` slots. It is one control run duplicated in the input structure, not two measurements. It cannot estimate empty-reference drift. Because the same reference width is subtracted from all four target geometries, it cancels algebraically from the balanced architecture and pitch contrasts. A real BL4S measurement block must use distinct pre- and post-block empty runs as specified in the provisional protocol.

## Reproduction

The exact script is `reproduce_stageB_training_with_gyroidmcs_factorial.py`.

- Source archive: Stage-B workflow [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636), SHA-256 `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`.
- Exact repository commit: `438f6ff8994f1125aff000beebd15d5d13f3ee6a`.
- Reproduction workflow: [49082023076](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082023076).
- Reproduction artifact: [16662966209 — stageb-training-diagnostics-reproduction](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082023076).
- Artifact SHA-256: `f4ce605bc86ee425fd3ccb26b2d22ca260d65e70c659c4ed6c957fa4165cb114`.

The API and its versioned report schema are covered by package regression tests and cross-platform CI run [49081909706](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49081909706), in which all eight package CI jobs passed.

## Interpretation limits

- This is a reproducibility test of the public software on an existing development simulation cohort.
- The historical one-empty-per-seed data cannot test pre/post empty stability.
- The five seed groups provide limited precision; nominal t intervals rely on small-sample assumptions.
- The Geant4 beam, PLA material, tracker resolution and alignment are simulation assumptions, not confirmed facility measurements.
- The original Stage-B four-class validation gate remains failed: 10/12 overall, sheet-4 mm recall 1/3.
- No Stage-B final-test data or physical coupon measurement was used.

This is a software-reproduction record, not proposal prose or a claim of successful experimental identification.
