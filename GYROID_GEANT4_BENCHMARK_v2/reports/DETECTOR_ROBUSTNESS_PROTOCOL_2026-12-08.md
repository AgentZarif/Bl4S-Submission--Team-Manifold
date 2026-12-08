# ELSA-like detector robustness study: protocol

**Date:** 8 December 2026  
**Workflow:** \`.github/workflows/elsa-gyroid-robustness.yml\`  
**Status:** Regression tests and the Geant4 EM Option 4 build have passed in the active workflow runs. Full target campaigns and map comparisons are still running. No numerical robustness conclusions are made in this protocol note.

## Scientific question

Do the detector-only spatial scattering patterns that correlate with CAD material-path structure remain visible when the incident beam profile changes or when the target is displaced relative to the fixed tracker?

The experiment is deliberately limited to two controlled nuisance families:
1. two alternative Gaussian beam phase-space settings, with the target centred;
2. four rigid target translations of ±0.5 mm in x or y, with the nominal beam unchanged.

No classifier is trained or tuned in this workflow. The output is a descriptive comparison between hit-only scattering maps and independently calculated CAD mean-path / void-fraction maps.

## Fixed Geant4 model

- 3.2 GeV/c electrons.
- Geant4 11.4.3, electromagnetic Option 4.
- Existing project material model: provisional PLA repeat-unit composition and density; this is not a physical coupon measurement or a facility-approved material.
- Existing six tracker planes and active area, with the project’s provisional 3 µm hit-coordinate smearing.
- The four original CAD classes: network-4, network-8, sheet-4 and sheet-8.
- 5,000 requested primaries per target/seed group.
- Three independent Geant4 seed groups: 202612401, 202612402, 202612403.

The workflow first produces an empty reference sample for each beam profile and seed. Offset-target cases reuse the corresponding nominal empty sample, because moving the target cannot change the empty-beam run.

## Beam conditions

| Scenario | σx (mm) | σy (mm) | RMS divergence x (mrad) | RMS divergence y (mrad) | Target offset (mm) |
|---|---:|---:|---:|---:|---|
| Nominal | 4.0 | 2.0 | 0.50 | 0.20 | (0, 0) |
| Narrower beam | 2.5 | 1.5 | 0.25 | 0.10 | (0, 0) |
| Wider beam | 6.0 | 4.0 | 1.00 | 0.60 | (0, 0) |
| Offset x− | 4.0 | 2.0 | 0.50 | 0.20 | (−0.5, 0) |
| Offset x+ | 4.0 | 2.0 | 0.50 | 0.20 | (+0.5, 0) |
| Offset y− | 4.0 | 2.0 | 0.50 | 0.20 | (0, −0.5) |
| Offset y+ | 4.0 | 2.0 | 0.50 | 0.20 | (0, +0.5) |

The alternative beam settings lie within the provisional ELSA guide ranges previously recorded in the project feasibility audit. They are sensitivity scenarios, not facility-confirmed operating points. All beam-profile variations are centred; target-offset cases retain the nominal beam.

The four translated STL sets are generated as new files. Source STL bytes remain unchanged. The translation manifest records source/output SHA-256 hashes, facet counts, translated bounds and offsets. The standard source-mesh audit is not reused on translated files because its fixed nominal bounds are intentionally violated by a target translation. Geant4 performs its own tessellated-solid structure checks on each translated mesh during import.

## Analysis design

### Detector-only observables

The hit reconstruction reads only:
- event
- plane
- x_mm
- y_mm

It fits the upstream and downstream tracker slopes and calculates Δθx and Δθy. It explicitly does not read target_path_mm, truth_tx_mrad, truth_ty_mrad or truth_kinetic_GeV. Target and empty maps are transformed into target-relative x/y coordinates before the analysis-window cut, using the known imposed offset. The same transformation is applied to the target and its empty reference.

Per-cell detector metrics:
- central 68% half-width of Δθx;
- central 68% half-width of Δθy;
- median radial scattering angle.

Each target metric map is compared with its beam-matched empty map by descriptive target-minus-empty differences.

### Independent CAD maps

For every scenario, a separate 20,000-ray common-random-number Gaussian ensemble is passed through the four STL meshes. It uses the scenario’s σx, σy, divergences and imposed target offset, independently of Geant4’s event stream.

The CAD map has two cellwise quantities:
- mean solid path length;
- fraction of rays with zero material path.

The CAD paths are explanatory geometric quantities only. They do not enter hit reconstruction, detector map generation, model fitting, classification or validation.

### Correlation reporting

For each geometry, scenario, detector metric and CAD metric, the workflow reports:
- Pearson correlation across valid 1 mm spatial cells;
- Spearman rank correlation;
- valid cell count;
- individual Geant4-seed correlations and pooled seed-average correlation.

At least five target tracks and five empty tracks are required per detector cell. The pooled map requires at least two of the three Geant4 seed groups. CAD path maps require at least 20 rays per cell.

Spatial cells are not statistically independent. Correlation coefficients are descriptive; the workflow will not attach naive cell-wise p-values or interpret them as causal effects.

## Run size

There are seven target scenarios. Each has four geometries × three Geant4 seed groups × 5,000 primaries = 60,000 target primaries. The seven-scenario total is 420,000 target primaries.

Three beam profiles each have three empty-reference runs × 5,000 primaries = 45,000 empty primaries. Total Geant4 requested primaries = 465,000.

The geometry-only path maps comprise seven × 20,000 = 140,000 CAD rays, not Geant4 primaries.

## Interpretation limits and decision rules

- A high CAD/detector map correlation is evidence of spatial correspondence in this Geant4 setup, not a direct experimental measurement or classification success.
- A weak correlation can result from sparse-cell statistics, finite event count, detector resolution, acceptance, path-distribution nonlocality, or the chosen per-cell summary. It does not prove that a class is fundamentally unidentifiable.
- The x/y target offset is known to the post-processing script for coordinate registration. This is a controlled best-case registration study. It does not test whether an unknown offset can be estimated from detector data.
- The simulation does not include all realistic beamline, detector, sample fabrication, surface roughness, porosity, material-density or alignment uncertainties.
- The beam profile settings are secondary-user scenarios and still require written facility confirmation.
- A physical coupon’s mass, dimensions, formulation and density are not known from these CAD simulations.
- The existing Stage-B four-class detector-only validation gate remains failed (sheet-4 recall 1/3). The sealed final-test seed groups remain untouched. This workflow does not invoke Stage-C fresh validation.

A robustness result will be considered supportive only if the broad qualitative detector/CAD pattern is reproducible across the three Geant4 seeds and does not depend on one isolated beam/offset condition. Even then, the fixed four-class classifier must pass a separate untouched validation before any successful-classification claim is made.

## Reproduction

The GitHub Actions workflow builds Geant4 Option 4, audits source and translated STL sets, runs the seven scenarios, creates independent CAD path maps, reconstructs hit-only detector maps, and uploads the complete data / metadata / reports to the artifact \`elsa-gyroid-detector-robustness\` (90-day retention).

The key analysis code is:
- \`postprocessing/translate_gyroid_stls.py\`
- \`analysis/geometry_material_budget.py\`
- \`postprocessing/compare_detector_scattering_path_maps.py\`
- \`tests/test_detector_cad_postprocessing.py\`

This protocol is frozen before inspecting the full robustness correlations. Any later changes to binning, thresholds, detector metrics or interpretation must be explicitly recorded as exploratory and cannot be represented as a pre-registered analysis.
