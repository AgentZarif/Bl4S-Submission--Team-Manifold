# Exploratory CAD path-distribution descriptors versus detector scattering maps

**Date:** 8 December 2026  
**Analysis:** `postprocessing/compare_detector_scattering_path_maps.py`
**Reproducible run:** [GitHub Actions 47980897354](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980897354), successful  
**Artifact:** `detector-cad-path-map-correlation-report`, artifact ID `16132961125` (JSON, 90-day retention)  
**Status:** Exploratory post-hoc descriptor analysis. The new descriptors were added after inspecting the weak sheet-4 mean-path correlation; they are not pre-registered, not classifier features, and not validation metrics.

## Question

The earlier corrected v2 analysis found strong local mean-path/scattering-width correspondence for network-4 and network-8, moderate correspondence for sheet-8, and almost no correspondence for sheet-4. This follow-up asks whether the sheet-4 result is simply caused by using an incomplete CAD descriptor.

The comparison adds conditional nonzero chord statistics, upper-tail quantiles and within-cell chord spread. It does not change the detector data, track reconstruction, or classifier.

## Data and method

The detector data are the existing three-seed 3.2 GeV/c ELSA-like Gaussian Geant4 pilot (seed groups 202612211–202612213; source run 46903378452). The geometry maps combine two separate 10,000-ray CAD ensembles (seeds 202612801 and 202612802), with the same four source STL classes and nominal beam settings. The workflow 47980897354 retrieves and verifies all three source artifacts before analysis.

The detector map reader accesses only event, plane, x_mm and y_mm. It reconstructs incoming and outgoing slopes, then forms target-minus-empty spatial maps for:
- central-68% half-width in Δθx;
- central-68% half-width in Δθy;
- median radial deflection.

The CAD ray maps are built independently in target-relative coordinates over the 16 × 8 mm window. CAD rays outside this comparison window are excluded rather than clipped to its boundary. A spatial cell is retained only when the CAD cell has at least 20 rays and each Geant4 seed contributes at least five target and five empty tracks. Pooled detector values require at least two valid seed maps. The comparison uses 124 valid cells per geometry and detector metric.

For each CAD cell, the analysis reports:
1. `mean_path_mm` — mean total chord length, including zero paths;
2. `zero_path_fraction` — fraction of rays with no solid intersection;
3. `mean_nonzero_path_mm` — mean chord conditional on a nonzero path;
4. `median_nonzero_path_mm` — median chord conditional on a nonzero path;
5. `q90_path_mm` — 90th percentile of all chord lengths, including zeros;
6. `q95_path_mm` — 95th percentile of all chord lengths, including zeros;
7. `path_std_mm` — standard deviation of all chord lengths, including zeros.

Pearson correlations below are between each CAD descriptor map and the pooled seed-average detector target-minus-empty map. These are spatially dependent cells. The coefficients are descriptive only; no cell-wise p-values or independent-cell uncertainty estimates are used.

## Main findings

### Network-4

| CAD descriptor | Δθx width | Δθy width | Median radial |
|---|---:|---:|---:|
| Mean path | 0.895 | 0.910 | 0.943 |
| Zero-path fraction | −0.853 | −0.873 | −0.904 |
| Mean nonzero path | 0.891 | 0.904 | 0.937 |
| Median nonzero path | 0.872 | 0.881 | 0.918 |
| q90 path | 0.896 | 0.917 | 0.946 |
| q95 path | 0.907 | 0.920 | 0.953 |
| Path standard deviation | −0.103 | −0.072 | −0.109 |

The positive mean / nonzero / upper-tail relationships are stable in direction across all three detector seeds. The path standard-deviation map is close to uncorrelated.

### Network-8

| CAD descriptor | Δθx width | Δθy width | Median radial |
|---|---:|---:|---:|
| Mean path | 0.928 | 0.924 | 0.945 |
| Zero-path fraction | −0.797 | −0.794 | −0.801 |
| Mean nonzero path | 0.894 | 0.889 | 0.913 |
| Median nonzero path | 0.882 | 0.878 | 0.903 |
| q90 path | 0.910 | 0.902 | 0.925 |
| q95 path | 0.895 | 0.882 | 0.909 |
| Path standard deviation | −0.031 | −0.055 | −0.031 |

The mean and upper-tail descriptors also show stable positive correspondence for network-8. Again, within-cell path standard deviation has almost no relationship to the detector widths.

### Sheet-4

| CAD descriptor | Δθx width | Δθy width | Median radial |
|---|---:|---:|---:|
| Mean path | −0.053 | 0.081 | −0.050 |
| Zero-path fraction | 0.213 | −0.070 | 0.108 |
| Mean nonzero path | 0.003 | 0.065 | −0.022 |
| Median nonzero path | −0.007 | −0.043 | −0.054 |
| q90 path | 0.116 | 0.194 | 0.091 |
| q95 path | 0.103 | 0.134 | −0.000 |
| Path standard deviation | 0.097 | −0.017 | 0.078 |

