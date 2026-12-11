# GyroidMCS

GyroidMCS is an early-stage open-source Python toolkit for reproducible,
geometry-aware analysis and experimental design in particle multiple-scattering
studies of architected materials.

Version 0.1.0 development features:
- strict binary STL input and boundary-topology auditing;
- deterministic Gaussian and uniform-disk beam phase-space generation;
- one-dimensional empirical Wasserstein distances and pairwise path/chord
  separation scores;
- train-selected, held-out-evaluated minimax view selection;
- a command-line STL audit;
- an optional VTK-backed STL ray tracer that returns paired material chords
  and raises on odd intersection counts.

Install a development copy from the repository root with:

    python -m pip install -e ".[dev]"

Install the optional VTK ray backend with:

    python -m pip install -e ".[ray-tracing]"

The core package does not require VTK or Geant4. It does not yet run Geant4,
reconstruct detector hits, or claim validated detector classification. Those
capabilities are planned releases, not current features.

See docs/GYROIDMCS_PROJECT_PLAN.md for scope and release criteria, and
docs/GYROIDMCS_GETTING_STARTED.md for examples. The project is under active
development; public APIs may change before 1.0.0.
