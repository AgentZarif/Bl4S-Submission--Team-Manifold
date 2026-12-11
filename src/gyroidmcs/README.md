# GyroidMCS

GyroidMCS is an early-stage open-source Python toolkit for reproducible,
geometry-aware analysis and experimental design in particle multiple-scattering
studies of architected materials.

Version 0.1.0 provides:
- strict binary STL input and boundary-topology auditing;
- deterministic Gaussian and uniform-disk beam phase-space generation;
- one-dimensional empirical Wasserstein distances;
- minimax selection of view combinations from precomputed per-view geometry
  separation scores;
- a command-line STL audit.

It does not yet run Geant4, reconstruct detector hits, or claim validated
detector classification. Those capabilities are planned releases, not current
features.

Install from a local checkout with pip install -e ".[dev]".

See the repository docs/GYROIDMCS_PROJECT_PLAN.md for scope and release
criteria. The project is under active development; public APIs may change
before 1.0.0.