This is the important negative result: adding conditional nonzero chords and upper-tail descriptors does **not** reveal a strong spatial correspondence for sheet-4. The largest value among mean-nonzero, median-nonzero, q90 and q95 is only 0.194. The three per-seed correlations also fluctuate around zero or remain small. This is not just a mean-path descriptor failure.

### Sheet-8

| CAD descriptor | Δθx width | Δθy width | Median radial |
|---|---:|---:|---:|
| Mean path | 0.579 | 0.611 | 0.708 |
| Zero-path fraction | −0.436 | −0.356 | −0.452 |
| Mean nonzero path | 0.557 | 0.598 | 0.689 |
| Median nonzero path | 0.497 | 0.543 | 0.625 |
| q90 path | 0.536 | 0.595 | 0.641 |
| q95 path | 0.553 | 0.603 | 0.641 |
| Path standard deviation | −0.430 | −0.380 | −0.498 |

Sheet-8 remains intermediate. Mean, conditional mean, median and upper-tail descriptors are moderately positively associated with scattering width. The within-cell path standard deviation is moderately negatively associated.

## Interpretation

1. **Network geometries:** the broad local chord-length level is associated with the Geant4 scattering-width maps. Mean path, nonzero conditional mean and upper quantiles show similar positive correlations. Within-cell standard deviation adds little.
2. **Sheet-8:** similar but weaker spatial correspondence is present.
3. **Sheet-4:** the additional chord descriptors do not explain the weak map-to-map relationship. Its local scattering response is not captured by these simple per-cell straight-ray path summaries under this beam, tracker and reconstruction setup.
4. The data do not establish why sheet-4 behaves differently. Plausible factors to investigate include spatially nonlocal transport/reconstruction, how its sheet surfaces intersect the beam, finite-track cell statistics, and the fact that the detector cell metric summarizes many scattering histories rather than measuring individual chord lengths. These are hypotheses, not established causes.
5. The result reinforces the distinction between a geometric descriptor and a measured detector response. A CAD ray has a path through solid or void, but the tracker never observes an individual “void” or “solid” label.

## Physics-model boundary

The project uses 3.2 GeV/c electrons and Geant4 EM Option 4. The Geant4 11.4 Physics List Guide specifies Goudsmit–Saunderson MCS below 100 MeV and Wentzel VI MCS from 100 MeV to 100 TeV for electrons and positrons, complemented by a single-Coulomb model for large-angle events. The project energy is therefore in the high-energy Wentzel VI regime.

Reference: [Geant4 11.4 Physics List Guide — EM Opt4](https://geant4.web.cern.ch/documentation/dev/plg_html/PhysicsListGuide/electromagnetic/Opt4.html).

The standard Highland–Lynch–Dahl width is useful as a general material-scattering approximation, but the PDG describes how to combine layers/materials and warns against adding per-layer Highland widths in quadrature. The electron-specific modification discussed in the Geant4 Urban-model section is not a justified predictive formula for this high-energy Wentzel VI configuration. For that reason, this analysis does not invent a per-ray Highland angle proxy. It uses geometric chord descriptors only and keeps Geant4 hit observables as the transport evidence.

References:
- [PDG Review of Particle Physics 2022 — Passage of Particles Through Matter, §34](https://pdg.lbl.gov/2022/reviews/rpp2022-rev-passage-particles-matter.pdf#page=16)
- [Geant4 Physics Reference Manual — Multiple Scattering](https://geant4.web.cern.ch/documentation/pipelines/master/prm_html/PhysicsReferenceManual/electromagnetic/elastic_scattering/msc.html)

## Limitations

- Geant4 simulation only; not ELSA beam data.
- Only one nominal beam profile, energy and detector configuration are used in this descriptor comparison.
- The CAD rays are independent of Geant4 primary seeds; they represent straight trajectories and do not model scattering-induced curvature or true material path corrections.
- The spatial cells are dependent; correlation coefficients are descriptive.
- The additional descriptors are exploratory and were added after inspecting the first mean-path comparison. They must not be presented as pre-registered.
- No CAD path descriptor is used as a classifier input or for tuning Stage-C.
- Stage-B independent four-class validation remains failed (10/12 overall; sheet-4 recall 1/3); sealed final-test seeds remain untouched and Stage-C fresh validation has not been launched.

## Decision

Keep the STLs unchanged. Retain the network and sheet-8 spatial correspondence as explanatory Geant4 results, but treat sheet-4 as unresolved. The next decisive test is the frozen beam-profile / target-offset Geant4 robustness campaign. Do not claim the four-class experiment is identifiable until an untouched detector-only validation passes.

## Reproduction

The machine-readable report was generated by:
- Source analysis: `postprocessing/compare_detector_scattering_path_maps.py`
- Unit tests: `tests/test_detector_cad_postprocessing.py`
- Workflow: [Actions 47980897354](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980897354)
- Artifact: `detector-cad-path-map-correlation-report` (ID 16132961125)

The latest script schema is `detector-cad-path-map-correlation-2.1`. A second run on schema 2.1 is in progress; numerical descriptors above were produced with schema 2.0 and are expected to be numerically identical because the schema change only renamed the version and expanded console output.
