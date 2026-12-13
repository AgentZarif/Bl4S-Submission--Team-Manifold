# Stage-B fit/validation results — 3 December 2026

## Decision

**The Stage-B validation gate was not passed. The untouched final-test phase remains on hold.**

The position-resolved classifier correctly assigned 10 of 12 held-out target maps (83.3%), but sheet-4 mm recall was only 1/3 (33.3%), below the predeclared 70% per-class threshold. Both errors were sheet-4 mm assigned to network-8 mm. The result is useful pilot evidence, not a successful validation of all four classes.

## Execution and recovered artifact

- GitHub Actions run: [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636)
- Simulation source commit: `1fd9bc3f7bbd8f2122d065580e2cbee0a3caec68`
- Artifact: `stageb-fit-validation`, ID `15634677038`, 150,894,069 bytes
- Artifact ZIP SHA-256: `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c` (matches the digest reported by GitHub)
- Post-hoc per-file integrity audit: [Stage-B artifact integrity audit](./STAGEB_ARTIFACT_INTEGRITY_AUDIT_2026-12-13.md); it hashes all 121 archived files and validates all 40 run metadata records. The full sidecar manifest is retained separately from the original artifact.
- Analysis JSON inside artifact: `validation_analysis.json`
- Evaluator source hash embedded in that JSON: `bd47968546a5aff3516ca8b0c1de7be19c4a3ca9a0385c5960c2f517d4a3b15d`

All 40 simulation runs completed and produced 40 hit CSVs, 40 run logs and 40 run-metadata files. The runs comprised five training seed groups and three held-out validation seed groups, each with four gyroid targets and one empty control: 40 × 20,000 = 800,000 requested primary electrons.

The job was marked failed **after** writing `validation_analysis.json`. The final console-summary code looked up `results.target_minus_empty`, although the actual schema stores this result at `results.position_resolved_maps.target_minus_empty`. The resulting `KeyError` interrupted the later metadata-manifest step; it did not interrupt Geant4 transport or the classifier analysis.

A recovery audit of the archived files found 40/40 metadata records with the expected configuration, geometry/seed folder identity and consistent beam/tracker/material settings. Because the post-analysis manifest step did not run, the original artifact has no in-archive campaign manifest. A post-hoc sidecar manifest was generated on 13 December 2026 by hashing all 121 archived files; the original ZIP was not modified. This improves traceability of the recovered files but does not replace a campaign manifest created at simulation time.

## Frozen simulation and analysis configuration

- Geant4 11.4.3; electromagnetic Option 4
- Electron momentum: 3.2 GeV/c
- Material model: PLA repeat-unit approximation, C3H4O2, density 1.24 g/cm³
- Beam scenario: Gaussian, σx = 4 mm, σy = 2 mm; RMS divergences 0.5 and 0.2 mrad
- Tracker: six 50 μm silicon planes at z = −75, −50, −25, +25, +50, +75 mm; active area 20 × 10 mm²; 3 μm hit-coordinate smearing
- Analysis window: x ∈ [−8, 8] mm, y ∈ [−4, 4] mm; fixed origin, no registration; 1 mm bins (16 × 8 cells)
- Cell acceptance: at least five tracks
- Inputs: six-plane tracker hits only; no Geant4 truth, target ID feature or target-path feature
- Primary representation: target-minus-empty; target-only is the stated sensitivity analysis
- Classifier: mean Pearson correlation across the seven frozen spatial maps
- Holdout unit: entire seed group

The archived data audit reports 18,066–18,292 complete six-plane tracks in the analysis window per run. Each of the 12 held-out target maps had 128/128 cells meeting the minimum-track condition; all seven map features were available for each candidate class.

## Primary position-resolved result

Class order in the matrix is network-4 mm, network-8 mm, sheet-4 mm, sheet-8 mm. Rows are actual classes and columns are predicted classes.

| Actual \ Predicted | Network 4 | Network 8 | Sheet 4 | Sheet 8 |
|---|---:|---:|---:|---:|
| Network 4 | 3 | 0 | 0 | 0 |
| Network 8 | 0 | 3 | 0 | 0 |
| Sheet 4 | 0 | 2 | 1 | 0 |
| Sheet 8 | 0 | 0 | 0 | 3 |

| Metric | Result |
|---|---:|
| Overall accuracy | 10/12 = 83.3% |
| Balanced accuracy | 83.3% |
| Network-4 recall | 100% |
| Network-8 recall | 100% |
| Sheet-4 recall | 33.3% |
| Sheet-8 recall | 100% |
| Network-8 precision | 60.0% |
| Seed 202612306 accuracy | 3/4 |
| Seed 202612307 accuracy | 4/4 |
| Seed 202612308 accuracy | 3/4 |
| Seed-group bootstrap 95% interval | 75–100% |
| Within-seed label permutation test | p = 0.000300 (10,000 permutations) |

The top-minus-runner-up score margin had minimum 0.0147, median 0.4025 and maximum 0.6129. The median margin for sheet-4 mm was only 0.0303, compared with 0.5985 for network-4 mm, 0.5883 for network-8 mm and 0.2203 for sheet-8 mm. These are classifier-score margins, not calibrated probabilities.

### Sheet-4 / network-8 diagnostic

The two held-out sheet-4 errors were both predicted as network-8:

- Seed 202612306: network-8 score 0.0672 versus sheet-4 score −0.0409; margin 0.1081.
- Seed 202612308: network-8 score 0.0540 versus sheet-4 score 0.0238; margin 0.0303.

