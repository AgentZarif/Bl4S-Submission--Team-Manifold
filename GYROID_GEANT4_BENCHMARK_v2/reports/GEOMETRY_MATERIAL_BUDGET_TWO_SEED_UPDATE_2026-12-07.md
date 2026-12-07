# Two-seed update: geometry-only gyroid material path budget

**Date:** 7 December 2026  
**Purpose:** Check whether the first common-ray geometric pattern survives an independent beam sample.  
**Successful runs:** [Seed 202612801 — Actions 47850550912](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47850550912); [Seed 202612802 — Actions 47851852757](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47851852757).  
**Status:** Two independent 10,000-ray Monte Carlo samples completed successfully. This is a robustness check of the CAD path calculation, not detector-level validation.

## Result that persists across seeds

The network/sheet difference in zero-material-path fraction is stable across the two independent beam samples.

| Geometry | Seed 202612801 | Seed 202612802 | Pooled 20,000 rays |
|---|---:|---:|---:|
| Network, 4 mm | 11.95% | 11.67% | 11.81% |
| Network, 8 mm | 13.85% | 13.43% | 13.64% |
| Sheet, 4 mm | 5.12% | 4.80% | 4.96% |
| Sheet, 8 mm | 5.55% | 5.01% | 5.28% |

The architecture separation remains after the nominal unscattered six-plane tracker-acceptance selection:

| Geometry | Seed 202612801 accepted | Seed 202612802 accepted | Pooled accepted rays |
|---|---:|---:|---:|
| Network, 4 mm | 10.85% | 10.40% | 10.63% |
| Network, 8 mm | 12.85% | 12.28% | 12.56% |
| Sheet, 4 mm | 3.90% | 3.41% | 3.65% |
| Sheet, 8 mm | 4.34% | 3.62% | 3.98% |

The pooled accepted sample contains 19,469 of 20,000 trajectories (97.345%). This selection is still an unscattered straight-line tracker-acceptance proxy, not an actual post-target detector-efficiency calculation.

## Pooled path-length summaries

The two 10,000-ray arrays were concatenated (the same seed-specific rays remain paired across all four geometries).

| Geometry | Mean path (mm) | Mean nonzero path (mm) | q95 path (mm) | Zero-path fraction |
|---|---:|---:|---:|---:|
| Network, 4 mm | 7.63367 | 8.65593 | 16.00000 | 11.81% |
| Network, 8 mm | 7.72225 | 8.94193 | 16.00000 | 13.64% |
| Sheet, 4 mm | 7.69434 | 8.09589 | 10.49014 | 4.96% |
| Sheet, 8 mm | 7.67470 | 8.10251 | 10.21417 | 5.28% |

The global means remain close (range 7.6337–7.7223 mm; 1.16% max-to-min relative to the four-class mean), while the tails and zero-path fractions remain structurally different. The network classes have a q95 at the full 16 mm target depth; the sheet classes have q95 near 10.2–10.5 mm. This is consistent with the sheet structures producing more frequent but shorter nonzero intersections, while the network structures have more all-void trajectories and a heavier long-chord tail.

The mean t/X0 conversion remains conditional on the provisional PLA repeat-unit estimate X0 = 315.423 mm. It is not a measured physical coupon budget.

## Pooled paired contrasts

The table reports the second geometry minus the first, using per-ray paired differences over the 20,000 common rays. Intervals are normal 1.96×SE Monte Carlo intervals. They quantify finite ray-sampling uncertainty for these two beam samples, not manufacturing, alignment, beam-model or detector systematic uncertainty.

| Difference | Mean paired difference (mm) | Approx. 95% interval (mm) |
|---|---:|---:|
| Network 8 − Network 4 | +0.08859 | [+0.00940, +0.16778] |
| Sheet 4 − Network 4 | +0.06067 | [−0.00010, +0.12144] |
| Sheet 8 − Network 4 | +0.04103 | [−0.01882, +0.10089] |
| Sheet 4 − Network 8 | −0.02792 | [−0.09016, +0.03433] |
| Sheet 8 − Network 8 | −0.04756 | [−0.10898, +0.01387] |
| Sheet 8 − Sheet 4 | −0.01964 | [−0.05200, +0.01272] |

