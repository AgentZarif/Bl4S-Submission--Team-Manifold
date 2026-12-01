# Bl4S-Submission--Team-Manifold

## Geant4 benchmark work

### v1 — homogeneous PLA slab baseline

The v1 Geant4 slab benchmark is preserved in [GYROID_GEANT4_BENCHMARK/](./GYROID_GEANT4_BENCHMARK/). The original Actions runs are [46463789054](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46463789054) and [46461821898](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46461821898).

### v2 — actual gyroid STL transport

The four cleaned STL geometries, Geant4 C++ source, hit-only analysis, regression tests and run results are in [GYROID_GEANT4_BENCHMARK_v2/](./GYROID_GEANT4_BENCHMARK_v2/).

The first successful v2 Actions run [46679020972](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46679020972) imported all four gyroids with Geant4 CheckStructure() defect bitmask 0 and passed tracker-overlap checks. An independent VTK ray-trace matched Geant4 primary material paths with correlations above 0.9986 and 95th-percentile absolute differences below 0.125 mm.

**Important:** the first scattering-classification pilot using only measured incident position and projected scattering angles achieved near-chance four-class performance. Reliable experimental discrimination remains unproven. The review branch [PR #1](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/pull/1) corrects path summaries to retain zero-material trajectories and adds the independent path cross-check to CI. See the v2 benchmark status and numerical report before interpreting results.
