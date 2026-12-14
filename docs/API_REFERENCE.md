# GyroidMCS public API reference

**Package status:** pre-alpha 0.1.x development. Function signatures and report
schemas may change before a release candidate.

## Import surface

The package root exports the core configuration, tracer and comparison APIs:

- `BeamConfig`: beam sampling and tracker-plane configuration.
- `STLRayTracer`: optional-VTK STL ray tracer with all-at-once (`trace_beam`) and streaming (`iter_trace_beam`) beam interfaces.
- `analyze_hit_run_manifest`: hit-only matched target/empty run analysis.
- `scattering_width_summary`: whole-run central-68% projected scattering-width summary from hit-reconstructed tracks.
- `analyze_architecture_pitch_blocks`: blocked 2×2 network/sheet × 4/8 mm analysis using pre/post empty references and block-level Student-t intervals.
- `compare_ray_count_convergence`: paired comparison of already-computed
  per-geometry convergence reports.
- `run_ray_count_convergence`: nested multi-seed ray-count convergence.
- `run_ray_tolerance_sensitivity`: locator/deduplication tolerance sweep.
- `verify_provenance_record`: verify provenance metadata and supplied original input files by byte count and SHA-256.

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
| Trace STL rays | `STLRayTracer.trace_segment` | Yes | One finite CAD ray segment |
| Trace a beam | `STLRayTracer.trace_beam` | Yes | Materialized per-ray results for a complete beam |
| Stream a beam | `STLRayTracer.iter_trace_beam` | Yes | Ordered chunks; bounds additional result/path memory |
| Ray-count convergence | `run_ray_count_convergence` | Yes | CAD STL + nested ray-count schedule |
| Tolerance sensitivity | `run_ray_tolerance_sensitivity` | Yes | CAD STL + locator/dedup tolerance pairs |
| Compare geometries | `run_ray_comparison_manifest` | Yes | Versioned geometry-comparison manifest |
| Reconstruct six-plane hits | `reconstruct_hit_only_csv` | No | Hit CSV with event, plane, x_mm, y_mm |
| Build covariance maps | `covariance_maps` | No | Reconstructed hit features |
| Aggregate independent runs | `aggregate_seed_covariance_differences` | No | One target-minus-empty difference per seed group |
| Analyse matched hit runs | `analyze_hit_run_manifest` | No | Versioned hit-run manifest and raw CSV files |
| Summarize run scattering widths | `scattering_width_summary` | No | Reconstructed hit-only `TrackBatch` or `(n, 6)` feature array |
| Analyse blocked 2×2 factors | `analyze_architecture_pitch_blocks` | No | Independent blocks with pre/post empty and four target `TrackBatch` inputs |
| Pair geometry reports | `compare_ray_count_convergence` | No | Per-geometry convergence result objects |
| Verify provenance | `verify_provenance_record` | No | Provenance record plus label-to-file mapping |

## Blocked architecture/pitch analysis

The factorial analysis is a Python API, not a separate CLI command. Each
independent block contains an empty-reference run before and after the four
coupon runs, plus one hit-only reconstruction for each geometry:

```python
from gyroidmcs import analyze_architecture_pitch_blocks, reconstruct_hit_only_csv

def reconstruct(path):
    return reconstruct_hit_only_csv(
        path,
        plane_z_mm=(-75, -50, -25, 25, 50, 75),
        target_exit_z_mm=8.0,
        x_half_width_mm=8.0,
        y_half_width_mm=4.0,
    )

blocks = {
    "block_01": {
        "empty_pre": reconstruct("block_01/empty_pre.csv"),
        "empty_post": reconstruct("block_01/empty_post.csv"),
        "targets": {
            "network4": reconstruct("block_01/network4.csv"),
            "network8": reconstruct("block_01/network8.csv"),
            "sheet4": reconstruct("block_01/sheet4.csv"),
            "sheet8": reconstruct("block_01/sheet8.csv"),
        },
    },
    # Add at least one more independent block.
}

report = analyze_architecture_pitch_blocks(blocks, confidence_level=0.95)
```

