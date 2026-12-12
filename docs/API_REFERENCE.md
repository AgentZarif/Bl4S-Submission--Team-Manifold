# GyroidMCS public API reference

**Package status:** pre-alpha 0.1.x development. Function signatures and report
schemas may change before a release candidate.

## Import surface

The package root exports the core configuration, tracer and comparison APIs:

- `BeamConfig`: beam sampling and tracker-plane configuration.
- `STLRayTracer`: optional-VTK STL ray tracer.
- `analyze_hit_run_manifest`: hit-only matched target/empty run analysis.
- `compare_ray_count_convergence`: paired comparison of already-computed
  per-geometry convergence reports.
- `run_ray_count_convergence`: nested multi-seed ray-count convergence.
- `run_ray_tolerance_sensitivity`: locator/deduplication tolerance sweep.

Manifest-backed CLI runners are available from their submodules:

- `gyroidmcs.geometry.ray_batch.run_ray_comparison_manifest`
- `gyroidmcs.detector.batch.analyze_hit_run_manifest`

The authoritative exported-name list is `gyroidmcs.__all__`. The
`tests/package/test_public_api.py` test imports the supported root symbols
in the base (no-VTK) package environment.

## Main analysis paths

| Task | Python API | Optional VTK required? | Input/evidence |
|---|---|---:|---|
| Build beam samples | `gyroidmcs.beam` configuration/sampling APIs | No | Declared beam profile, seed and ray count |
| Trace STL rays | `STLRayTracer` | Yes | CAD geometry; straight-ray evidence only |
| Ray-count convergence | `run_ray_count_convergence` | Yes | CAD STL + nested ray-count schedule |
| Tolerance sensitivity | `run_ray_tolerance_sensitivity` | Yes | CAD STL + locator/dedup tolerance pairs |
| Compare geometries | `run_ray_comparison_manifest` | Yes | Versioned geometry-comparison manifest |
| Reconstruct six-plane hits | `reconstruct_hit_only_csv` | No | Hit CSV with event, plane, x_mm, y_mm |
| Build covariance maps | `covariance_maps` | No | Reconstructed hit features |
| Aggregate independent runs | `aggregate_seed_covariance_differences` | No | One target-minus-empty difference per seed group |
| Analyse matched hit runs | `analyze_hit_run_manifest` | No | Versioned hit-run manifest and raw CSV files |
| Pair geometry reports | `compare_ray_count_convergence` | No | Per-geometry convergence result objects |

## CLI commands

The current command set includes:

- `gyroidmcs --help`: command index and argument help.
- `gyroidmcs audit-stl`: boundary-topology tolerance-sweep report.
- `gyroidmcs select-budgeted-views`: fixed-total-exposure view allocation from training/held-out separation scans.
- `gyroidmcs trace-beam`: trace a declared beam sample through one STL.
- `gyroidmcs analyze-hits`: reconstruct a target and matched empty hit CSV.
- `gyroidmcs compare-geometries`: run the manifest-backed multi-STL comparison.
- `gyroidmcs analyze-runs`: run matched detector hit analysis from a run manifest.
- `gyroidmcs --version`: installed package version.

Check `gyroidmcs <command> --help` for the current exact arguments. CLI
outputs are JSON; use the schema identifiers and schemas in `schemas/`.

## Units and numerical conventions

- Geometry coordinates, tracker z positions, translations and material paths:
  millimetres (`mm`).
- Small transverse slopes and slope differences: milliradians (`mrad`) when
  stored in unit-bearing output fields.
- Covariance maps: squared units indicated in field names (`mm2`,
  `mrad2`, or mixed products).
- Confidence levels are probabilities strictly between zero and one.
- Seeds are non-negative integers; ray-count schedules are strictly
  increasing positive integers.
- Missing or undefined map values serialize as JSON `null`. A measured zero
  remains numerical zero.

## Dependency boundaries

NumPy and the Python standard library support the base hit-reconstruction,
manifest, covariance, provenance and paired-statistics workflows. VTK is
optional and is required for STL ray tracing and geometry-convergence jobs.
The development extra adds pytest, build, Ruff and JSON Schema validation;
none of those development dependencies are runtime requirements of the
installed base package.

## Evidence and limits

The evidence layers are distinct:

- `cad`: STL topology, straight-ray paths and geometric screening;
- `synthetic`: deterministic toy inputs used to test the software;
- `simulation`: output of a declared physical transport simulation;
- `measurement`: detector data with external run/calibration provenance.

The current detector reconstruction uses ordinary least squares and does not
reject outliers, correct alignment, smear hit resolution or unfold efficiency.
The covariance maps are descriptive hit-derived observables, not a validated
material classifier. CAD ray paths are not multiple-Coulomb-scattering
measurements. See the detector nuisance-model specification before adding
correction algorithms.

## Versioning

Input manifests, all six CLI report types and primary paired/convergence reports have versioned JSON Schemas. They
are shipped inside the wheel and can be loaded without relying on repository
paths:

```python
from importlib.resources import files

schema_dir = files("gyroidmcs.schemas")
hit_run_schema = schema_dir.joinpath(
    "gyroidmcs-hit-run-manifest-1.0.schema.json"
)
```

The returned resource is a Traversable; use its `read_text(encoding="utf-8")`
method to load JSON. All eleven schema files are shipped in the wheel. See
`docs/CLI_REFERENCE.md` for command/report details and
`docs/OUTPUT_SCHEMA_VERSIONING_POLICY.md` for compatibility rules. The API is
pre-alpha; do not assume an unversioned output or undocumented function is a
stable public contract.
