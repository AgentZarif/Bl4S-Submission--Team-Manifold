# CAD solid-fraction confounding audit for the gyroid 2×2 experiment

**Date:** 13 December 2026  
**Evidence layer:** supplied CAD/STL geometry and idealized density calculation  
**Source:** Stage-B machine-readable summary, generated from the four supplied finite STL geometries  
**Purpose:** determine whether the proposed network/sheet and pitch contrasts can be interpreted as isolated architectural effects.

## Main finding

The four supplied CAD samples are **not exactly solid-fraction matched**. Their nominal 2×2 design contains a solid-fraction difference associated with architecture and a larger pitch imbalance within the sheet family.

| Geometry | CAD solid fraction | Idealized mass for 16 mm cube at 1.24 g/cm³ |
|---|---:|---:|
| Network 4 mm | 0.499399 | 2.53647 g |
| Network 8 mm | 0.499422 | 2.53659 g |
| Sheet 4 mm | 0.503133 | 2.55543 g |
| Sheet 8 mm | 0.500190 | 2.54049 g |

The mass values are geometric estimates under an assumed homogeneous PLA density. They are **not physical coupon masses**, and do not include print porosity, wall-thickness error, extrusion variation, additives, supports, coatings or actual material density.

## Factorial decomposition of solid fraction

The mean solid fraction by architecture is:

- Network: 0.4994106
- Sheet: 0.5016618
- Sheet-minus-network difference: +0.0022512 absolute, or **+0.4508% relative** to the network mean.

The architecture difference is not the same at the two nominal pitches:

- At 4 mm: sheet is +0.7478% relative to network.
- At 8 mm: sheet is +0.1538% relative to network.

The 4 mm versus 8 mm pitch difference is also not consistent across the architecture families:

- Network 4 mm is 0.0047% lower in solid fraction than network 8 mm.
- Sheet 4 mm is 0.5884% higher in solid fraction than sheet 8 mm.

The CAD solid-fraction architecture-by-pitch interaction,
`(sheet4 − sheet8) − (network4 − network8)`,
is +0.0029665 absolute fraction.

Thus the 2×2 geometry design has a material-volume imbalance in the same factors being interpreted as architecture and pitch effects.

## Why this matters statistically

The four design cells provide four geometry means. A full 2×2 factorial model already uses those four cell means to estimate the intercept, architecture main effect, pitch main effect and architecture×pitch interaction. There is no independent design-cell degree of freedom left to add CAD solid fraction as a separate covariate and distinguish it from those factorial effects.

Repeated beam runs on the same four coupons improve measurement precision and quantify run-to-run repeatability. They do **not** create new independent geometry designs and cannot by themselves separate the effect of topology/architecture from solid-fraction differences between the four CAD specimens.

The defensible interpretation of the current sample set is therefore:

> a comparison of the detector response of these four specific finite gyroid designs, where architecture, pitch and their CAD material-volume differences are all part of the specimen definition.

Do not claim that a measured difference isolates a pure topology or architecture effect unless the material-budget confound is separately controlled.

## Is the mass imbalance large enough to explain the simulated scattering contrast?

A rough homogeneous-slab scale check uses the leading dependence of the multiple-scattering RMS angle on material thickness, `θ₀ ∝ √(x/X₀)`. Ignoring the logarithmic correction and assuming the same uniform material path, a +0.4508% thickness difference would imply only about a +0.225% RMS-angle change.

The training-bank matched-reference central-68 width contrast is about +0.0263 mrad in x and +0.0295 mrad in y, approximately 6–7% of the network matched-reference width contrast. This simple homogeneous-slab scale estimate is therefore much smaller than the simulated observed contrast.

**That does not remove the confound.** The gyroid samples are not homogeneous slabs: their solid fraction changes the spatial distribution of material and the fraction of rays that pass through void. The Geant4 truth-path audit finds strong differences in zero-path fractions and path distributions. Also, the matched target-minus-empty width contrast is not a deconvolved sample-only scattering width, so the slab ratio is only a rough scale check, not a correction or prediction.

The correct conclusion is that total mean solid fraction alone does not appear sufficient to explain the whole simulated contrast, but the current four designs still do not identify a mass-independent causal architecture effect.

## Required action before the proposal claims a material-matched architecture test

1. **Measure the actual four coupons.** Record mass, external dimensions, filament product/grade, density data, print orientation and print settings, supports, adhesives and coatings. Report instrument precision and estimate areal-density uncertainty.
2. **Use accurate sample language.** Until physical masses are known, describe them as four supplied CAD-defined gyroid designs, not as experimentally mass-matched samples.
3. **If the goal is a causal architecture comparison, redesign/match the CAD material fraction.** Adjust sheet/network wall thicknesses or otherwise construct geometries whose solid fraction and outer dimensions are matched within a stated tolerance. Re-audit their meshes and rerun the required transport validation before using them.
4. **If only the existing four samples can be used, narrow the claim.** Treat the primary endpoint as a measured response contrast among these four specific designs. Present mass/solid-fraction imbalance as a known confound, not as an independently controlled nuisance covariate.
5. **Do not fit an extra mass correction to these four design means and claim it separates effects.** With only four cells, a saturated 2×2 factorial and an additional solid-fraction covariate are not independently identifiable.

If time and available material allow, multiple independently printed specimens per design would also help estimate manufacturing variability. Multiple runs on one specimen are not a substitute.

## Proposal-framing consequence

The current candidate question should be stated as a **finite-specimen observability study** rather than a pure topology-causality test:

- Can the telescope detect a reproducible difference between the network and sheet specimens in this defined four-sample library?
- Is the 4 mm versus 8 mm pitch contrast distinguishable beyond run-to-run uncertainty?
- How much of the observed response could be attributed to measured specimen mass/areal density, and what remains consistent with spatial architecture effects?

The result can still be scientifically useful if the response difference is measurable but cannot be attributed uniquely to architecture with the available samples.

## Reproducible source

- Machine-readable source: [Stage-B fit/validation summary](./STAGEB_FIT_VALIDATION_SUMMARY_2026-12-03.json)
- Original Stage-B run: [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636)
- Artifact ZIP SHA-256: `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`

This is a technical confounding audit, not proposal prose or a physical mass measurement.
