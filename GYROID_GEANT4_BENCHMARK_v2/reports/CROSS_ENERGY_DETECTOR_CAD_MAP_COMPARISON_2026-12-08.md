# Cross-energy detector scattering versus CAD path-map comparison

**Date:** 8 December 2026  
**Source pilot artifact:** Actions run [46903378452](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46903378452), artifact ID 15623881135  
**CAD ray samples:** Actions runs [47850550912](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47850550912) and [47851852757](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47851852757), 20,000 independent CAD rays total  
**Reproducibility workflow:** Actions run [47986072841](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47986072841), successful  
**Artifacts:** 
- detector-cad-path-map-correlation-report, ID 16135200640
- global-hit-only-angular-summary, ID 16134651673

**Status:** Exploratory post-hoc comparison of two archived Geant4 pilot energies; not a classifier validation.

## Question

Does the relationship between local CAD path geometry and simulated detector scattering maps persist when the electron momentum changes from 2.9 to 3.2 GeV/c, while the nominal Gaussian beam profile and tracker configuration remain the same?

Both datasets were produced in the same archived ELSA-like pilot workflow, with the same nominal transverse beam widths (σx = 4 mm, σy = 2 mm), RMS divergences (0.5/0.2 mrad), six-plane tracker geometry, hit smearing, and provisional PLA material model. The analysis uses two separate sets of detector Monte Carlo seed groups, while the CAD ray maps are independently generated from the same nominal geometric beam settings.

## Provenance verification

The cross-energy workflow [47986072841](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47986072841) completed successfully. It:
1. downloaded the archived 2.9 and 3.2 GeV pilot hit files;
2. downloaded both independent centred CAD ray archives;
3. passed the hit-only, metadata and geometry post-processing regression tests;
4. verified each set of source files;
5. reconstructed detector maps and global angle summaries for both energies;
6. uploaded two machine-readable artifacts.

The metadata audit found 15/15 matching run-metadata files for each energy:
- 2.9 GeV/c: momentum = 2.9, beam profile = elsa_gaussian, Geant4 11.4.3, EM Option 4, seeds 202612201–202612203.
- 3.2 GeV/c: momentum = 3.2, beam profile = elsa_gaussian, Geant4 11.4.3, EM Option 4, seeds 202612211–202612213.

Both reports explicitly store the run configuration, the metadata-file SHA-256 hashes and the hit-CSV SHA-256 hashes. The 2.9 GeV summary is therefore no longer mislabelled as 3.2 GeV.

## Method

The detector reconstruction reads only:
- event
- plane
- x_mm
- y_mm

It never reads target_path_mm or truth_* columns. Upstream and downstream track slopes are fitted from the three tracker planes on each side. The target-minus-empty spatial maps are constructed for:
- central-68% half-width of Δθx;
- central-68% half-width of Δθy;
- median radial deflection.

Independent CAD maps are constructed from 20,000 common rays (two 10,000-ray samples) per geometry, with target-relative coordinates in the 16 × 8 mm window. The CAD descriptors include mean path, zero-path fraction, mean and median nonzero path, q90, q95 and within-cell path standard deviation.

The 1 mm spatial grid contains 128 cells. A cell contributes only when it has at least 20 CAD rays and at least five target and five empty detector tracks in the relevant seed group. Pooled detector maps require at least two of the three seed groups to have valid data in the cell. All reported correlations use 124 valid spatial cells per geometry/metric.

These cells are spatially dependent; correlations are descriptive, and no naive independent-cell p-values are assigned.

## Mean path versus detector scattering width

Each row gives Pearson correlation for the target-minus-empty detector map and independent CAD mean-path map, in the order **Δθx central-68 width / Δθy central-68 width / median radial deflection**.

| Geometry | 2.9 GeV/c | 3.2 GeV/c |
|---|---:|---:|
| Network, 4 mm | 0.918 / 0.902 / 0.956 | 0.895 / 0.910 / 0.943 |
| Network, 8 mm | 0.947 / 0.936 / 0.952 | 0.928 / 0.924 / 0.945 |
| Sheet, 4 mm | −0.181 / 0.119 / −0.053 | −0.053 / 0.081 / −0.050 |
| Sheet, 8 mm | 0.690 / 0.602 / 0.757 | 0.579 / 0.611 / 0.708 |

The network spatial correspondence is strong at both energies. The sheet-8 correspondence is moderate at both. Sheet-4 has little cellwise relationship with these CAD path descriptors at either energy.

## Zero-path fraction versus detector scattering width

