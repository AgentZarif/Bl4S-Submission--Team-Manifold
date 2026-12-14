# GyroidMCS

GyroidMCS is an early-stage Python library for reproducible, geometry-aware
analysis and experimental design in particle multiple-scattering studies of
architected materials.

**Version:** 0.1.0 (pre-alpha)  
**Python:** 3.10+  
**License:** MIT for the source package; this does not relicense external STL
meshes, benchmark outputs or other third-party assets.

## Install

Install from a local source checkout:

```bash
python -m pip install .
```

For development and tests:

```bash
python -m pip install ".[dev]"
python -m pytest
python -m ruff check src/gyroidmcs tests/package
```

STL ray tracing uses the optional VTK extra:

```bash
python -m pip install ".[ray-tracing]"
```

The core detector hit-reconstruction and manifest-analysis workflows do not
require VTK or Geant4. Geant4 execution is not included in this Python package.

## Main capabilities

- Strict binary STL reading and SHA-256 provenance.
- Boundary-topology auditing with coordinate-welding tolerance sweeps,
  connected components, Euler characteristic and conditional genus reporting.
- Deterministic Gaussian and uniform-disk beam phase-space generation.
- Optional VTK straight-ray material-chord tracing, spatial path/chord maps,
  nested ray-count convergence and ray-intersection tolerance sensitivity.
- Paired multi-geometry CAD comparisons using shared beam draws and versioned
  JSON manifests.
- Hit-only six-plane straight-line reconstruction from event, plane, x and y
  hit coordinates.
- Position/angle covariance maps, matched target-minus-empty subtraction,
  per-run identity and equal-seed bootstrap aggregation.
- Whole-run central-68% scattering-width summaries and blocked 2×2
  architecture/pitch contrasts using matched pre/post empty references and
  uncertainty across independent measurement blocks.
- Versioned manifest and report schemas shipped in the installed wheel.
- Explicit evidence-layer and input-hash provenance, with a verifier for configuration hashes and original input bytes.

## CLI

Run `gyroidmcs --help` for the full installed command list. Main workflows:

```bash
# Inspect an STL boundary mesh
gyroidmcs audit-stl path/to/sample.stl --output topology.json

# Trace a generated beam through an STL (requires VTK)
gyroidmcs trace-beam path/to/sample.stl --n-rays 20000 --seed 202612801

# Compare several STL geometries from one manifest (requires VTK)
gyroidmcs compare-geometries examples/geometry_comparison/manifest.json \
  --output geometry-comparison.json

# Analyse multiple target/empty detector hit runs
gyroidmcs analyze-runs examples/detector_runs/manifest.json \
  --output detector-analysis.json

# Verify report provenance and every explicitly supplied original input
gyroidmcs verify-provenance reports/analysis.json \
  --input geometry=geometry/sample.stl \
  --output reports/provenance-check.json
```

The full command-line reference documents all report IDs and provenance fields: [CLI reference](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/blob/main/docs/CLI_REFERENCE.md).

The repository includes deterministic examples and generators:
[synthetic detector-run example](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/tree/main/examples/detector_runs)
and
[analytic STL comparison example](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/tree/main/examples/geometry_comparison).
They are software test inputs, not physical detector measurements or Geant4
transport results.

## Load a shipped JSON Schema

All fourteen Draft 2020-12 schemas are available from the installed package using
`importlib.resources`:

```python
import json
from importlib.resources import files

schema_file = files("gyroidmcs.schemas").joinpath(
    "gyroidmcs-hit-run-manifest-1.0.schema.json"
)
schema = json.loads(schema_file.read_text(encoding="utf-8"))
```

Runtime validators additionally enforce relational constraints such as
one-to-one target/empty pairing and distinct raw-input hashes. The JSON
Schemas alone do not certify a scientifically valid experiment.

## Scientific limits

The library keeps four evidence categories distinct:

- `cad`: finite STL topology and straight-ray geometric screening;
- `synthetic`: deterministic toy inputs for software tests;
- `simulation`: output from a declared physical transport simulation;
- `measurement`: detector data with external run and calibration provenance.

A CAD path length is not a measured scattering angle or a detector chord
count. Hit-only covariance maps are descriptive observables, not a validated
material classifier. The current detector reconstruction uses ordinary
least-squares fits; it does not reject outliers, correct detector alignment,
smear hit resolution or unfold detector efficiency. Such corrections require
independent calibration inputs and closure tests.

See the
[public API reference](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/blob/main/docs/API_REFERENCE.md),
[getting-started guide](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/blob/main/docs/GYROIDMCS_GETTING_STARTED.md),
[output schema policy](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/blob/main/docs/OUTPUT_SCHEMA_VERSIONING_POLICY.md)
and
[detector nuisance-model specification](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/blob/main/docs/DETECTOR_NUISANCE_MODEL_SPEC.md).

The package is pre-alpha. Public APIs and output semantics may change before
a release candidate; do not assume unversioned report fields are a stable
contract.