# Detector-only scattering maps versus independent CAD path maps

**Date:** 7 December 2026  
**Detector simulation:** 3.2 GeV/c ELSA-like Gaussian Geant4 pilot, [Actions run 46903378452](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46903378452)  
**CAD maps:** two independent 10,000-ray geometry-only samples, seeds 202612801 and 202612802  
**Analysis source:** \`postprocessing/compare_detector_scattering_path_maps.py\`  
**Status:** Exploratory post-hoc map correlation; not classification validation.

## Question

Do local CAD material-path variations have a spatial counterpart in the simulated detector-only multiple-scattering response?

This analysis compares separately generated data:
- Geant4 target/empty hit CSVs at 3.2 GeV/c using the ELSA-like Gaussian profile and the configured six-plane tracker;
- independent straight-ray CAD path arrays generated with the same nominal beam profile, but separate random seeds.

The calculation does not use CAD path information to reconstruct tracks, build the detector observables, or train a classifier. The path map is added only after the hit-only maps exist, for descriptive correlation.

## Input datasets

### Detector-only Geant4 pilot

The source is the 3.2 GeV/c pilot artifact from Actions run 46903378452. It contains four target classes and empty-target data for three seed groups:
- 202612211
- 202612212
- 202612213

Each run uses the configured ELSA-like Gaussian phase space and six tracker planes at z = −75, −50, −25, +25, +50 and +75 mm. This is a Geant4 simulation, not a measurement at ELSA.

### Independent CAD ray maps

The path maps combine two separate 10,000-ray common-random-number geometry analyses:
- seed 202612801, Actions run 47850550912;
- seed 202612802, Actions run 47851852757.

For each ray, the position at target entrance z = −8 mm is extrapolated to z = 0 using its incident slope. The CAD mean path length is then averaged in 1 mm cells over the 16 × 8 mm analysis window. Cells require at least 20 CAD rays. The 20,000-ray CAD sample is independent of the Geant4 pilot seed groups.

## Hit-only reconstruction and map construction

The reconstruction uses only the CSV fields:
- \`event\`
- \`plane\`
- \`x_mm\`
- \`y_mm\`

Although the original Geant4 CSV files also contain diagnostic columns such as \`target_path_mm\` and \`truth_*\`, the analysis script never accesses those fields. It fits upstream and downstream straight-line slopes independently using the three tracker planes on each side and forms:

\[
\Delta\theta_x=(\theta_{x,\mathrm{down}}-\theta_{x,\mathrm{up}}),\qquad
\Delta\theta_y=(\theta_{y,\mathrm{down}}-\theta_{y,\mathrm{up}}).
\]

Angles are expressed in mrad. The upstream fitted line is extrapolated to z = 0 to assign a track to the same target-relative spatial cell used by the CAD map.

For each seed and each geometry, the script constructs 16 × 8 maps of:
- central 68% half-width of \(\Delta\theta_x\);
- central 68% half-width of \(\Delta\theta_y\);
- median radial deflection \(\sqrt{\Delta\theta_x^2+\Delta\theta_y^2}\).

Only cells with at least five target tracks and five empty-run tracks are used. The detector feature compared with CAD is the descriptive raw target-minus-empty difference of each cell metric, matching the feature convention used by the existing Stage-A rectangular-window analysis. Across the three seed maps, values are averaged cell-by-cell where at least two seed groups provide valid measurements.

Pearson and Spearman correlations are calculated across valid spatial cells. Spatial cells are not independent samples, so no cell-wise significance tests or naive p-values are reported.

## Results

### Pooled seed-average target-minus-empty map correlations

The table gives Pearson \(r\) / Spearman \(\rho\) between the detector-only cell metric and the independent CAD mean-path map. Values use 127–128 valid cells, depending on geometry and metric.

| Geometry | Central 68% width \(\Delta\theta_x\) | Central 68% width \(\Delta\theta_y\) | Median radial deflection |
|---|---:|---:|---:|
| Network, 4 mm | 0.851 / 0.716 | 0.875 / 0.759 | 0.835 / 0.682 |
| Network, 8 mm | 0.854 / 0.822 | 0.846 / 0.798 | 0.808 / 0.789 |
| Sheet, 4 mm | 0.127 / 0.040 | 0.020 / 0.077 | −0.314 / −0.112 |
| Sheet, 8 mm | 0.402 / 0.556 | 0.430 / 0.503 | 0.367 / 0.527 |

### Seed-by-seed stability

For the primary central-68 width observables, the Pearson correlations were:

| Geometry | \(\Delta\theta_x\), three seeds | \(\Delta\theta_y\), three seeds |
|---|---:|---:|
| Network, 4 mm | 0.764, 0.736, 0.714 | 0.774, 0.808, 0.761 |
| Network, 8 mm | 0.806, 0.771, 0.797 | 0.800, 0.759, 0.734 |
| Sheet, 4 mm | −0.048, 0.133, 0.137 | 0.037, 0.127, −0.081 |
| Sheet, 8 mm | 0.278, 0.232, 0.358 | 0.351, 0.377, 0.108 |

The qualitative ordering is consistent across the three detector seed groups: strong positive cellwise correspondence for both network geometries, a weaker but positive correspondence for sheet-8 mm, and little correspondence for sheet-4 mm.

## Interpretation

The most defensible interpretation is that **local CAD path variations are reflected in the simulated local scattering-width maps for the network structures**, and to a lesser extent for sheet-8 mm. The sheet-4 mm map has little cellwise correlation with the corresponding CAD mean-path map under this beam and tracker configuration.

This is compatible with the earlier geometry-only result: network and sheet structures can have similar global beam-weighted mean path lengths while having different spatial distributions of material and void. A single global RMS or mean path is therefore an incomplete geometric description.

This is not evidence that the four classes can already be reliably classified. The correlations are descriptive map-to-map associations, not a classifier metric, and do not establish that a physical beamline measurement will retain the same information. The sheet-4 mm result also prevents a blanket claim that every architecture's local path map maps uniformly into a detector scattering-width map.

## Limitations

1. **Simulation only.** The detector data are from Geant4 with an idealized detector configuration, 3 µm hit smearing, and the stated ELSA-like Gaussian beam. They are not real ELSA beamline measurements.
2. **Spatial dependence.** Adjacent 1 mm cells are spatially correlated. Pearson/Spearman values are descriptive; no independent-cell assumption or naive p-value is used.
3. **Limited nuisance coverage.** This comparison uses one nominal beam profile, target centring, energy, detector geometry and reconstruction. The separate ±0.5 mm CAD offset study tests path geometry only; it does not propagate misalignment through the detector simulation.
4. **Different Monte Carlo ensembles.** CAD rays and Geant4 pilot events use independent random seeds. This is intentional for a separate post-hoc comparison but contributes sampling uncertainty.
5. **No causal decomposition.** Local path length is not the only determinant of a detector response. Multiple scattering, energy loss, track acceptance, finite detector resolution and correlations along the particle path all contribute.
6. **No classifier update.** Neither CAD path arrays nor the cellwise correlations were used as classifier inputs or to tune the Stage-C candidate.

## Gate status and decision

The previous Stage-B independent four-class validation gate remains **failed** (10/12 overall; sheet-4 mm recall 1/3). The sealed Stage-B final-test seeds remain untouched and Stage-C independent validation has not been launched.

The result is useful as physical interpretation and proposal motivation, but not as evidence of successful classification. Keep all CAD truth/path quantities outside the classifier. Continue validating with hit-only observables, independent seed groups, and a realistic transport/acceptance model.

## Reproduction

The report's calculation is implemented in:
\`postprocessing/compare_detector_scattering_path_maps.py\`.

From the benchmark root, after extracting the ELSA pilot artifact and the two geometry-only artifacts:

~~~bash
python postprocessing/compare_detector_scattering_path_maps.py \
  --hits-root /path/to/extracted/elsa/3p2 \
  --geometry-npz /path/to/seed801/ray_data.npz \
  --geometry-npz /path/to/seed802/ray_data.npz \
  --seeds 202612211 202612212 202612213 \
  --min-cell-tracks 5 \
  --min-cell-rays 20 \
  --min-seeds-per-cell 2 \
  --output reports/detector_cad_path_map_correlations.json
~~~

The original source analysis for the 16 × 8 mm detector map is \`reports/evaluate_stageA_rectangular_windows.py\`; the new script preserves its upstream intercept and target-minus-empty cell-metric convention while keeping geometry truth separate.