Each row gives Pearson correlation for the target-minus-empty detector map and independent CAD zero-path-fraction map, in the order **Δθx central-68 width / Δθy central-68 width / median radial deflection**.

| Geometry | 2.9 GeV/c | 3.2 GeV/c |
|---|---:|---:|
| Network, 4 mm | −0.847 / −0.855 / −0.892 | −0.853 / −0.873 / −0.904 |
| Network, 8 mm | −0.800 / −0.791 / −0.815 | −0.797 / −0.794 / −0.801 |
| Sheet, 4 mm | 0.133 / −0.001 / 0.029 | 0.213 / −0.070 / 0.108 |
| Sheet, 8 mm | −0.268 / −0.282 / −0.322 | −0.436 / −0.356 / −0.452 |

The network zero-path maps are strongly negatively correlated with detector scattering widths at both energies: cells with more CAD zero-material trajectories tend to show lower scattering-width increments. The sheet-4 relationship remains weak; sheet-8 shows a moderate negative association.

## Upper-tail path descriptors

The q95 path-map correlations also show the same ordering.

| Geometry | 2.9 GeV/c (Δθx / Δθy / radial) | 3.2 GeV/c (Δθx / Δθy / radial) |
|---|---:|---:|
| Network, 4 mm | 0.918 / 0.903 / 0.953 | 0.907 / 0.920 / 0.953 |
| Network, 8 mm | 0.904 / 0.905 / 0.915 | 0.895 / 0.882 / 0.909 |
| Sheet, 4 mm | 0.051 / 0.176 / 0.107 | 0.103 / 0.134 / −0.000 |
| Sheet, 8 mm | 0.687 / 0.593 / 0.732 | 0.553 / 0.603 / 0.641 |

The higher-tail descriptor does not reveal a hidden sheet-4 correspondence at either energy.

## Whole-window angular summaries

The table below gives the mean across the three detector seed groups of the raw target-minus-empty central-68 width increments. Units are mrad.

| Geometry | 2.9 GeV/c Δx / Δy | 3.2 GeV/c Δx / Δy |
|---|---:|---:|
| Network, 4 mm | 0.4748 / 0.4759 | 0.4235 / 0.4289 |
| Network, 8 mm | 0.4876 / 0.4773 | 0.4238 / 0.4208 |
| Sheet, 4 mm | 0.5025 / 0.5035 | 0.4527 / 0.4486 |
| Sheet, 8 mm | 0.5016 / 0.5087 | 0.4493 / 0.4547 |

The absolute global angular widths are broadly similar across the four classes at both energies. The spatial maps reveal a clearer geometry-dependent relationship than the whole-window width statistics. Global q95 changes are somewhat larger for the network family, but the three-seed sample remains too small for strong significance claims.

## Interpretation

1. **Energy stability of the map pattern:** the strong network-4/network-8 correspondence appears at both 2.9 and 3.2 GeV/c, with very similar Pearson values.
2. **Sheet-8:** the moderate correspondence also appears at both energies.
3. **Sheet-4:** the lack of cellwise correspondence persists at both energies and is not an artefact of the earlier 3.2 GeV metadata label.
4. **Global widths:** whole-window central-68 width changes are similar across all classes, reinforcing that spatially resolved observables are more informative than a single global width in these simulations.
5. This is a cross-energy consistency check on two separate three-seed Geant4 pilot datasets. It is not a test on an independent physical beam sample and does not demonstrate a four-class classifier.

## Important limits

- These are Geant4 simulations, not physical ELSA measurements.
- The 2.9 and 3.2 GeV detector seed groups are distinct, but only three are available per energy.
- Spatial cells are not independent observations; no cell-wise significance tests or causal conclusions are reported.
- CAD paths are latent geometric descriptors and are never used as detector inputs or classifier features.
- The comparison uses a single nominal beam profile, material model and detector configuration.
- Sheet-4 remains unresolved; no descriptor has been identified that makes its local scattering map correspond strongly to the straight-ray CAD maps.
- Stage-B independent four-class validation remains failed (10/12 overall, sheet-4 recall 1/3). The sealed final-test seeds remain untouched, and Stage-C fresh validation has not been launched.

## Reproduction and artifacts

Successful cross-energy workflow: [Actions 47986072841](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47986072841).

Machine-readable outputs:
- detector-cad-path-map-correlation-report, artifact ID 16135200640;
- global-hit-only-angular-summary, artifact ID 16134651673.

The source script caches each hit-only detector map once per geometry/seed before calculating all CAD descriptor correlations, reducing repeated CSV reads without changing the correlation definitions. A regression test verifies one read of each of the 24 target/empty hit files for a four-geometry, three-seed comparison.
