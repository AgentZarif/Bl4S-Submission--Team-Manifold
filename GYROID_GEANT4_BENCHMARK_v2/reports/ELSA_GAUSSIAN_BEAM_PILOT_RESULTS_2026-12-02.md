# ELSA Gaussian-beam gyroid classification pilot — results and audit

**Date:** 2 December 2026  
**Status:** completed simulation pilot; not facility approval and not independent final validation  
**Primary run:** [GitHub Actions 46883876953](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46883876953)  
**Source commit:** `027ae4e0d15cd38cc6dd86a825762971677ea35f`  
**Primary artifact:** `elsa-gaussian-gyroid-pilot`, artifact ID `15610476118`

## Executive result

The ELSA-style Gaussian-beam Geant4 campaign has run successfully at 2.9 and 3.2 GeV/c. On the preselected 16 × 8 mm² analysis window, the four-class, held-out-seed map-template diagnostic gave:

| Momentum | Correct | Accuracy / balanced accuracy | Sheet-4 mm recall |
|---:|---:|---:|---:|
| 2.9 GeV/c | 10/12 | 83.3% | 1/3 (33.3%) |
| 3.2 GeV/c | 12/12 | 100% | 3/3 (100%) |

These are **exploratory three-seed results**, not final generalization estimates. The 2.9 GeV/c condition has a clear failure mode: sheet-4 mm is confused twice, once with sheet-8 mm and once with network-8 mm. At 3.2 GeV/c all 12 class predictions are correct, but the sheet-4 mm top-versus-runner-up score margins are small (0.0206, 0.0354 and 0.0506). A perfect 12/12 pilot result must not be described as a reliable 100% classifier.

The primary 16 × 8 mm² window was carried forward from the earlier active-area study before this ELSA campaign. Other window sizes are also present in the exploratory output JSON; they are not used to replace the preselected primary window after seeing the ELSA results.

## Simulation configuration confirmed in the Actions logs

Each of the three successful campaigns contains 30 Geant4 runs:
- two separate beam momenta: 2.9 and 3.2 GeV/c;
- three seed groups per momentum;
- for each seed group: four target geometries plus one empty control;
- 10,000 generated primaries per run;
- 300,000 requested primaries per campaign.

The merged-main job's `RUN_CONFIG` messages confirm:
- Geant4 11.4.3, electromagnetic Option 4;
- `elsa_gaussian` transverse source;
- Gaussian widths σx = 4.0 mm and σy = 2.0 mm;
- RMS angular divergences 0.5 mrad and 0.2 mrad;
- 20 × 10 mm² tracker active dimensions;
- separate momenta 2.9 and 3.2 GeV/c.

The carried-over detector model uses six 50 μm silicon planes at z = −75, −50, −25, +25, +50 and +75 mm, with 3 μm Gaussian hit-coordinate smearing. These are simulation assumptions, not a complete ANEMONE detector/DAQ response model or operator-confirmed plane material budget.

The target material is a provisional PLA repeat-unit model C3H4O2 at 1.24 g/cm³. Geant4 reports radiation length 315.423 mm and mass radiation length 39.1124 g/cm². This is not a measurement of a manufactured coupon and does not constitute ELSA safety approval.

The exact beam settings are verified from the Actions job logs. The three pilot artifacts' per-run `run_metadata.json` files do **not** store the Gaussian widths, divergences, beam-profile name or tracker dimensions. The C++ writer was updated in commit `17f7f87af8239f17244199f9f6b965d9051dd178`; ELSA rerun [46903378452](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46903378452) is the first campaign expected to include the new fields. Inspect its artifact and metadata JSON before relying on the updated schema in Stage B.

## Frozen primary analysis and held-out protocol

Primary analysis:
- centred 16 × 8 mm² window (x = ±8 mm, y = ±4 mm);
- 1 mm × 1 mm bins, 16 × 8 = 128 cells;
- seven hit-derived maps: median Δθx, median Δθy, central-68% half-width x/y, MAD scale x/y and median radial deflection;
- for each candidate class, average the Pearson correlations over the seven corresponding spatial maps; choose the highest-scoring template;
- primary representation: target-minus-matched-empty maps;
- sensitivity representation: target-only maps;
- a cell's map metrics are populated only when at least five tracks are available.

The classifier uses tracker-hit coordinates to reconstruct track intercepts and incoming/outgoing slopes. It does not use Geant4 `target_path_mm`, truth direction, truth energy or target-ID features.

