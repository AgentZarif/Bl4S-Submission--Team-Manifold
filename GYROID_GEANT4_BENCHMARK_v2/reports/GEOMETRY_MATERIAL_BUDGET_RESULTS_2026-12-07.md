# Geometry-only gyroid material path budget — first common-ray result

**Run date:** 7 December 2026  
**GitHub Actions run:** [47850550912](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47850550912)  
**Artifact:** \`gyroid-geometry-material-path-budget\` (30-day retention; includes JSON maps, mesh audit, and per-ray NPZ)  
**Analysis commit:** \`f0346a7a82d6f09587b566a2297902771c68956e\`  
**Status:** Geometry-only ray analysis completed successfully; one 10,000-ray Monte Carlo ensemble.

## Executive result

A deterministic ensemble of 10,000 ELSA-like Gaussian incident rays was propagated through each of the four supplied CAD STLs. The *same* positions and slopes were used for every geometry. All four meshes returned finite, non-negative path lengths for every ray, with no odd-parity surface-intersection failures. The mesh audit and six new regression tests also passed.

The beam-weighted **mean** CAD path length was very similar across the four geometries: 7.656–7.711 mm, a max-to-min spread of 0.05445 mm (about 0.71% of the four-class mean). Pairwise common-ray mean differences all had approximate 95% Monte Carlo confidence intervals containing zero. This does not show a meaningful global mean-path separation in this one sampled beam ensemble.

However, the **zero-material-path fraction** differed substantially between network and sheet designs: approximately 11.95–13.85% for network structures versus 5.12–5.55% for sheet structures among all generated rays. The same pattern remains after the nominal unscattered six-plane tracker-acceptance cut. Thus the CAD path distributions differ in their spatial/intersection structure even though their beam-weighted mean path lengths are close.

This is a geometric finding, not a detector-classification result. A path through CAD void is not a directly observed label in the real telescope; the actual detector response must still be evaluated with Geant4 and detector-only features. The Stage-B validation failure remains in force and Stage-C independent validation has not been run.

## Beam and method

| Parameter | Value |
|---|---:|
| Incident rays | 10,000 |
| Seed | 202612801 |
| Beam profile | Gaussian |
| Source plane | z = −100 mm |
| Transverse widths at source | σx = 4 mm, σy = 2 mm |
| RMS divergences | 0.5 mrad (x), 0.2 mrad (y) |
| Target z range | −8 to +8 mm |
| Nominal tracker active area | 20 × 10 mm² |
| Nominal unscattered six-plane acceptance | 9,751 / 10,000 = 97.51% |

The Python generator reproduces the configured Gaussian phase-space distribution but uses NumPy's random generator, not Geant4's random stream. This is a common-random-number geometric comparison, not an event-by-event replay of a Geant4 sample.

Each ray was intersected with the shifted STL using VTK OBBTree. Coincident surface points were merged, and the lengths of alternating inside intervals were summed. Zero-length paths were retained. The accepted-ray subset requires the straight unscattered trajectory to lie within all six assumed active tracker planes; it is not a detector-efficiency model and does not include target scattering that could remove a track downstream.

## Path-length distributions

All generated rays:

| Geometry | Mean path (mm) | Median (mm) | q95 path (mm) | Mean path / provisional X0 | Zero-path fraction | Mean conditional on nonzero path (mm) |
|---|---:|---:|---:|---:|---:|
| Network, 4 mm | 7.67071 | 7.99707 | 16.00000 | 0.024319 | 11.95% | 8.71177 |
| Network, 8 mm | 7.71068 | 8.00000 | 16.00000 | 0.024446 | 13.85% | 8.95030 |
| Sheet, 4 mm | 7.67932 | 8.39868 | 10.49216 | 0.024346 | 5.12% | 8.09371 |
| Sheet, 8 mm | 7.65623 | 8.11753 | 10.22673 | 0.024273 | 5.55% | 8.10612 |

Nominal unscattered tracker-accepted rays:

| Geometry | Accepted mean path (mm) | Accepted median (mm) | Zero-path fraction |
|---|---:|---:|---:|
| Network, 4 mm | 7.77347 | 8.00000 | 10.85% |
| Network, 8 mm | 7.81440 | 8.00000 | 12.85% |
| Sheet, 4 mm | 7.77708 | 8.42359 | 3.90% |
| Sheet, 8 mm | 7.75264 | 8.14548 | 4.34% |

The radiation-length ratio uses the project's provisional Geant4 PLA repeat-unit X0 = 315.423 mm. It is included only as a geometry-to-material scale conversion, not a measured or approved physical material budget.

## Paired mean-path differences

The intervals below use the standard error of the paired per-ray difference and a normal 1.96×SE interval. Pairings use identical rays through both geometries. The zero-path percentage-point intervals likewise use the standard error of the per-ray paired difference in the zero/nonzero indicator. They quantify Monte Carlo sampling uncertainty for this one ray ensemble; they do not include geometry manufacturing uncertainty, beam-model uncertainty, material-density uncertainty, or detector/systematic uncertainty.

| Difference | Mean paired difference (mm) | Approx. 95% interval (mm) |
|---|---:|---:|
| Network 8 − Network 4 | +0.03997 | [−0.07206, +0.15199] |
| Sheet 4 − Network 4 | +0.00861 | [−0.07730, +0.09451] |
| Sheet 8 − Network 4 | −0.01448 | [−0.09925, +0.07029] |
| Sheet 4 − Network 8 | −0.03136 | [−0.11892, +0.05620] |
| Sheet 8 − Network 8 | −0.05445 | [−0.14145, +0.03255] |
| Sheet 8 − Sheet 4 | −0.02309 | [−0.06895, +0.02277] |

All six intervals include zero. Accordingly, the first beam-weighted mean-path result does not justify claiming that the four structures have distinct *global* material budgets under this beam.

## Zero-path contrast

Zero-path status is a geometric indicator for a straight incident ray. It shows whether that particular CAD line misses all solid material, not whether a real detector can label an individual electron as having crossed a void.

| Geometry pair | Difference in zero-path fraction (second − first) | Approx. 95% paired interval |
|---|---:|---:|
| Network 8 − Network 4 | +1.90 percentage points | [+1.15, +2.65] pp |
| Sheet 4 − Network 4 | −6.83 percentage points | [−7.34, −6.32] pp |
| Sheet 8 − Network 4 | −6.40 percentage points | [−6.94, −5.86] pp |
| Sheet 4 − Network 8 | −8.73 percentage points | [−9.31, −8.15] pp |
| Sheet 8 − Network 8 | −8.30 percentage points | [−8.87, −7.73] pp |
| Sheet 8 − Sheet 4 | +0.43 percentage points | [+0.21, +0.65] pp |

The large network/sheet contrast is not explained by the small difference in total CAD volume alone. It reflects how the solid and void regions are arranged along the sampled rays. That is a promising geometric feature to investigate, but it must not be substituted for the measured scattering observable.

## Architecture and pitch contrasts

The conventional 2×2 paired contrasts (averaged over the corresponding other factor) for all generated rays were:

| Geometric contrast | Mean contrast (mm) | SD across rays (mm) |
|---|---:|---:|
| Sheet − network architecture | −0.02292 | 3.13971 |
| 8 mm − 4 mm pitch | +0.00844 | 3.07784 |
| Architecture × pitch interaction | −0.06305 | 6.19611 |

For nominal tracker-accepted rays, the corresponding means were −0.02907 mm, +0.00825 mm and −0.06536 mm. The near-zero means alongside large ray-to-ray spreads show why a single global path-length number is not an adequate description of the geometry.

The 16×16 entrance-position maps were generated and saved in the workflow JSON artifact. On the 110 cells meeting the 20-ray minimum in every geometry, the simple unweighted map correlations were near zero for all pairs (approximately −0.016 to +0.105). This map-correlation diagnostic is exploratory: it is a CAD path map, not a scattering map, and does not establish detector-level identifiability.

## Geometry volume context

The previous mesh audit gives CAD solid fractions of 49.9399%, 49.9422%, 50.3133% and 50.0190% for network-4, network-8, sheet-4 and sheet-8 respectively. Sheet-4 is 0.693% above the mean of the other three solid volumes. For uniform normal incidence over the full 16×16 mm² projected square, the volume identity gives mean chord lengths V/A of 7.99038, 7.99076, 8.05013 and 8.00304 mm respectively. Those uniform-beam identities are not the ELSA-Gaussian beam-weighted means reported above.

## Decision and next steps

1. **Do not modify the STL geometries yet.** The sampled beam-weighted mean path lengths are already close, while the path distribution and zero-path fraction carry clear geometric differences. Redesigning based only on the 0.693% total-volume mismatch risks changing the architecture signal without evidence that it is the main confound.
2. **Keep all path-length maps out of the classifier.** They are CAD-derived truth diagnostics. Continue to evaluate only reconstructed detector hit/scattering features.
3. **Next analysis:** compare the detector-only spatial scattering maps with these geometry-only path maps as explanatory context, without using path truth for model fitting or prediction. In particular, inspect whether the network/sheet path-distribution contrast survives into measured detector-only distributions.
4. **Robustness follow-up:** repeat the geometry-only ray calculation with at least one independent seed and controlled beam offsets/widths before treating the exact percentages as stable. The current uncertainty intervals are conditional on a single 10,000-ray ensemble.
5. **Physical samples:** if coupons are made, measure each as-built mass and dimensions and calculate its density/areal budget. The CAD-derived values do not establish real coupon material matching.
6. **Transport and validation:** Geant4 is still required for the actual scattering response. The Stage-B four-class recall gate remains failed, and the sealed final-test seeds and Stage-C validation remain untouched.

## Reproduction and files

The code and test suite are in:
- \`analysis/geometry_material_budget.py\`
- \`tests/test_geometry_material_budget.py\`
- \`reports/GEOMETRY_MATERIAL_BUDGET_ANALYSIS_NOTE_2026-12-07.md\`
- \`.github/workflows/gyroid-material-path-budget.yml\`

The successful Actions artifact contains:
- \`material_budget.json\` — full summaries and spatial maps;
- \`mesh_audit.json\` — independent STL mesh audit output;
- \`ray_data.npz\` — sampled ray coordinates, slopes, acceptance mask and all four per-ray path arrays.

The first workflow attempt failed at input parsing because push events do not supply workflow-dispatch inputs; no ray calculations were run in that attempt. The fallback defaults were fixed. The successful second run passed tests, mesh audit, all four ray-traces and artifact upload.
