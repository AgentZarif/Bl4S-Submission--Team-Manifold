# Bl4S-Submission--Team-Manifold

## Geant4 benchmark work

### v1 — homogeneous PLA slab baseline

The v1 Geant4 slab benchmark is preserved in [GYROID_GEANT4_BENCHMARK/](./GYROID_GEANT4_BENCHMARK/). Its original GitHub Actions runs are listed at [run 46463789054](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46463789054) and [run 46461821898](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46461821898).

### v2 — actual gyroid STL transport

The four cleaned STL geometries, Geant4 C++ source, hit-only analysis, regression tests, workspace smoke-run logs and outputs are in [GYROID_GEANT4_BENCHMARK_v2/](./GYROID_GEANT4_BENCHMARK_v2/).

The first v2 workspace smoke test (Geant4 11.4.3) imported all four meshes with CheckStructure() defect bitmask 0 and passed target/tracker overlap checks. The 250–300-primary samples are geometry/transport checks, **not classification statistics**. The first run's target-path diagnostic had a physical/logical volume-name bug; the fix and a correctly rooted repository-level GitHub Actions workflow are being reviewed in branch fix/gyroid-v2-path-diagnostic-and-ci.

The v2 result files remain under GYROID_GEANT4_BENCHMARK_v2/results/; consult its BENCHMARK_STATUS.md before interpreting them.
