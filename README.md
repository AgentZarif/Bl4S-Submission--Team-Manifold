# Bl4S-Submission--Team-Manifold

## Geant4 benchmark work

### v1 — homogeneous PLA slab baseline

The v1 Geant4 slab benchmark is preserved in [GYROID_GEANT4_BENCHMARK/](./GYROID_GEANT4_BENCHMARK/). The original Actions runs are [46463789054](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46463789054) and [46461821898](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46461821898).

### v2 — actual gyroid STL transport

The four cleaned STL geometries, Geant4 C++ source, hit-only analysis, regression tests and run results are in [GYROID_GEANT4_BENCHMARK_v2/](./GYROID_GEANT4_BENCHMARK_v2/).

The first successful v2 Actions run [46679020972](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46679020972) imported all four gyroids with Geant4 CheckStructure() defect bitmask 0 and passed tracker-overlap checks. An independent VTK ray-trace matched Geant4 primary material paths with correlations above 0.9986 and 95th-percentile absolute differences below 0.125 mm.

**Important:** the first scattering-classification pilot using only measured incident position and projected scattering angles achieved near-chance four-class performance. Reliable experimental discrimination remains unproven. The review branch [PR #1](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/pull/1) corrects path summaries to retain zero-material trajectories and adds the independent path cross-check to CI. See the v2 benchmark status and numerical report before interpreting results.


## BL4S 2027 research notes

- [Geant4 v2 benchmark status](./GYROID_GEANT4_BENCHMARK_v2/BENCHMARK_STATUS.md)
- [Path-validation and detector-only classification pilot](./GYROID_GEANT4_BENCHMARK_v2/GEANT4_GYROID_PATH_AND_DISCRIMINATION_PILOT_2026-12-01.md)
- [Literature and novelty scope](./GYROID_GEANT4_BENCHMARK_v2/LITERATURE_AND_NOVELTY_SCOPE_2026-12-01.md)
- [BL4S facility-feasibility audit](./GYROID_GEANT4_BENCHMARK_v2/BL4S_FACILITY_FEASIBILITY_AUDIT.md)
- [Multi-seed classification plan](./GYROID_GEANT4_BENCHMARK_v2/SCATTERING_CLASSIFICATION_MULTI_SEED_PLAN.md)\n- [Single-view MCS identifiability and topology limits](./GYROID_GEANT4_BENCHMARK_v2/SINGLE_VIEW_IDENTIFIABILITY_AND_PHYSICS.md)
- [Stage-A spatial-map pilot code and protocol](./GYROID_GEANT4_BENCHMARK_v2/stageA/README.md)
- [Stage-A analysis protocol freeze](./GYROID_GEANT4_BENCHMARK_v2/STAGEA_ANALYSIS_PROTOCOL_FREEZE_2026-12-01.md)

The current Stage-A run is a pilot to measure map occupancy and seed-to-seed reproducibility. It is not a successful classifier result and should not be described as one.


## Latest Stage-A research result

The Stage-A gyroid spatial-map campaign completed successfully: [GitHub Actions run 46696091683](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46696091683). Its three-seed pilot produced a promising 11/12 exploratory leave-one-seed-out map-template result at 1 mm binning, but one sheet-4 mm map was confused with network-8 mm. The sample contains only three seed groups; this is not a final classification result.

The independent geometry/path validation gate also passed: [run 46690228605](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46690228605). See the Stage-A report and Stage-B independent validation plan in GYROID_GEANT4_BENCHMARK_v2/reports/.


## Stage-A nuisance sensitivity

The Stage-A pilot is also sensitive to detector and map-registration assumptions. In reduced-order reprocessing of its existing hit files, the exploratory 11/12 map-template score became 10/12 at 5 μm and 9/12 at 7 μm effective hit resolution; a 0.5 mm horizontal map shift gave 7/12 and a 1 mm shift 4/12. This is not full Geant4 re-transport and does not establish a mechanical tolerance. See GYROID_GEANT4_BENCHMARK_v2/reports/STAGEA_NUISANCE_SENSITIVITY_2026-12-02.md and the reproducibility script in the same reports folder.

## Prior-art boundary

The core GeV-electron track-based multiple-scattering map technique is prior art (Jansen & Schütze, 2018). X-ray CT has also been used for printed gyroid/TPMS characterization. The potential contribution here is the narrower fixed-view classification of a predefined nominally material-matched gyroid library, not invention of MCS tomography or superiority to CT. See GYROID_GEANT4_BENCHMARK_v2/reports/PRIOR_ART_AND_NOVELTY_BOUNDARY_2026-12-02.md.


## ELSA feasibility work

A separate ELSA Gaussian-beam Geant4 scenario has been added, with 20 × 10 mm² tracking planes and separate 2.9/3.2 GeV/c pilot settings. The original uniform-disk mode remains the default. Current ELSA pilot runs: [46876627264](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876627264) and [46876799636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876799636). They are not yet validated; inspect their run artifacts before reporting classification.

The Stage-A retrospective crop study found a promising 16 × 8 mm² analysis window for ELSA's 20 × 10 mm² telescope, but the actual ELSA beam profile and track rate remain unconfirmed. In particular, the 115 μs rolling shutter requires an operator-confirmed six-plane tracking rate; do not assume 100 kHz is usable.


ELSA facility-specific constraints are documented in `GYROID_GEANT4_BENCHMARK_v2/reports/ELSA_FACILITY_FEASIBILITY_AUDIT_2026-12-02.md`, including beam scenario assumptions, ANEMONE active area, rolling-shutter rate question and required operator confirmations.
