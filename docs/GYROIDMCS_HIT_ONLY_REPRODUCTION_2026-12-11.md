# GyroidMCS hit-only covariance reproduction

**Date:** 11 December 2026  
**Workflow:** [GyroidMCS archived hit-only reproduction, run 48811597218](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48811597218)  
**Artifact:** gyroidmcs-hit-only-covariance-reproduction, ID 16537935030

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

## What this establishes

It establishes that GyroidMCS's hit-only reconstruction, per-cell sample covariance calculation, target-minus-empty subtraction and equal-seed map averaging reproduce the previous archived analysis implementation for this dataset.

It does **not** establish:
- that Geant4 matches real ELSA measurements;
- that the provisional PLA/material/beam conditions are facility-approved;
- that the covariance maps identify all four classes robustly;
- that Stage-B or Stage-C classifier validation has passed;
- that any topological descriptor is directly measured by the detector.

The independent Stage-B gate remains failed (10/12 overall; sheet-4 recall 1/3), and Stage-C fresh validation remains unrun.

## Reproduction command

The CI workflow downloads the archived pilot and previous covariance reference, then executes:

    python scripts/reproduce_hit_only_covariance_with_gyroidmcs.py \
      --hits-root data/pilot/elsa/3p2 \
      --reference-json data/reference/hit_only_axial_covariance.json \
      --output reports/gyroidmcs-hit-only-covariance-reproduction.json \
      --min-tracks-per-cell 10 \
      --absolute-tolerance 1e-8

The software modules used are:
- src/gyroidmcs/detector/reconstruction.py
- src/gyroidmcs/detector/observables.py

This report is a software-reproducibility result on archived Geant4 simulation data, not a new transport or a new validation campaign.
