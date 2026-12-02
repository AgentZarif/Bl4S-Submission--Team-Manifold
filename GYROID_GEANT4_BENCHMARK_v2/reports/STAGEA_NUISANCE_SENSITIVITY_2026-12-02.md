# Stage-A nuisance sensitivity pilot: hit resolution and target-map registration

**Date:** 2 December 2026  
**Input:** Stage-A artifact from [Actions run 46696091683](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46696091683)  
**Baseline template diagnostic:** 11/12 at 1 mm, using the three Stage-A seed groups

## Executive finding

The Stage-A map-template signature is not wholly insensitive to the provisional detector and alignment assumptions.

- Increasing effective single-hit Gaussian resolution from 3 μm to 5 μm reduced the exploratory held-out-seed score from 11/12 to 10/12.
- Increasing it to 7 μm reduced it to 9/12.
- A horizontal displacement of the held-out target response map by 0.4–0.5 mm reduced the score to 8/12 and 7/12 respectively; a 1.0 mm horizontal displacement reduced it to 4/12.
- A 0.5 mm vertical-only displacement retained 11/12, while 0.5 mm in both axes gave 8/12.

**This is a reduced-order stress test on the existing hit records, not a Geant4 re-transport of translated STL targets or a measured mechanical tolerance.** It isolates the effect of additional hit noise and spatial re-registration on the detector-only map template. The sample still contains only three seed groups and 12 held-out maps.

The outcome changes the Stage-B priorities: alignment and map-grid phase must be treated as explicit nuisance parameters, not assumed away.

## 1. Method

The baseline Stage-A hit files were reconstructed again using only the six tracker x/y hit positions.

### Hit-resolution stress test

The original Geant4 hit model applies 3 μm Gaussian smearing per x/y coordinate per plane. To represent larger total hit resolutions, independent additional Gaussian noise was added to each recorded hit coordinate with

[
sigma_{\rm add}=\sqrt{\sigma_{\rm total}^2-(3\,\mu\mathrm{m})^2}.
]

The resulting total per-coordinate smearing was 3, 5 or 7 μm. Training and held-out maps within each scenario used the same assumed resolution. This test does not include detector dead time, non-Gaussian residuals, correlated plane alignment errors, material budget changes or tracker inefficiency.

### Target-position stress test

For each held-out seed only, the reconstructed incident intercept coordinates x0/y0 of target tracks were shifted before spatial binning. The projected scattering angles were left unchanged; the empty-control map was not shifted. This translates the spatial response pattern relative to the fixed 1 mm beam-coordinate grid.

That is an intentionally limited registration perturbation. It does not change the actual electron path through the STL, material path length, scattering process, detector geometry or target edge interactions. A true translated-target Geant4 run is still required before making a physical tolerance claim.

The same 1 mm map features and seed-group-held-out template method from the Stage-A diagnostic were used. No new truth variables or Geant4 path diagnostics entered the features.

## 2. Results

### Effective hit resolution

| Effective hit resolution | Correct held-out maps | Accuracy | Main error |
|---|---:|---:|---|
| 3 μm baseline | 11/12 | 91.7% | Sheet-4 → network-8 |
| 5 μm | 10/12 | 83.3% | Two sheet-4 errors |
| 7 μm | 9/12 | 75.0% | Two sheet-4 → network-8 |

Network-4, network-8 and sheet-8 remained correctly assigned in all three held-out seeds in these resolution-only scans. Sheet-4 remained the limiting class.

### Horizontal target-map displacement

| Applied x displacement | Correct held-out maps | Accuracy |
|---:|---:|---:|
| 0.0 mm | 11/12 | 91.7% |
| 0.1 mm | 11/12 | 91.7% |
| 0.2 mm | 11/12 | 91.7% |
| 0.3 mm | 11/12 | 91.7% |
| 0.4 mm | 8/12 | 66.7% |
| 0.5 mm | 7/12 | 58.3% |
| 0.6 mm | 6/12 | 50.0% |
| 0.7 mm | 6/12 | 50.0% |
| 0.8 mm | 6/12 | 50.0% |
| 0.9 mm | 6/12 | 50.0% |
| 1.0 mm | 4/12 | 33.3% |

There was a separate 0.25 mm exploratory run at 9/12 (75%). The non-monotonic result between 0.25 and 0.3 mm is a warning that hard 1 mm spatial binning has grid-phase sensitivity, especially with finite per-cell statistics. Do not interpolate these values into a precise alignment tolerance.

### Vertical and combined displacement checks

| Applied displacement | Correct held-out maps | Accuracy |
|---|---:|---:|
| y = +0.5 mm | 11/12 | 91.7% |
| x = +0.5 mm, y = +0.5 mm | 8/12 | 66.7% |

The apparent x/y difference may reflect gyroid orientation, map-grid phase, finite-seed fluctuations or the simplified coordinate perturbation. It is not evidence of a universal physical directional asymmetry.

## 3. Interpretation

1. **Sheet-4 mm is still the weakest class.** Increasing hit noise mostly creates additional sheet-4 confusions, not broad collapse of all four classes.
2. **The 1 mm grid is an important part of the measurement model.** Spatial information is useful, but the sharp decline for some sub-millimetre x offsets means bin origin and sample registration can materially affect the template score.
3. **A single centered-template classifier is not yet an adequate experimental protocol.** Either the target must be aligned reproducibly to a measured coordinate system, or the analysis must estimate/scan a spatial registration nuisance in a predeclared, label-independent way.
4. **The resolution scan is a simple Gaussian-noise stress test.** It suggests the map signature degrades gradually between 3 and 7 μm, but does not validate the assumed tracker response or any DESY detector configuration.

## 4. Stage-B changes required

Before generating the final test-seed bank:

- Add x/y target-offset scans, including random offsets in both axes, not just a single fixed shift.
- Test grid-phase offsets or a continuous/kernel-smoothed map representation to reduce dependence on arbitrary 1 mm cell boundaries.
- Choose and freeze a registration method using training/validation seeds only. A possible approach is a bounded x/y template-registration fit, but it must not use target labels or final-test outcomes to choose the offset.
- Include 3, 5 and 7 μm hit-resolution scenarios, and add correlated plane alignment errors separately from independent hit noise.
- Include a true Geant4 translated-target run to distinguish pure map-coordinate displacement from real changes in which gyroid walls the electrons traverse.
- Record the mechanical/fiducial alignment concept and quantify the expected sample-position uncertainty before claiming experimental feasibility.

The Stage-A data do not justify a numerical mechanical alignment tolerance yet. A provisional aim of sub-0.2 mm positioning may be useful for holder design discussion, but it must be confirmed by the translated-geometry and grid-phase study.

## Decision

Stage A still supports a promising spatial-map hypothesis, but **registration is now a critical feasibility gate** alongside the weak sheet-4 mm class. Stage B must validate both classification and alignment robustness on entirely new seed groups. Do not claim that the 91.7% Stage-A result survives realistic alignment until that experiment is complete.