The 2×2 paired mean contrasts across all rays are:
- architecture effect (sheet − network): +0.00656 mm; approximate 95% interval [−0.0370, +0.0502] mm;
- pitch effect (8 mm − 4 mm): +0.03447 mm; approximate 95% interval [−0.0083, +0.0772] mm;
- architecture × pitch interaction: −0.10823 mm; approximate 95% interval [−0.1938, −0.0226] mm.

The mean architecture and pitch main effects are small. The interaction suggests the pitch shift changes the global mean chord length differently in the network and sheet families, but its absolute scale is still small relative to the approximately 7.7 mm average chord. Do not translate this CAD interaction directly into a scattering-classification claim.

## Pooled zero-path paired contrasts

The difference is second geometry minus first. The paired percentage-point intervals use the per-ray difference of the zero/nonzero indicator.

| Difference | Zero-path fraction difference | Approx. 95% interval |
|---|---:|---:|
| Network 8 − Network 4 | +1.830 pp | [+1.301, +2.359] pp |
| Sheet 4 − Network 4 | −6.850 pp | [−7.211, −6.489] pp |
| Sheet 8 − Network 4 | −6.530 pp | [−6.914, −6.146] pp |
| Sheet 4 − Network 8 | −8.680 pp | [−9.089, −8.271] pp |
| Sheet 8 − Network 8 | −8.360 pp | [−8.763, −7.957] pp |
| Sheet 8 − Sheet 4 | +0.320 pp | [+0.165, +0.475] pp |

The main network-versus-sheet zero-path difference is therefore not an artifact of the first beam seed. Both seeds show the same ordering and similar magnitude.

## Interpretation

1. The first important pattern is confirmed: network and sheet architectures have very different CAD ray-intersection distributions despite similar beam-weighted mean path lengths.
2. The mean path statistics are less stable than the zero-path fractions and long-tail quantiles. A small pitch-dependent mean-path effect is visible after pooling, but global path means alone are not a useful architecture descriptor.
3. The zero-path fraction and chord-length distribution are latent geometric quantities. The detector does not provide a direct per-electron “void-hit” label; only the scattering response is observable.
4. These results do not overturn the Stage-B detector-only validation failure. They identify a candidate geometric explanation for why global summary statistics can miss class structure, but detector-only Geant4 maps and independent validation must establish whether the information survives transport and measurement.
5. No CAD mesh has been altered. Keep the STLs unchanged until further detector-only/transport evidence indicates that a redesign is necessary.

## Next steps

- Add a controlled common target-offset option to the geometry-only script (for example, ±0.5 mm) to assess how the path maps and zero-path fractions shift under alignment errors. Treat this as geometry-only sensitivity, not detector registration performance.
- Compare the path-map structure to the existing detector-only Geant4 scattering maps as explanatory analysis only; do not let path truth enter classifier features or training.
- Before final experimental claims, use physical coupon mass/dimensions and material data to control as-built areal density.
- Keep the Stage-B final-test seed groups sealed and do not launch Stage-C fresh validation without explicit approval.

## Artifacts and code

- Analysis script: \`analysis/geometry_material_budget.py\`
- Regression tests: \`tests/test_geometry_material_budget.py\`
- Method note: [GEOMETRY_MATERIAL_BUDGET_ANALYSIS_NOTE_2026-12-07.md](./GEOMETRY_MATERIAL_BUDGET_ANALYSIS_NOTE_2026-12-07.md)
- First run artifact: [Actions 47850550912](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47850550912)
- Second run artifact: [Actions 47851852757](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47851852757)