The one correct sheet-4 assignment (seed 202612307) was itself marginal: sheet-4 scored 0.0501 versus network-4 at 0.0355, a margin of 0.0147. Thus the weak sheet-4 recall is not a single anomalous fold. The target-only sensitivity representation reproduces the same 10/12 confusion matrix and the same two sheet-4-to-network-8 errors. The held-out maps all had full accepted-cell coverage, so low map occupancy is not the explanation.

This analysis does **not** establish why these two architectures are confused. Candidate issues to investigate on training/development data include the representational limits of the seven-map Pearson-template score, correlations between the CAD spatial patterns, and residual solid-volume/areal-density differences. Do not tune the classifier or acceptance thresholds against these held-out labels and then report the same 12 maps as independent validation.

### Separate Geant4 material-path diagnostic (not a classifier input)

I separately audited the Geant4 `target_path_mm` truth diagnostic at downstream tracker plane 5 for complete six-plane tracks whose reconstructed incident intercept fell inside the same 16 × 8 mm² window. This field was not read by the Stage-B evaluator and is not an admissible experimental classifier feature.

| Geometry | Mean event path, averaged over the three validation seeds | Median event path, median of the three seed medians | Fraction with nonzero target path |
|---|---:|---:|---:|
| Network 4 mm | 7.9876 mm | 8.0000 mm | 92.45% |
| Network 8 mm | 8.0020 mm | 8.0000 mm | 90.69% |
| Sheet 4 mm | 8.0714 mm | 8.4786 mm | 99.51% |
| Sheet 8 mm | 8.0175 mm | 8.2713 mm | 99.15% |

There were 18,066–18,281 accepted complete tracks per held-out seed/geometry sample. In the simulation, sheet-4 mm therefore has a very different path-occupancy distribution from network-8 mm, even though the detector-only spatial-map template assigned two sheet-4 mm samples to network-8 mm. This suggests the failure lies in how the current detector-observable map representation and Pearson-template rule capture the geometry, rather than an absence of any simulated path-level difference.

This is strictly a Geant4 truth-level diagnostic, not a detector measurement and not proof that the real experiment can distinguish the classes. It must not be used as a classifier input. It also does not resolve actual printed-coupon density/areal-mass matching.

## Position-independent control

On the same held-out seeds, the seven-number whole-window global-summary nearest-centroid baseline achieved:

- Target-minus-empty: 6/12 (50.0%) accuracy and balanced accuracy.
- Target-only: 3/12 (25.0%) accuracy and balanced accuracy.

The position-resolved method performs better in this small validation sample, but this three-seed result alone does not prove a general advantage for the proposed method.

## Predeclared gate assessment

| Criterion | Frozen threshold | Observed | Assessment |
|---|---:|---:|---|
| Overall accuracy | ≥80% | 83.3% | Pass |
| Balanced accuracy | ≥75% | 83.3% | Pass |
| Recall for every class | ≥70% | Sheet-4: 33.3% | **Fail** |
| Seed-group bootstrap lower 95% bound | >25% | 75% | Pass |
| Within-seed permutation p-value | <0.05 | 0.000300 | Pass |

The point estimate and statistical checks are encouraging, but they do not override the failed sheet-4 recall requirement. There are only three independent held-out seed groups, so the bootstrap interval is coarse and should not be read as a precise uncertainty estimate. The permutation test asks whether the fixed predictions align with labels better than the specified within-seed label-shuffling null; it does not establish robustness to new beam conditions, misalignment, physical printing variability or other sample libraries.

**Decision: no final-test run.** Keep the ten untouched final-test seeds sealed. First repair the CLI summary bug and its regression test, then develop and freeze any revised method using only training/development material. A changed classifier or representation requires a fresh independent validation set; the original Stage-B holdout cannot be re-labelled as untouched after it has informed method development.

## CAD solid fraction and physical mass matching

The existing STL audit reports these solid fractions for the nominal 16 mm cube:

| CAD geometry | Solid fraction | Idealized PLA mass at 1.24 g/cm³ |
|---|---:|---:|
| Network 4 mm | 49.9399% | 2.53647 g |
| Network 8 mm | 49.9422% | 2.53659 g |
| Sheet 4 mm | 50.3133% | 2.55543 g |
| Sheet 8 mm | 50.0190% | 2.54049 g |

The sheet-4 mm CAD solid fraction is 0.6930% above the mean of the other three. The masses in this table are **idealized CAD-derived estimates**, not measurements. They assume a perfect 16 mm cube and uniform PLA at the nominal density; they exclude real print porosity, extrusion variation, supports, seams, additives and dimensional deviations.

No actual printed-coupon masses or measured dimensions were available in the Stage-B artifact. Therefore physical mass/areal-density matching remains unverified. Before claiming that the four physical targets are material-matched, weigh each printed coupon, record its measured dimensions and identify the exact filament and any supports, adhesives, coatings or other materials. If coupons have not yet been printed, record that explicitly.

## Corrective code change

The CLI summary now reads the primary classifier from `results.position_resolved_maps.target_minus_empty` and the control from `results.global_summary_baseline.target_minus_empty`. A unit regression test covers these result namespaces, including the summary values that previously caused the `KeyError`.

The Stage-B acceptance thresholds and classifier are unchanged by this reporting fix. The archived result above remains the result of the original Stage-B simulation/analysis source revision.
