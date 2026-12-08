# Global hit-only angular summaries of the 3.2 GeV gyroid pilot

**Date:** 8 December 2026  
**Source pilot:** [GitHub Actions run 46903378452](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46903378452), artifact ID 15623881135  
**New analysis:** \`postprocessing/summarize_global_hit_scattering.py\`  
**Reproducibility workflow:** [Actions run 47982123121](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47982123121), successful. Artifact `global-hit-only-angular-summary`, ID `16132228948`; the same workflow also reproduced detector/CAD map descriptors in artifact `16133342694`.  
**Status:** Exploratory re-analysis of archived Geant4 hits; not classification validation.

## Question

Do the whole-window scattering-angle summaries distinguish the four gyroid target classes, or does most of the observable difference sit in their spatial structure?

This report summarises the global target-minus-empty angle distributions over the full ±8 mm target footprint. It is complementary to the local 16 × 8 mm spatial-map analysis.

## Input runs

The source artifact contains three beam-matched seed groups:
- 202612211
- 202612212
- 202612213

Each run requested 10,000 primary events. The recorded run metadata specifies:
- 3.2 GeV/c electron momentum;
- Geant4 version 11.4.3;
- EM Option 4;
- Gaussian beam σx = 4 mm and σy = 2 mm;
- RMS x/y divergences 0.5/0.2 mrad;
- provisional PLA repeat-unit model C3H4O2 at 1.24 g/cm³.

The PLA model and printed density are simulation assumptions, not a measured coupon formulation or an ELSA-approved sample material.

## Hit-only reconstruction

The analysis reads only the fields:
- \`event\`
- \`plane\`
- \`x_mm\`
- \`y_mm\`

It reconstructs upstream and downstream straight-line slopes from the three planes on each side, extrapolates the incoming line to z = 0, selects tracks inside ±8 mm in x and y, and forms \(\Delta\theta_x\), \(\Delta\theta_y\) in mrad.

The CSV columns \`target_path_mm\` and \`truth_*\` are not accessed. Target-path data are not used to reconstruct or summarise the detector observables.

For each seed, the target distribution is compared with its matching empty-beam distribution using raw descriptive differences:
- central-68% half-width in x and y;
- radial q90 and q95;
- fraction of tracks with radial deflection greater than 2 mrad.

No quadrature subtraction of target and empty angular widths is used. The reported differences are simple target-minus-empty changes in the same observed statistics.

## Tracks retained

The empty runs contained 9,385, 9,410 and 9,429 complete tracks inside the ±8 mm footprint for the three seeds. Across target classes and seed groups, the corresponding retained counts ranged from 9,398 to 9,462. Incomplete events and tracks outside the target footprint are omitted from these angle summaries.

## Global target-minus-empty differences

Entries are the mean across the three independent seed groups, with the sample standard deviation across those three seed-level values in parentheses. These SDs are descriptive; three seed groups are not enough for a strong population-level uncertainty claim.

| Geometry | Δ central-68 x width (mrad) | Δ central-68 y width (mrad) | Δ radial q90 (mrad) | Δ radial q95 (mrad) | Δ fraction above 2 mrad |
|---|---:|---:|---:|---:|---:|
| Network, 4 mm | 0.4235 (0.0097) | 0.4289 (0.0086) | 1.1457 (0.0080) | 1.4696 (0.0390) | 4.354 pp (0.307) |
| Network, 8 mm | 0.4238 (0.0003) | 0.4208 (0.0137) | 1.1202 (0.0124) | 1.4352 (0.0269) | 4.100 pp (0.188) |
| Sheet, 4 mm | 0.4527 (0.0138) | 0.4486 (0.0107) | 1.0983 (0.0246) | 1.3980 (0.0473) | 3.873 pp (0.358) |
| Sheet, 8 mm | 0.4493 (0.0037) | 0.4547 (0.0066) | 1.0945 (0.0121) | 1.3831 (0.0370) | 3.774 pp (0.265) |

Here “pp” denotes percentage points. For example, the network-4 fraction-above-2-mrad difference is a mean increase of 4.354 percentage points over its matching empty run.

### Absolute central-68 target widths

The mean absolute target central-68 half-widths across the three seed groups were:
- network-4: 0.595 mrad in x, 0.601 mrad in y;
- network-8: 0.595 mrad in x, 0.593 mrad in y;
- sheet-4: 0.624 mrad in x, 0.621 mrad in y;
- sheet-8: 0.620 mrad in x, 0.627 mrad in y.

The corresponding empty-reference widths were about 0.171 mrad in both projections. The sheet classes have slightly larger central-width increases than the network classes in this pilot, whereas the network classes have somewhat larger radial q90/q95 and >2 mrad tail increases. The radial-RMS difference is much less stable across seed groups (sample SD 0.23–0.50 mrad), consistent with its sensitivity to rare large-angle tails. These differences are descriptive and are not presented as a significance test.

## Interpretation

1. **Global widths are very similar across the four targets.** The target-minus-empty central-68 width increases lie in a narrow band: approximately 0.424–0.453 mrad in x and 0.421–0.455 mrad in y.
2. **The upper-tail and tail-fraction differences are also modest.** The q95 changes range from about 1.383 to 1.470 mrad; the >2 mrad fraction changes range from about 3.77 to 4.35 percentage points.
3. **One scalar global summary is therefore unlikely to capture the most useful class information in this dataset.** The earlier detector/CAD map comparison found strong spatial correspondence for network-4/network-8, moderate correspondence for sheet-8, and weak correspondence for sheet-4. The global summary is consistent with the broader point that spatial structure matters, but does not prove that a classifier can recover the four classes.
4. The slightly larger central-width increase for sheet-4 does not contradict its weak local CAD/scattering map correlation. A global width integrates the whole footprint and can be similar even when the cellwise patterns differ.
5. This is a retrospective pilot analysis on three Monte Carlo seed groups. It is not the independent Stage-B validation set and does not alter the failed Stage-B result.

## Reproduction

The committed script is:
\`postprocessing/summarize_global_hit_scattering.py\`.

The workflow:
- downloads the original Geant4 pilot and independent CAD artifacts;
- runs unit tests for the hit-only global summary;
- reconstructs hit-only angular observables for all four target classes and three matched seed groups;
- uploads a machine-readable JSON report as \`global-hit-only-angular-summary\`.

Actions run [47982123121](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47982123121) completed successfully. It passed the new hit-only regression tests, verified the archived source artifacts, reproduced the detector/CAD map comparison and uploaded the global angular summary. Artifact `global-hit-only-angular-summary` (ID 16132228948) includes the per-seed metrics, file SHA-256 hashes and explicit hit-only column audit. The machine-readable summary agrees with the values in the tables above.

## Gate status

- Geant4 pilot data: available and analysed retrospectively.
- Global hit-only summaries: descriptive pilot analysis only.
- Spatial detector/CAD map comparison: reproducible schema 2.1.
- Full beam-profile / target-offset robustness campaign: still running.
- Stage-B four-class validation: **failed** (10/12 overall; sheet-4 recall 1/3).
- Sealed Stage-B final-test seeds: untouched.
- Stage-C independent fresh validation: not launched.
