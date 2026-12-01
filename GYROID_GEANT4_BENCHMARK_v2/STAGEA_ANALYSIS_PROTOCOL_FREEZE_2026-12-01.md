# Stage-A analysis protocol freeze

**Timestamp:** 1 December 2026  
**Scope:** three-seed, 10,000-primary-per-class Option 4 pilot  
**Status:** written after the remote campaign was launched but before inspecting any Stage-A spatial-map outcome. This is an analysis freeze, not a claim of a pre-registered external study.

## Fixed data design

- Geant4 11.4.3, EM Option 4.
- Electron momentum: 2.5 GeV/c (illustrative DESY scenario, not confirmed beam setting).
- Four fixed CAD classes: network-4 mm, network-8 mm, sheet-4 mm, sheet-8 mm.
- Three independent seeds: 202612101, 202612102, 202612103.
- 10,000 generated primary electrons per target geometry and seed.
- One 10,000-event empty run per seed, with matched run settings.
- Four 16 × 16 × 16 mm³ CAD targets; nominally, not physically, material matched.
- Analysis square: x,y ∈ [−7,+7] mm, selected to be contained within the assumed 10 mm-radius uniform beam.
- Reconstruct incident intercept and projected angle changes from the six smeared hit positions only.

The target and empty runs reuse the same seed label to keep replicate bookkeeping aligned. This is not exact event-by-event pairing: material interactions change the sequence of random draws after the target.

## Forbidden classifier inputs

The map and any future detector-only classifier must not use:
- Geant4 truth direction or true kinetic energy;
- Geant4 primary target path length;
- target geometry name, seed number, file path or run ordering;
- any variable that would not be available from the real tracker measurement.

The truth/path columns may remain in raw records for separate debugging and transport validation; they are excluded from this analysis.

## Frozen spatial scales

Build and report all four map bin widths:
- 0.5 mm (28 × 28 cells);
- 1.0 mm (14 × 14 cells);
- 2.0 mm (7 × 7 cells);
- 3.5 mm (4 × 4 cells).

Do not select one scale after seeing which best separates classes. Treat coarser bins as higher-statistics summaries and the 0.5 mm grid as the most spatially detailed, likely noisier map.

## Frozen per-cell metrics

For every target and its empty-control map, report:
1. median Δθx and Δθy;
2. central-68% half-width of Δθx and Δθy;
3. MAD-based robust scale of Δθx and Δθy;
4. median radial scattering magnitude;
5. mean-square Δθx and Δθy (tail-sensitive diagnostic only);
6. radial fractions above 1, 2 and 4 mrad (tail diagnostics only);
7. number of accepted tracks in the cell.

Target-minus-empty map differences are descriptive differences of cell metrics. They are **not** treated as exact deconvolution of non-Gaussian scattering widths.

## Frozen seed-reproducibility comparison

For every scale and primary metric:
- calculate Pearson spatial-map correlation for all within-class seed pairs;
- calculate Pearson spatial-map correlation for all between-class seed pairs;
- require at least five accepted target tracks and five empty-control tracks in the cell in both seed-pair maps;
- require at least eight jointly valid cells for a reported correlation;
- report the number of valid pairs and cells, not just a median correlation;
- retain all individual pair correlations.

The summary statistic is the median within-class correlation, median between-class correlation, and their difference. With three seeds per class these are descriptive pilot summaries; they are not precise population estimates or hypothesis tests.

## What Stage A can and cannot conclude

Stage A can estimate:
- whether spatial maps are reproducible across three independent seeds for a given CAD class;
- whether within-class map correlations are systematically higher than between-class correlations;
- which spatial scales are adequately populated at the proposed event budget;
- which metrics are dominated by sparse-cell and tail noise.

Stage A cannot by itself establish:
- a calibrated four-class error rate;
- generalization to new seeds or real beam data;
- robust single-view classification;
- feasibility of a physical rotation stage or sparse-angle acquisition;
- actual areal-density matching of fabricated coupons.

## Decision after Stage A

Do not tune the binning/metrics to the best observed class separation and then evaluate on the same seeds. Use Stage A only to select a candidate analysis and estimate required event counts. Freeze that analysis, generate new independent training/validation/test seeds, and use a final untouched test-seed bank for any classification claim.

If Stage A does not show within-class seed reproducibility, do not increase statistics blindly. First diagnose beam-profile, alignment, geometry-boundary and estimator effects. If stable spatial structure exists but four classes overlap, test the scientifically narrower binary contrasts (network vs sheet; 4 vs 8 mm) as separate predeclared questions. If single-view performance remains inadequate, a sparse-angle extension is only a contingency and must be checked against the established MCS/electronCT prior art and physical holder feasibility.
