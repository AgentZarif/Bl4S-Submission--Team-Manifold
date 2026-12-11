# GyroidMCS hit-only covariance reproduction

**Date:** 11 December 2026  
**Workflow:** [GyroidMCS archived hit-only reproduction, run 48815514327](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48815514327)  
**Artifact:** gyroidmcs-hit-only-covariance-reproduction, ID 16538435863

## Result

The new GyroidMCS hit-only reconstruction and covariance API reproduces the archived six-plane covariance maps from the 3.2 GeV/c Geant4 pilot to near floating-point precision.

- Four target geometries.
- Three detector seed groups per geometry.
- One matched empty-reference file per seed.
- 24 target/empty hit CSV files processed.
- Six covariance maps compared per geometry (24 maps total).
- Every finite-cell mask matches the archived reference.
- Every cell value matches within the predeclared absolute tolerance of 1e-8.
- Maximum absolute difference over all maps: **7.105427357601002e-15**.

| Geometry | Valid cells per covariance map | Maximum absolute difference |
|---|---:|---:|
| Network 4 mm | 125 | 1.78 × 10⁻¹⁵ |
| Network 8 mm | 122 | 2.66 × 10⁻¹⁵ |
| Sheet 4 mm | 123 | 7.11 × 10⁻¹⁵ |
| Sheet 8 mm | 124 | 1.78 × 10⁻¹⁵ |

## Data isolation and provenance

The package CSV reader accessed only:
- event
- plane
- x_mm
- y_mm

Truth and CAD-path columns—including target_path_mm, truth_tx_mrad, truth_ty_mrad and truth_kinetic_GeV—were not used. The script validates the 15 run metadata records (three seeds × four targets plus empty samples) through the existing metadata audit, and records the SHA-256 hash of every input CSV.

## Seed-cluster uncertainty

The reproduction workflow now computes per-cell 95% percentile intervals using:
- 2,000 bootstrap replicates;
- fixed bootstrap seed 20261211;
- equal weighting of the three independent seed groups;
- one shared resample-index matrix across all spatial cells and covariance metrics.

The resampling unit is the complete seed/run group. Individual tracks and spatial cells are not treated as independent resampling units. The report provides a mean map, median map, lower/upper interval maps, and the number of contributing seed groups for each cell.

**The intervals are exploratory.** With only three independent seed groups, their empirical distribution is too small to support precise population-coverage claims. The intervals describe between-seed variation only and omit detector calibration, alignment, response-model, material-model and beam-condition uncertainties. They are marginal per-cell intervals, not simultaneous confidence bands over the whole map.

## What this establishes

It establishes that GyroidMCS's hit-only reconstruction, per-cell sample covariance calculation, target-minus-empty subtraction and equal-seed map averaging reproduce the previous archived analysis implementation for this dataset. The same workflow now also computes exploratory per-cell bootstrap intervals from the three seed-level maps.

It does **not** establish:
- that Geant4 matches real ELSA measurements;
- that the provisional PLA/material/beam conditions are facility-approved;
- that the covariance maps identify all four classes robustly;
- that Stage-B or Stage-C classifier validation has passed;
- that any topological descriptor is directly measured by the detector.

The independent Stage-B gate remains failed (10/12 overall; sheet-4 recall 1/3), and Stage-C fresh validation remains unrun. The Stage-C workflow preflight is blocked because its pinned Stage-B training-bank artifact is unavailable.

## Reproduction command

The CI workflow downloads the archived pilot and previous covariance reference, then executes:

    python scripts/reproduce_hit_only_covariance_with_gyroidmcs.py \
      --hits-root data/pilot/elsa/3p2 \
      --reference-json data/reference/hit_only_axial_covariance.json \
      --output reports/gyroidmcs-hit-only-covariance-reproduction.json \
      --min-tracks-per-cell 10 \
      --absolute-tolerance 1e-8 \
      --bootstrap-replicates 2000 \
      --bootstrap-seed 20261211

The software modules used are:
- src/gyroidmcs/detector/reconstruction.py
- src/gyroidmcs/detector/observables.py (including whole-seed bootstrap aggregation)
- [Package CI run 48815548319](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48815548319): 61 passed, 4 optional-VTK tests skipped in each of Python 3.10/3.11/3.12 core jobs; dedicated VTK and mesh reproduction jobs passed.

This report is a software-reproducibility result on archived Geant4 simulation data, not a new transport or a new validation campaign.