The report calculates whole-run central-68% half-widths of reconstructed
`delta_theta_x` and `delta_theta_y`, the matched target-minus-empty
contrasts, and the architecture, pitch and interaction contrasts. Confidence
intervals use independent blocks—not individual tracks—as the statistical
unit. The same pre/post-averaged empty reference is applied to all four
coupon runs in a block and therefore cancels from the balanced factor
contrasts. Raw reconstruction audit records, including SHA-256 hashes when
`TrackBatch` objects are supplied, are retained in the report.

This output is a measured/simulated hit-domain summary depending on the
declared input evidence. It does not deconvolve intrinsic sample variance,
correct alignment/resolution/efficiency, or establish a validated classifier.
The report schema is
`gyroidmcs-factorial-hit-only-analysis-1.0.schema.json`.

## CLI commands

The current command set includes:

- `gyroidmcs --help`: command index and argument help.
- `gyroidmcs audit-stl`: boundary-topology tolerance-sweep report.
- `gyroidmcs select-budgeted-views`: fixed-total-exposure view allocation from training/held-out separation scans.
- `gyroidmcs trace-beam`: trace a declared beam sample through one STL.
- `gyroidmcs analyze-hits`: reconstruct a target and matched empty hit CSV.
- `gyroidmcs compare-geometries`: run the manifest-backed multi-STL comparison.
- `gyroidmcs analyze-runs`: run matched detector hit analysis from a run manifest.
- `gyroidmcs verify-provenance`: verify report provenance metadata and original input files.
- `gyroidmcs --version`: installed package version.

Check `gyroidmcs <command> --help` for the current exact arguments. CLI
outputs are JSON; use the schema identifiers and schemas in `schemas/`.

## Verify a provenance record

The verifier separates metadata validation from complete input verification. Map every recorded input label to the original file you have; a result without all original files is reported as partial rather than passed:

```python
from gyroidmcs import verify_provenance_record

result = verify_provenance_record(
    provenance_record,
    input_paths={
        "target_hits": "data/target.csv",
        "empty_hits": "data/empty.csv",
    },
)
assert result["fully_verified"]
```

The function checks the canonical configuration hash, input byte counts, input SHA-256 digests and evidence-layer metadata. This works with standard provenance records from geometry audits, hit-only analyses, matched `analyze-runs` batch reports and manifest-driven `compare-geometries` reports. Hash agreement establishes byte identity, not scientific validity.

## Stream large beam-tracing jobs

Use `iter_trace_beam` when you want to process path results incrementally
rather than retain every per-ray path object at once:

```python
from gyroidmcs import BeamConfig, generate_beam
from gyroidmcs.geometry.rays import STLRayTracer

beam = generate_beam(BeamConfig(n_rays=200_000, seed=42))
tracer = STLRayTracer.from_stl("sample.stl", centre_mm=(0.0, 0.0, 8.0))

path_sum_mm = 0.0
traced_rays = 0
for chunk in tracer.iter_trace_beam(beam, chunk_size=2_000):
    mask = chunk.traced_mask
    path_sum_mm += float(chunk.path_lengths_mm[mask].sum())
    traced_rays += int(mask.sum())

mean_path_mm = path_sum_mm / traced_rays if traced_rays else float("nan")
print(mean_path_mm, traced_rays)
```

Chunks preserve input order and the same acceptance semantics as
`trace_beam`: untraced rays have NaN path length and chord count -1; accepted
rays that miss the geometry have zero path and zero chords. Each chunk holds
at most `chunk_size` results. The original `BeamSample` arrays remain in
memory, so this bounds additional result/path memory rather than total
end-to-end process memory. Collecting all yielded chunks into a list defeats
the memory benefit. The API is deterministic for a fixed beam sample and
tracing configuration; its equality with the materialized API is regression
tested on a synthetic cube.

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

NumPy and SciPy support hit reconstruction, covariance maps, spatial-map
repeatability and the blocked factorial Student-t analysis. VTK is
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
method to load JSON. All twelve schema files are shipped in the wheel. See
`docs/CLI_REFERENCE.md` for command/report details and
`docs/OUTPUT_SCHEMA_VERSIONING_POLICY.md` for compatibility rules. The API is
pre-alpha; do not assume an unversioned output or undocumented function is a
stable public contract.