For each held-out seed group, templates are built from the other two seed groups. All four target classes from the held-out group are kept out together. Thus there are 12 held-out class predictions per momentum, but only **three independent seed groups**. Do not treat the 12 predictions as 12 independent random test trials.

## Classifier results

Class order in each confusion matrix is network-4 mm, network-8 mm, sheet-4 mm, sheet-8 mm. Rows are actual classes; columns are predicted classes.

### 2.9 GeV/c

Primary target-minus-empty confusion matrix:

```
[[3, 0, 0, 0],
 [0, 3, 0, 0],
 [0, 1, 1, 1],
 [0, 0, 0, 3]]
```

Per-class recall:
- network-4 mm: 3/3;
- network-8 mm: 3/3;
- sheet-4 mm: 1/3;
- sheet-8 mm: 3/3.

Per held-out seed group:
- seed 202612201: 3/4 correct; sheet-4 mm → sheet-8 mm;
- seed 202612202: 4/4 correct;
- seed 202612203: 3/4 correct; sheet-4 mm → network-8 mm.

The target-only sensitivity diagnostic gives the same 10/12 predictions and confusion matrix. The median top-versus-runner-up score margin for sheet-4 mm examples is only 0.0396.

### 3.2 GeV/c

Primary target-minus-empty confusion matrix:

```
[[3, 0, 0, 0],
 [0, 3, 0, 0],
 [0, 0, 3, 0],
 [0, 0, 0, 3]]
```

Per-class recall is 3/3 for all four classes. Each held-out seed group gave 4/4 correct. The target-only sensitivity diagnostic also gives 12/12 and the same predictions.

However, the median top-versus-runner-up score margin for sheet-4 mm is only 0.0354 (individual margins 0.0206, 0.0354 and 0.0506). The correct assignment is therefore less separated than the network-class assignments. Increasing independent seed count and testing nuisance variation are essential before making a reliability claim.

## Independently reconstructed occupancy

The supplied analysis JSON's occupancy summary focuses on cells with at least 25 tracks. I independently reconstructed six-plane tracks from each raw CSV using only event, plane, x_mm and y_mm, then recalculated 1 mm cell counts and the actual five-track mask.

Across the 24 target runs (both energies):
- 9,069–9,167 reconstructed tracks per run fall inside the 16 × 8 mm² window (out of 10,000 generated primaries);
- each target run has 125–128 of 128 cells with at least five tracks;
- after requiring both target and matched-empty control cells to have at least five tracks, each classifier comparison retains at least 125 and at most 128 cells;
- the number of target cells with at least 25 tracks ranges from 101 to 110;
- median cell occupancy is approximately 51.5–59 tracks; minimum individual cell occupancies are 2–8 tracks.

All 2.9 GeV/c empty controls have at least five tracks in all 128 cells. At 3.2 GeV/c, one empty control has 126 valid cells and the other two have 128. Thus the map is not losing its edge region wholesale: only zero to three cells are masked in the primary target-minus-empty analysis for any individual class/seed comparison. The nonuniform Gaussian illumination remains important, so occupancy is reported rather than hidden behind a single median.

## Repeat-run reproducibility

Three successful ELSA pilot runs/artifacts are available:

| Actions run | Source revision | Artifact ID |
|---|---|---:|
| [46876627264](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876627264) | `976d81c0519f13f6fb4afaba4902179910feda79` | 15607450591 |
| [46876799636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876799636) | `83713ee5d4a2a29131dab089b230de4eb2fa0b70` | 15608200636 |
| [46883876953](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46883876953) | `027ae4e0d15cd38cc6dd86a825762971677ea35f` | 15610476118 |

Across all three:
- all 30 raw hit CSVs are byte-for-byte identical;
- all 30 per-run metadata JSONs are byte-for-byte identical;
- classifier predictions do not change;
- the largest score difference between the compared analysis JSONs is (2.22\times10^{-16}), consistent with floating-point round-off.

This establishes same-seed computational reproducibility across the three campaign executions. They use the same seed groups, so this is **not independent-seed validation**.

Primary merged-main ZIP SHA-256:

```
353f7bcab855ec8614e52225c8f169fa6251c2481137b2046512f9da087ab070
```

## Data/provenance issues found

