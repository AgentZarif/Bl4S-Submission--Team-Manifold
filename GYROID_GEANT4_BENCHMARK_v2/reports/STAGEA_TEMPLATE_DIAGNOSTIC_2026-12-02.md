# Stage-A spatial-map pilot: seed-held-out diagnostic

**Analysis date:** 2 December 2026  
**Simulation run:** [Geant4 Stage-A run 46696091683](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46696091683)  
**Source artifact:** gyroid-stageA-spatial-map-pilot (32.1 MB)  
**Protocol:** STAGEA_ANALYSIS_PROTOCOL_FREEZE_2026-12-01.md

## Executive result

The three-seed Stage-A campaign has completed successfully. It contains 12 target runs (four geometries × three seeds), three empty controls, and 10,000 requested primaries per run: 120,000 target primaries and 30,000 empty primaries in total.

The detector-hit-derived maps contain a reproducible spatial pattern across seeds. An exploratory leave-one-seed-group-out template diagnostic assigned 11 of 12 maps correctly at 1.0 mm binning (91.7%); target-only maps gave the same result. At 0.5 mm, performance was 9/12 (75.0%); at 2.0 mm it was 6/12 (50.0%) for target-minus-empty maps; at 3.5 mm it was 5/12 (41.7%).

**This is encouraging pilot evidence, not a validated 91.7% classifier.** It uses only three held-out seed groups, and 1 mm was identified as the strongest of four scales after examining the Stage-A results. The final classifier, scale, metrics and thresholds must be frozen and tested on new seeds. The main observed weakness is sheet-4 mm: two of three held-out maps were classified correctly, and the error was sheet-4 mm predicted as network-8 mm.

The main research insight is that spatially aggregated maps may contain architecture information that was not visible in the previous individual-track feature pilot, which was near four-class chance. That difference justifies a carefully controlled independent-seed validation campaign.

## 1. Campaign execution and data quality

| Item | Result |
|---|---:|
| Geant4 version / EM model | 11.4.3 / Option 4 |
| Momentum scenario | 2.5 GeV/c |
| Target classes | network-4, network-8, sheet-4, sheet-8 |
| Seeds | 202612101, 202612102, 202612103 |
| Primaries per target and seed | 10,000 |
| Target primary total | 120,000 |
| Empty controls | 3 × 10,000 = 30,000 |
| Total primaries | 150,000 |
| Analysis square | x,y ∈ [−7,+7] mm |
| Detector map features | Six hit positions only; truth and Geant4 path excluded |

All 12 target runs produced approximately 9,968–9,981 complete six-plane tracks. The number inside the 14 × 14 mm analysis window ranged from 6,159 to 6,320, with a mean of 6,229.5 tracks per target sample.

There were no duplicate plane rows or out-of-range plane rows reported by the map-builder audits. Truth variables and Geant4 target path lengths were excluded from map construction.

### Spatial occupancy

| Grid width | Cells | Median target tracks/cell | Range of median across runs | Cells with ≥25 tracks |
|---|---:|---:|---:|---:|
| 0.5 mm | 784 | 8 | 8 | 0 / 784 in every run |
| 1.0 mm | 196 | 31.8 | 30.5–32.0 | 172–181 |
| 2.0 mm | 49 | about 127 | about 124–130 | 49 |
| 3.5 mm | 16 | about 390 | about 382–400 | 16 |

At 1 mm, every target cell had at least 12–20 tracks, and roughly 88–92% of cells had at least 25 tracks. This is a materially better compromise between map resolution and per-cell sample size than 0.5 mm. The 0.5 mm grid is too sparse for stable per-cell quantile estimates at 10,000 primaries.

## 2. Seed-to-seed map reproducibility

The frozen Stage-A summary compares same-class maps from different seeds with maps from different geometry classes. Correlations are calculated only where both target and empty maps have at least five accepted tracks per cell in both seed-pair maps. There are 12 within-class seed pairs and 54 between-class seed pairs per metric.

At 1 mm, the median spatial-map correlations were:

| Detector-only map metric | Within-class median correlation | Between-class median correlation | Difference |
|---|---:|---:|---:|
| Median Δθx | −0.008 | 0.036 | −0.044 |
| Median Δθy | 0.043 | −0.011 | 0.055 |
| Central-68% half-width, x | 0.403 | 0.020 | 0.383 |
| Central-68% half-width, y | 0.300 | 0.017 | 0.283 |
| MAD scale, x | 0.317 | 0.018 | 0.299 |
| MAD scale, y | 0.323 | 0.025 | 0.298 |
| Median radial scattering | 0.433 | 0.001 | 0.432 |

The spatial pattern is carried more strongly by spread/scale maps than by the per-cell median angular deflection. The 1 mm scale shows the clearest within-class versus between-class separation for these robust spread metrics.

At 0.5 mm, the within-class correlations are weaker, consistent with sparse per-cell statistics. At 2 mm the maps are better populated but spatial detail is averaged away. At 3.5 mm several robust map metrics lose within-class advantage over between-class maps.

These pairwise correlations are descriptive: the 12 within-class pairs and 54 between-class pairs share seed-level maps and are not 66 independent experiments.

## 3. Exploratory held-out-seed template diagnostic

I added a small reproducible evaluator, evaluate_seed_holdout_templates.py. For each of the three folds, it holds out one entire seed group across all four geometries, builds each class template from the other two seeds, and predicts the four held-out maps by the mean Pearson spatial-map correlation across seven frozen map metrics:

- median Δθx and Δθy;
- central-68% half-widths in x and y;
- MAD scales in x and y;
- median radial scattering.

No seed ID, geometry name, Geant4 truth column, or target_path_mm value is used as a feature. The result is explicitly a template diagnostic, not a tuned machine-learning classifier.

