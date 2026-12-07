# Gyroid CAD path-budget sensitivity to ±0.5 mm target alignment offsets

**Date:** 7 December 2026  
**Workflow:** [GitHub Actions run 47853333378](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47853333378)  
**Artifact:** \`gyroid-geometry-alignment-offset-budget\`, artifact ID \`16075531315\`  
**Reference:** centred 10,000-ray sample, seed \`202612802\`, [run 47851852757](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47851852757)  
**Status:** Four offset scenarios completed successfully; seven geometry-analysis regression tests and source STL audit passed.

## Question

Does a modest translation of the target relative to a fixed beam materially erase the CAD-derived network-versus-sheet path-distribution contrast?

This is a geometry-only alignment sensitivity test. It does not model detector misregistration, target scattering, track losses, or reconstruction errors.

## Method

The same 10,000 ELSA-like Gaussian incident rays (seed 202612802) were reused for the centred reference and all four translated cases. The four supplied meshes were each translated relative to the fixed beam and tracker by:
- x = −0.5 mm, y = 0;
- x = +0.5 mm, y = 0;
- x = 0, y = −0.5 mm;
- x = 0, y = +0.5 mm.

The beam profile and slopes, target depth, and tracker geometry were otherwise unchanged. The nominal unscattered six-plane tracker acceptance therefore remained 9,718/10,000 = 97.18% for all scenarios. A ray's path length was recomputed against the translated STL, with zero-material trajectories retained.

## Per-geometry results

Each cell gives **mean path length in mm / zero-path fraction**. Fractions are based on all 10,000 generated rays.

| Target offset | Network 4 mm | Network 8 mm | Sheet 4 mm | Sheet 8 mm |
|---|---:|---:|---:|---:|
| Centred reference | 7.59662 / 11.67% | 7.73382 / 13.43% | 7.70935 / 4.80% | 7.69316 / 5.01% |
| x = −0.5 mm | 7.62574 / 12.06% | 7.69058 / 13.70% | 7.71122 / 4.98% | 7.68761 / 5.26% |
| x = +0.5 mm | 7.55009 / 12.29% | 7.70339 / 14.10% | 7.65720 / 5.17% | 7.63456 / 5.65% |
| y = −0.5 mm | 7.64642 / 11.24% | 7.71672 / 13.41% | 7.77245 / 4.64% | 7.69684 / 5.12% |
| y = +0.5 mm | 7.55864 / 12.23% | 7.72388 / 13.53% | 7.68870 / 4.84% | 7.65557 / 5.14% |

Relative to the centred case, individual mean path-length shifts stayed within approximately ±0.063 mm. Per-geometry zero-path shifts stayed within ±0.67 percentage points. The geometry-relative spatial maps and per-ray arrays are retained in the workflow artifact.

## Network-versus-sheet zero-path separation

For each ray, define the network-family zero indicator as the average of the network-4 and network-8 zero indicators, and the sheet-family indicator analogously. The family contrast is network minus sheet, paired on the same incident ray.

| Target offset | Network family zero fraction | Sheet family zero fraction | Network − sheet | Approx. 95% paired MC interval |
|---|---:|---:|---:|---:|
| x = −0.5 mm | 12.88% | 5.12% | 7.76 pp | [7.36, 8.16] pp |
| x = +0.5 mm | 13.19% | 5.41% | 7.79 pp | [7.39, 8.18] pp |
| y = −0.5 mm | 12.32% | 4.88% | 7.45 pp | [7.06, 7.83] pp |
| y = +0.5 mm | 12.88% | 4.99% | 7.89 pp | [7.49, 8.29] pp |

For the nominal unscattered six-plane-accepted subset, the network-minus-sheet zero-path gaps were 7.93, 7.96, 7.60 and 8.05 percentage points for the four offsets respectively. Their paired approximate 95% Monte Carlo intervals all remained well above zero:
- x = −0.5 mm: [7.52, 8.33] pp;
- x = +0.5 mm: [7.56, 8.37] pp;
- y = −0.5 mm: [7.21, 8.00] pp;
- y = +0.5 mm: [7.65, 8.46] pp.

The intervals quantify finite ray-sampling uncertainty conditional on this one beam sample and the simplified straight-ray model. They do not include beam-model, fabrication, material, or detector systematics.

## Interpretation

The network-versus-sheet CAD path-distribution contrast survives all four ±0.5 mm target translations. Its size varies by less than half a percentage point across the four translated cases. The family-level contrast is therefore not an artefact of the exact centred target placement in this simple geometry model.

This does **not** establish that a real detector can identify individual zero-material trajectories. Zero-path fraction is latent CAD geometry truth, not a measured per-track feature. The actual observable remains the upstream/downstream scattering response. The Stage-B detector-only four-class acceptance gate remains failed, and the sealed final test remains untouched.

## Decision

- Keep all four STLs unchanged.
- Retain the zero-path and chord-length distribution contrast as a geometric explanation to investigate.
- Do not feed path lengths, zero-path labels, or CAD maps to the classifier.
- Continue with hit-only detector observables, Geant4 transport, and facility/material feasibility checks before making experimental claims.

## Reproduction

The updated analysis supports \`--target-offset-x-mm\` and \`--target-offset-y-mm\`. The workflow runs all four offset scenarios with one identical seed and beam sample. The full artifact contains a JSON report and per-ray NPZ arrays for each translated geometry set.

Analysis source: \`analysis/geometry_material_budget.py\`  
Workflow: \`.github/workflows/gyroid-material-path-budget.yml\`  
Regression tests: \`tests/test_geometry_material_budget.py\`
