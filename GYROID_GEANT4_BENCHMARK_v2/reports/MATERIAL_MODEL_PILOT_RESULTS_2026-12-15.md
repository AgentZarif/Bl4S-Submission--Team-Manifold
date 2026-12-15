# Five-block Geant4 material-model comparison — 15 December 2026

**Status:** completed simulation pilot; not physical or facility validation.  
**Authoritative Actions run:** [49468162946](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49468162946)  
**Code revision:** `9a2b99ebc2cdf25f1bb689b2bc67d10c27a95e50`  
**Artifact:** `alsi10mg-gyroid-five-block-material-pilot`, ID `16852562203`, 113,099,497 bytes  
**Artifact SHA-256:** `9c620b62db2c727204c4e2c166a8cc5e9397dcba307091c2bc45240206123bf2`

## 1. What was run

A Geant4 11.4.3 electromagnetic Option 4 campaign compared two target material surrogates:

- `alsi10mg`: nominal 90.0 wt% Al, 9.7 wt% Si, 0.3 wt% Mg, density 2.67 g/cm³.
- `alumina`: effective porous Al₂O₃ wall approximation, density 3.04 g/cm³.

The same five independent RNG seed groups were used for both material models:

`202612520, 202612521, 202612522, 202612523, 202612524`.

Each seed block contained one empty-reference run and four target runs (network4, network8, sheet4, sheet8). This gives 25 runs per material and 50 Geant4 runs total. Each acquisition requested 12,000 primary electrons at 3.2 GeV/c with the ELSA-style Gaussian-beam parameterization and six provisional tracker planes. The fixed hit-analysis window was 16 × 8 mm².

All 50 run metadata files and all 50 hit CSV files were archived and SHA-256 hashed. The acceptance check found at least 10,000 complete six-plane tracks in the window in every run. The full workflow passed: mesh audit, 101 regression tests, Geant4 build, 50-run transport, hit-only evaluator, campaign completeness and artifact upload.

## 2. Primary observable and analysis

The evaluator reads only `event`, `plane`, `x_mm`, and `y_mm` from tracker hit files. It does not use Geant4 truth angles, target identity as a feature, or the `target_path_mm` truth diagnostic.

For each run, incoming and outgoing slopes are reconstructed from the three upstream and three downstream planes. The main response statistic is the whole-window projected central-68% half-width:

`W68 = [Q84(Δθ) − Q16(Δθ)] / 2`.

The reported specimen response is the target-run width minus the matched empty-reference width from the same seed group. The architecture contrast is the factorial average:

`0.5 × [(sheet4 + sheet8) − (network4 + network8)]`.

The pitch contrast and architecture×pitch interaction are secondary. The independent seed group—not the individual track—is the uncertainty unit. Intervals below are two-sided 95% Student-t intervals across five seed blocks (4 degrees of freedom).

## 3. Results

### AlSi10Mg nominal surrogate

Geant4 reported density 2.67 g/cm³ and radiation length 89.074 mm.

| Contrast | Projection | Mean (mrad) | 95% t interval (mrad) |
|---|---:|---:|---:|
| Sheet − network architecture | x | +0.05917 | [+0.03298, +0.08537] |
| Sheet − network architecture | y | +0.04953 | [+0.03808, +0.06098] |
| 4 mm − 8 mm pitch | x | −0.00042 | [−0.02740, +0.02657] |
| 4 mm − 8 mm pitch | y | +0.00419 | [−0.01337, +0.02176] |
| Architecture×pitch interaction | x | +0.00664 | [−0.03012, +0.04341] |
| Architecture×pitch interaction | y | −0.00072 | [−0.02674, +0.02530] |

### Effective porous alumina surrogate

Geant4 reported density 3.04 g/cm³ and radiation length 91.9075 mm.

| Contrast | Projection | Mean (mrad) | 95% t interval (mrad) |
|---|---:|---:|---:|
| Sheet − network architecture | x | +0.04047 | [+0.01612, +0.06483] |
| Sheet − network architecture | y | +0.05659 | [+0.03440, +0.07877] |
| 4 mm − 8 mm pitch | x | −0.00679 | [−0.02364, +0.01006] |
| 4 mm − 8 mm pitch | y | −0.00692 | [−0.02534, +0.01150] |
| Architecture×pitch interaction | x | +0.00372 | [−0.02534, +0.03278] |
| Architecture×pitch interaction | y | +0.00648 | [−0.01223, +0.02520] |

### Paired difference between material models

Paired estimates use the same RNG seed groups; sign convention is alumina minus AlSi10Mg.

| Paired factor-contrast difference | Projection | Mean (mrad) | 95% t interval (mrad) |
|---|---:|---:|---:|
| Architecture contrast difference | x | −0.01870 | [−0.03898, +0.00159] |
| Architecture contrast difference | y | +0.00706 | [−0.02152, +0.03564] |
| Pitch contrast difference | x | −0.00638 | [−0.04589, +0.03314] |
| Pitch contrast difference | y | −0.01111 | [−0.02865, +0.00643] |
| Interaction difference | x | −0.00292 | [−0.02084, +0.01500] |
| Interaction difference | y | +0.00720 | [−0.03084, +0.04524] |

## 4. Interpretation

Within this Geant4 setup, the sheet-labelled finite specimens show a larger matched-empty-reference central-68% angular width than the network-labelled specimens in both projections and for both nominal material models. The sign is stable across all five seed blocks in each material run. The 4 mm-versus-8 mm pitch contrast and the architecture×pitch interaction are not resolved from zero by these five-block simulations.

The paired material-model differences also have intervals spanning zero. This does **not** prove that the experiment is insensitive to material choice; it says this small seeded comparison does not resolve a material-model change in the factorial contrast. No claim is made about supplier-certified AlSi10Mg, real manufacturing variation, measured surface condition, print defects, facility systematics or a physical beamline.

The architecture contrast is a finite-specimen response contrast, not a pure causal topology effect. The four CAD solid fractions are not exactly matched, and the 2×2 design cannot separately identify architecture, pitch, their interaction and an additional solid-fraction covariate.

## 5. Limits and next steps

1. Replace the nominal AlSi10Mg surrogate with supplier-certified chemistry and measured as-built density if an actual alloy/process is approved.
2. Obtain written facility approval of the exact material and complete manufacturing/residue declaration. No physical specimens have been purchased or manufactured.
3. Confirm beam phase space, telescope plane geometry, active area, alignment, trigger/readout, usable clean-track rate and sample station with the assigned host.
4. Add detector efficiency, dead regions, alignment, readout acceptance and other calibrated nuisance effects when those data are supplied.
5. Rerun with the confirmed facility configuration before making quantitative experimental predictions.
6. Preserve the failed Stage-B four-class result: it remains a failed classifier gate, and this material pilot does not repair or supersede it.

This campaign is a reproducible **simulation pilot**, not a completed experiment, a material qualification or proof of fatigue performance.