1. Both generated `rectangular_window_analysis.json` files carry a stale `purpose` string saying they are retrospective crops of Stage-A 2.5 GeV/c uniform-disk data. This is an inherited label from the reused Stage-A evaluator, not the actual campaign configuration. The ELSA Gaussian settings are confirmed by the Actions `RUN_CONFIG` logs and the versioned ELSA workflow. This label must be corrected in the analysis writer for subsequent campaigns.
2. The three pilot artifacts predate the run-metadata schema correction. Commit `17f7f87af8239f17244199f9f6b965d9051dd178` now serializes beam profile, Gaussian sigmas, divergences, tracker dimensions, plane positions/thickness and hit smearing; verify those fields in the pending rerun artifact 46903378452 before Stage B.
3. The pilot omits the ELSA energy spread, actual measured beam profile, detector efficiency/segmentation response, readout timing, multi-track association and pile-up. These require operator information and further modelling.
4. The exact PLA material is not identified. A repeat-unit approximation in Geant4 does not settle fire safety or sample density.

## Interpretation and next gate

The pilot supports a **promising fixed-view finite-library classification hypothesis at the 3.2 GeV/c simulated setting**. The 2.9 GeV/c setting is weaker, particularly for sheet-4 mm. The 3.2 GeV/c sheet-4 mm score margins are still modest.

The next defensible computational step is an independent Stage-B campaign at 3.2 GeV/c using new seed groups, a frozen 16 × 8 mm² / 1 mm / seven-map / target-minus-empty protocol, 20,000 primaries per run, and a train/validation/final-test split (5/3/10 seed groups). The final 10 groups must remain untouched until the analysis and decision thresholds are frozen. The 2.9 GeV/c pilot remains a separately reported lower-performing comparison, not a pooled energy.

Even a successful Stage-B simulation would establish only simulated detector-level discrimination under the specified model. It would not establish real ELSA feasibility until the ANEMONE/DAQ rate, beam profile, detector response, sample holder and exact material safety are confirmed.

## Position-independent global-summary control

I also evaluated a deliberately simpler control that removes spatial position from the data. Each target/empty run was reduced to seven global scattering summaries over the complete 16 × 8 mm² window (the same seven kinds of observables, but one number per feature rather than 128-cell maps). A nearest-class-centroid classifier was trained on two seed groups and evaluated on the held-out group, repeating across the three seeds. Feature distances were standardized using only the two training groups.

| Energy | Target-only global summaries | Target-minus-empty global summaries | Position-resolved map classifier |
|---|---:|---:|---:|
| 2.9 GeV/c | 4/12 (33.3%) | 3/12 (25.0%) | 10/12 (83.3%) |
| 3.2 GeV/c | 7/12 (58.3%) | 7/12 (58.3%) | 12/12 (100%) |

For the 3.2 GeV/c target-minus-empty global-summary baseline, the confusion matrix (actual rows, predicted columns; network-4, network-8, sheet-4, sheet-8) is

```
[[2, 1, 0, 0],
 [1, 2, 0, 0],
 [0, 0, 2, 1],
 [0, 0, 2, 1]]
```

This is consistent with the position-resolved map pattern carrying information not captured by one position-independent global scattering summary. It is **not** definitive evidence: the global baseline is a simple exploratory nearest-centroid comparator, only three seed groups are available, and other global-only models could perform differently. The reproducible script is [evaluate_elsa_global_summary_baseline.py](./evaluate_elsa_global_summary_baseline.py); machine-readable results are in [ELSA_GLOBAL_SUMMARY_BASELINE_2026-12-02.json](./ELSA_GLOBAL_SUMMARY_BASELINE_2026-12-02.json).

## CAD solid-fraction mismatch and mass-control limitation

The merged-main STL signed-volume audit gives these CAD solid fractions in the common 16 mm cube:

| Geometry | CAD solid fraction |
|---|---:|
| Network-4 mm | 49.9399% |
| Network-8 mm | 49.9422% |
| Sheet-4 mm | 50.3133% |
| Sheet-8 mm | 50.0190% |

The sheet-4 mm mesh is approximately 0.693% higher in solid volume than the mean of the other three classes. With the same wall material and nominal density, that is a small but real CAD material-volume difference. A uniform global rescaling of a map feature does not by itself explain Pearson spatial-map correlation, because Pearson correlation is invariant to a positive affine transformation; however, class-specific local wall distributions, manufacturing deviations and as-built mass differences are not removed by that invariance.

Accordingly, the current result must be described as classification of the **four supplied CAD meshes as they stand**, not as proof that architecture alone is identifiable at exactly matched areal density. For a physical experiment, weigh every printed coupon, measure the external dimensions and report the as-built mass/areal-density spread. Before making a topology-only claim, either regenerate the CAD samples to a common solid fraction or include a material-budget-matched control/nuisance study. The final proposal must continue to say “nominally material-matched” until this is resolved.
