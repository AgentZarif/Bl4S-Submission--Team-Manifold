# GyroidMCS

GyroidMCS is an early-stage open-source Python toolkit for reproducible,
geometry-aware analysis and experimental design in particle multiple-scattering
studies of architected materials.

Version 0.1.0 development features:
- strict binary STL input and tolerance-sweep boundary-topology auditing;
- deterministic Gaussian and uniform-disk beam phase-space generation with
  finite-value and tracker-order validation;
- one-dimensional empirical Wasserstein path/chord separation metrics;
- fixed-total-exposure minimax selection of incidence views and track fractions;
- optional VTK single-ray and batch-beam tracing with strict line/segment/chord checks;
- global and cellwise beam path/chord statistics with occupancy, hit fractions and Monte Carlo sampling errors;
- a trace-beam CLI that exports spatial CAD path/chord maps and provenance;
- six-plane hit-only track reconstruction from event, plane, x_mm and y_mm;
- per-cell position/angle covariance maps and target-minus-empty subtraction;
- equal-seed map aggregation with shared whole-seed bootstrap resampling;
- evidence-layer-aware provenance records, input hashes and CLI workflows.

Install a development copy from the repository root with:

    python -m pip install -e ".[dev]"

Install the optional VTK ray backend with:

    python -m pip install -e ".[ray-tracing]"

The core package does not require VTK or Geant4. It does not yet execute
Geant4 transport or provide a validated material classifier. Hit-only analysis
produces observables; it does not prove that the four benchmark classes are
reliably distinguishable.

See docs/GYROIDMCS_PROJECT_PLAN.md for scope and release criteria, and
docs/GYROIDMCS_GETTING_STARTED.md for examples. The project is under active
development; public APIs may change before 1.0.0.