### Four-class result

Confusion matrix at 1 mm; rows are actual classes and columns are predicted classes:

| Actual \ Predicted | Network 4 mm | Network 8 mm | Sheet 4 mm | Sheet 8 mm |
|---|---:|---:|---:|---:|
| Network 4 mm | 3 | 0 | 0 | 0 |
| Network 8 mm | 0 | 3 | 0 | 0 |
| Sheet 4 mm | 0 | 1 | 2 | 0 |
| Sheet 8 mm | 0 | 0 | 0 | 3 |

The fold results were 4/4 correct for seed 202612101, 3/4 for seed 202612102, and 4/4 for seed 202612103.

| Bin width | Target-minus-empty | Target-only sensitivity check |
|---|---:|---:|
| 0.5 mm | 9/12 (75.0%) | 9/12 (75.0%) |
| 1.0 mm | 11/12 (91.7%) | 11/12 (91.7%) |
| 2.0 mm | 6/12 (50.0%) | 7/12 (58.3%) |
| 3.5 mm | 5/12 (41.7%) | 5/12 (41.7%) |

At 1 mm, the derived binary contrasts were also 11/12 for network-versus-sheet and 11/12 for 4-versus-8 mm pitch. These are not independent results: both binary errors come from the same sheet-4 mm map being assigned to network-8 mm.

### The weak class is sheet-4 mm

Network-4 and network-8 were each correct in all three folds. Sheet-8 was also correct in all three. Sheet-4 was correct in only two of three folds; its template-correlation margins were small, and one held-out seed was assigned to network-8 mm.

This is the most important limitation revealed by Stage A. A single headline accuracy would conceal the weak sheet-4 / network-8 boundary. Stage B must report class-specific recall and template-score margins, not only overall accuracy.

## 4. What this does and does not establish

### Supported by the pilot
- Geant4 successfully imported and transported through all four gyroid STLs.
- The previous target-path diagnostic correction and independent straight-ray path check have a passing reproducible CI run: [run 46690228605](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46690228605).
- The 1 mm detector-observable maps have enough cell occupancy for a more serious validation.
- Same-class spatial spread maps are more correlated across seeds than between different classes for several robust metrics.
- A simple held-out-seed map-template diagnostic suggests a possible four-class signal not seen in the earlier per-track-only classifier.

### Not established
- A generalizable four-class error rate.
- Reliable identification of sheet-4 mm.
- Robustness to realistic beam profile, momentum spread, alignment, tracker response or physical print tolerances.
- Physical areal-density matching of the coupons.
- A DESY-ready detector model or confirmed telescope details.
- Experimental feasibility on the actual BL4S beamline.

The 91.7% number must be described only as an exploratory leave-one-seed-out diagnostic on 12 maps from three seeds. It is not a final test accuracy or a competition-ready performance claim. The 1 mm scale is a candidate selected from the Stage-A pilot, not a pre-existing externally validated optimum.

## 5. Stage-B recommendation

Use Stage A to freeze a candidate analysis, then evaluate it on new, untouched random seeds.

### Candidate frozen analysis
- Analysis window: ±7 mm in x and y.
- Spatial bins: 1.0 mm (14 × 14 cells).
- Primary map metrics: the seven robust/median metrics listed above.
- Template score: mean Pearson correlation across those seven maps against each class's training-seed template.
- Primary output: four-class confusion matrix, balanced accuracy, per-class recall, and correct-versus-next-best template margins.
- Keep target-only maps as a baseline sensitivity check; use empty-control maps as a separately documented detector/beam reference.
- Do not use target_path_mm or any truth column in the classifier.

### Independent seed design
A feasible confirmatory campaign is 18 entirely new seed groups, never reusing the three Stage-A seeds:
- 5 training seeds;
- 3 validation seeds;
- 10 untouched final test seeds.

Each seed group should include four target geometries and one empty control, all using the same nominal beam-generation settings. Hold out entire seed groups, not random tracks, to avoid leakage from common beam phase space. The training bank builds class templates; validation checks the frozen pipeline; final test seeds are not examined until the model, scale, metric set, nuisance treatment and acceptance thresholds have been committed.

### Event budget
Stage A produced about 6,230 accepted tracks per 10,000 generated target primaries, or a median of about 32 tracks in each 1 mm cell. Consider 20,000 primaries per target/seed in Stage B to approach roughly 60–65 accepted tracks per cell. That would mean 18 × 5 × 20,000 = 1.8 million primary electrons across four target classes plus the shared empty controls. This is a substantial remote simulation, so it should be run as separate training/validation and final-test campaigns with manifest hashes and preserved artifacts.

### Acceptance criteria to freeze before Stage B
- Four-class balanced accuracy and overall accuracy on the untouched test-seed bank.
- Per-class recall, with a specific requirement for sheet-4 mm.
- Confidence intervals resampled by seed group, not by individual event alone.
- A seed-level permutation baseline.
- Correct-versus-next-best template-score margin distributions.
- Sensitivity to beam divergence/profile, beam momentum, hit resolution, target translation/rotation and material density.

Do not set the final performance threshold after seeing the test labels. A reasonable go/no-go target should require clearly above-chance four-class performance and no single geometry class collapsing toward chance, but the precise numerical thresholds should be frozen with the final team before generating or opening the test bank.

## Decision

**Stage A is a promising pilot, not a victory lap.** It has identified a plausible spatial-map signal and a candidate 1 mm analysis scale. It has also isolated the hardest class boundary: sheet-4 mm versus network-8 mm. The next meaningful result is independent-seed validation of that boundary under realistic detector and beam nuisance conditions.
