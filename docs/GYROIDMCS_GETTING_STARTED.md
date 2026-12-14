# GyroidMCS 0.1.0 — getting started

GyroidMCS is an early-stage research library. Version 0.1.0 contains binary STL boundary auditing, deterministic beam sampling, optional VTK chord tracing and convergence, fixed-total-exposure view allocation, matched multi-run hit-only reconstruction, covariance maps and provenance records. It does not execute Geant4 transport or claim validated material classification.

## Requirements

- Python 3.10 or newer;
- NumPy and SciPy (installed automatically);
- VTK is optional and is not required by the 0.1.0 core.

## Install from the repository

From the repository root:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

On Windows PowerShell, activate the environment with:

    .venv\Scripts\Activate.ps1

## Audit a binary STL

    gyroidmcs audit-stl path/to/sample.stl

The command prints a JSON report. To save it:

    gyroidmcs audit-stl path/to/sample.stl --output results/topology.json

The default weld-tolerance sweep is 1e-7, 1e-6, 1e-5 and 1e-4 mm. These tolerances control coordinate-grid vertex welding and must be reported with the results.

The report includes:
- file SHA-256;
- triangle, vertex and edge counts;
- boundary and non-manifold edge counts;
- orientation mismatch and degenerate-face checks;
- connected surface components;
- Euler characteristic;
- genus only where the closed/orientable/integral checks pass;
- a discrete topology-signature stability check across the tolerance sweep.

These are properties of the finite triangulated boundary surface. They are not automatically Betti numbers of the enclosed solid and void phases.

## Optional VTK ray tracing

Install the optional VTK dependency:

    python -m pip install -e ".[ray-tracing]"

The ray tracer keeps the source STL unchanged and applies any requested rigid
rotation/translation to an in-memory copy:

    import numpy as np
    from gyroidmcs.geometry.rays import STLRayTracer

    tracer = STLRayTracer.from_stl(
        "sample.stl",
        centre_mm=(0.0, 0.0, 8.0),
        translation_mm=(0.0, 0.0, 0.0),
        rotation=np.eye(3),
    )
    result = tracer.trace_segment(
        start_mm=(0.0, 0.0, -20.0),
        end_mm=(0.0, 0.0, 20.0),
    )
    print(result.total_path_mm, result.chord_count)

The returned object contains every paired material chord and its length. If
the deduplicated surface intersections are odd, the tracer raises
OddIntersectionError rather than discarding the ray or silently assigning a
zero path. The default coordinate de-duplication tolerance is 1e-6 mm; report
and test the tolerance whenever using this function in scientific results.

## Trace a generated beam through an STL

With the optional VTK backend installed, trace a full generated beam while
preserving ray order and the idealized tracker acceptance mask:

    from gyroidmcs import BeamConfig, generate_beam
    from gyroidmcs.geometry.rays import STLRayTracer

    beam = generate_beam(
        BeamConfig(
            n_rays=20_000,
            seed=202612801,
            profile="elsa_gaussian",
            sigma_x_mm=4.0,
            sigma_y_mm=2.0,
        )
    )
    tracer = STLRayTracer.from_stl(
        "sample.stl",
        centre_mm=(0.0, 0.0, 8.0),
    )
    batch = tracer.trace_beam(beam, accepted_only=True)

    print(batch.traced_count)
    print(batch.path_lengths_mm)
    print(batch.chord_counts)

Rays excluded by the idealized acceptance mask retain their original indices:
their path lengths are NaN, their chord counts are -1, and their per-ray path
record is None. Accepted rays that miss the material have path length 0 and
chord count 0. These cases must not be merged when calculating sample
statistics.

The batch tracer follows straight rays through the supplied surface. It does
not simulate multiple scattering, energy loss or detector response. The ray
intersection helper also rejects supplied points that are off the requested
line or outside the finite segment by more than the declared de-duplication
tolerance. BeamConfig rejects non-finite settings and requires the six tracker
planes to be ordered with three planes upstream and three downstream of the target.

## Stream beam ray results in bounded chunks

The all-at-once `trace_beam` API returns every per-ray path object. For a
large beam, use the iterator and process each chunk before requesting the next:

    path_sum_mm = 0.0
    traced_rays = 0
    for chunk in tracer.iter_trace_beam(beam, chunk_size=2000):
        mask = chunk.traced_mask
        path_sum_mm += float(chunk.path_lengths_mm[mask].sum())
        traced_rays += int(mask.sum())

    mean_path_mm = path_sum_mm / traced_rays if traced_rays else float("nan")

The iterator preserves beam order, accepted/untraced placeholders and the same
per-ray path values as `trace_beam`. Its extra path/result memory is bounded
by the requested chunk size. The original `BeamSample` arrays remain in
memory; collecting every chunk into a list also removes the memory benefit.
The chunked-versus-materialized result comparison is tested on a synthetic
cube. This is a memory-management feature, not a different geometry or
transport model.

## Trace a beam and export spatial CAD path/chord maps

With VTK installed, run the complete straight-ray CAD workflow from the CLI:

    gyroidmcs trace-beam path/to/sample.stl \
      --n-rays 20000 \
      --seed 202612801 \
      --profile elsa_gaussian \
      --sigma-x-mm 4 \
      --sigma-y-mm 2 \
      --map-x-half-width-mm 8 \
      --map-y-half-width-mm 4 \
      --nx 16 \
      --ny 8 \
      --min-rays-per-cell 10 \
      --output reports/path-map.json

Use --profile uniform_disk and --disk-radius-mm for a disk source. Beam
divergences are configurable with --divergence-x-mrad and
--divergence-y-mrad. Optional sample tilts can be passed with --tilt-x-deg
and --tilt-y-deg; the documented convention applies x rotation followed by
y rotation to column-vector coordinates, in memory only.

The JSON output includes the input STL hash, beam seed and settings, sample
transform, locator/de-duplication tolerances, global path/chord summaries,
cellwise mean path and chord-count maps, Monte Carlo standard errors,
material-hit fractions and occupancy counts.

**Zero-path trajectories are included** in global and cell statistics.
Tracker-rejected rays are excluded by default; pass
--include-tracker-rejected to trace them as well. Untraced rays are never
relabelled as zero-material paths.

The reported standard errors describe Monte Carlo ray-sampling variability
only. They do not include mesh discretization, material properties, detector
response, alignment or Geant4 transport uncertainty. The result is a CAD
geometric predictor, not a simulated MCS observable or measured detector map.

## Compare multiple STL geometries from one manifest

For a paired comparison, create a JSON manifest. All STL paths are resolved
relative to the manifest file, so the manifest and its geometry files can be
moved together:

    {
      "schema": "gyroidmcs-ray-comparison-manifest-1.0",
      "beam_configuration": {
        "profile": "uniform_disk",
        "disk_radius_mm": 0.5,
        "divergence_x_mrad": 0.0,
        "divergence_y_mrad": 0.0
      },
      "ray_count_schedule": [5000, 10000, 20000],
      "n_replicates": 5,
      "base_seed": 202612801,
      "accepted_only": true,
      "locator_tolerance_mm": 1e-9,
      "dedup_tolerance_mm": 1e-6,
      "confidence_level": 0.95,
      "geometries": [
        {
          "name": "network_4mm",
          "stl": "../geometry/network_4mm.stl",
          "centre_mm": [0.0, 0.0, 8.0]
        },
        {
          "name": "sheet_4mm",
          "stl": "../geometry/sheet_4mm.stl",
          "centre_mm": [0.0, 0.0, 8.0]
        }
      ]
    }

The beam-configuration object accepts the fields of `BeamConfig`, except
`n_rays` and `seed` are derived from the maximum requested ray count and
`base_seed`. When supplied explicitly, those two fields must agree with the
manifest-level values. Each geometry requires a unique name, an STL path and
a three-coordinate `centre_mm`; optional `rotation` and `translation_mm`
apply a rigid transform in memory without changing the source STL.

Run the analysis with VTK installed:

    gyroidmcs compare-geometries configs/comparison.json \
      --output reports/paired-geometry-comparison.json

The report contains a SHA-256 for the manifest and each STL, the exact beam
configuration, seed schedule, per-geometry nested convergence curves, and
all pairwise geometry-A-minus-geometry-B comparisons. Identical beam draws
are reused for matching replicate seeds across geometries; the paired
Student-t intervals quantify between-seed variability only.

Before interpreting a result, check the recorded tolerance settings and
confirm that each STL represents the intended geometry. The workflow is
strictly straight-ray CAD analysis: it does not model multiple Coulomb
scattering, detector response, or physical material identification. A
confidence interval containing zero is not proof that two geometries are
equivalent. It only reports uncertainty in the paired CAD summary difference.

## Verify an analysis provenance record

A provenance block records input hashes without storing machine-specific absolute paths. Verify it later by mapping recorded input labels to local copies of the original files:

```bash
gyroidmcs verify-provenance reports/analysis.json \
  --input geometry=geometry/sample.stl \
  --input detector_hits=data/hits.csv \
  --output reports/provenance-check.json
```

A full pass requires every recorded input. If some files are unavailable, the result is partial. Changed or missing files cause a non-zero exit status. This checks byte identity and metadata consistency; it does not establish that the physical model or scientific interpretation is correct.

## Python API

    from gyroidmcs import audit_stl

    report = audit_stl(
        "path/to/sample.stl",
        tolerances_mm=(1e-7, 1e-6, 1e-5, 1e-4),
    )
    print(report["sha256"])
    print(report["topology_signature_stable_across_tolerance_sweep"])

## Generate a reproducible beam sample

    from gyroidmcs import BeamConfig, generate_beam

    config = BeamConfig(
        n_rays=20_000,
        seed=202612801,
        profile="elsa_gaussian",
        sigma_x_mm=4.0,
        sigma_y_mm=2.0,
    )
    beam = generate_beam(config)
    print(beam.nominal_tracker_acceptance.mean())

The tracker-acceptance flag is an idealized unscattered straight-line geometry screen. It is not a full detector efficiency model.

## Select views under a fixed total track budget

The budget-aware selector accepts per-view geometry-pair separation scores for a training/design seed and a separate held-out seed. It chooses a candidate view subset and track fractions whose sum is one, maximizing the worst geometry-pair score on training rows only. The frozen view allocation is then evaluated on the held-out rows. If an additional view does not improve the limiting pair, the optimizer may assign it zero tracks.

The screening combination assumes independent view information and that squared standardized separation scales linearly with allocated tracks. This is not detector accuracy or a statistical power estimate; it must be checked against a physical transport/detector model. See tests/package/test_budget.py and the project plan.

## Allocate a fixed total track budget across views

The CLI can replay a CAD angle-scan JSON containing training and held-out
orientation rows:

    gyroidmcs select-budgeted-views angle_scan.json \
      --candidate-views 2 \
      --output budgeted_design.json

The optimizer selects a subset and track fractions using training/design rows
only. It evaluates the frozen allocation on disjoint held-out seeds. The
fractions sum to one, so the result compares view combinations at fixed total
exposure. An added view may receive zero tracks if it does not help the
worst-case geometry pair.

The score assumes independent view information and that squared standardized
separation scales linearly with allocated tracks. It is an experimental-design
screening model, not detector accuracy, a statistical power calculation or a
validated physical MCS prediction. Detector-level validation is still required.

## Analyze hit-only detector data

Use the CLI to reconstruct six-plane tracks from a target sample and a matched
empty/reference file, then calculate per-cell covariance differences:

    gyroidmcs analyze-hits target_hits.csv \
      --empty-csv empty_hits.csv \
      --evidence-layer simulation \
      --min-tracks-per-cell 10 \
      --output reports/hit-analysis.json

For measured tracker data, declare `--evidence-layer measurement` instead.
The label is an explicit user declaration; GyroidMCS does not infer whether a
file is simulated or measured.

The input CSVs must contain `event`, `plane`, `x_mm` and `y_mm`. Only
these four columns are used for reconstruction. Other columns, including
truth-angle and CAD-path fields, are ignored. Duplicate event/plane rows are
errors by default; `--duplicate-policy first` is available only as an explicit
alternative and is recorded in the audit.

The JSON report includes input hashes, configuration hash, evidence-layer
label, reconstruction audit, occupancy maps, target and empty covariance
maps, and target-minus-empty maps. Cells with insufficient tracks are
represented as JSON `null`, not as zero.

The routine uses ordinary least-squares upstream/downstream straight-line fits
and computes exit displacement and angle changes. It does not apply robust
outlier rejection: an anomalous hit can influence the fitted track, and the
audit explicitly records `outlier_rejection_applied: false`. It also does not
infer the sample material, correct a detector alignment model, or prove that a
simulated distribution matches a physical beam. See
[the detector nuisance-model specification](./DETECTOR_NUISANCE_MODEL_SPEC.md)
for the mathematical requirements before alignment, resolution or efficiency
corrections are implemented.

## Aggregate covariance maps across independent seeds

For repeated target-minus-empty runs, retain one `CovarianceDifference` per
independent seed group and aggregate them:

    from gyroidmcs import aggregate_seed_covariance_differences

    aggregate = aggregate_seed_covariance_differences(
        {
            "seed-01": difference_seed_01,
            "seed-02": difference_seed_02,
            "seed-03": difference_seed_03,
        },
        bootstrap_replicates=2000,
        confidence_level=0.95,
        seed=20261211,
    )

The result contains equal-seed mean and median maps, per-cell percentile
intervals, and a map of how many seed groups contributed to each cell. The
bootstrap resamples whole seed groups with a shared resample-index matrix across
all cells and metrics. It does not resample individual tracks or treat the map
cells as independent observations.

At least two independent seed groups are required. Intervals based on only two
or three seed groups are exploratory and should not be advertised as precise
population-coverage intervals. They quantify between-seed variability only;
they do not include uncertainty in alignment, detector response, physics lists,
material properties or beam conditions.

## Run tests

    python -m pytest

## Current limitations

- Only binary STL is accepted by the core mesh reader.
- Topology is computed on the triangulated boundary surface.
- No volumetric solid/void Betti-number calculation is implemented yet.
- VTK ray tracing is an optional extra; Geant4 transport is not implemented in the package yet.
- Hit-only track reconstruction and covariance maps are implemented; a validated detector classifier is not.
- Existing benchmark geometries/data have not automatically been relicensed for redistribution.

Please report bugs with the input file hash, package version, Python version, operating system and a minimal reproducible example. Do not attach confidential or restricted experimental data to public issues.


## Nested ray-count convergence across independent seeds

The VTK-backed API can estimate how CAD path/chord summaries change as the ray count increases, while separating within-beam ray variation from between-seed Monte Carlo variation:

```python
from gyroidmcs import BeamConfig
from gyroidmcs.geometry.rays import STLRayTracer
from gyroidmcs.geometry.ray_convergence import run_ray_count_convergence

tracer = STLRayTracer.from_stl(
    "sample.stl",
    centre_mm=(0.0, 0.0, 8.0),
)
config = BeamConfig(
    n_rays=4096,  # replaced by the largest requested prefix
    seed=202612801,
    profile="elsa_gaussian",
    sigma_x_mm=4.0,
    sigma_y_mm=2.0,
)
result = run_ray_count_convergence(
    tracer,
    config,
    ray_counts=(512, 1024, 2048, 4096),
    n_replicates=5,
    base_seed=202612801,
    accepted_only=True,
)
```

Each replicate generates and traces one beam at the maximum requested size. Smaller ray counts use prefixes of that same beam, so the convergence points are nested and correlated. Independent replicate seeds are used to estimate between-seed standard deviations, standard errors and Student-t intervals.

For paired comparisons across multiple geometries, call the function for each geometry using the same beam configuration, ray-count schedule, replicate count and base seed. This reuses common beam phase-space draws across geometries.

The intervals quantify between-seed Monte Carlo variability only. They do not include mesh discretization, material, beam-model, detector-response or Geant4 uncertainty. This is straight-ray CAD analysis, not MCS transport. No universal convergence threshold is imposed: select and justify a tolerance for the observable and scientific purpose.


## Paired comparison across geometries

When you run `run_ray_count_convergence` separately for several STL files with identical beam settings, ray-count schedules, replicate counts and base seeds, compare them with paired seed-level differences:

```python
from gyroidmcs import compare_ray_count_convergence

comparison = compare_ray_count_convergence(
    {
        "network_4mm": network4_convergence,
        "sheet_4mm": sheet4_convergence,
        "network_8mm": network8_convergence,
        "sheet_8mm": sheet8_convergence,
    },
    confidence_level=0.95,
)
```

For every geometry pair, ray count and metric, the output reports the mean paired difference, between-seed standard deviation, standard error and Student-t interval. The sign convention is geometry A minus geometry B.

The function checks that the input reports share their ray-count schedule, replicate seeds, beam configuration, acceptance setting and ray tolerances. It cannot prove that the original calls used identical beam phase-space draws; the researcher must ensure common random numbers were actually used. Intervals describe between-seed variability of paired CAD differences, not detector performance or physical-model uncertainty.


## Ray-intersection tolerance sensitivity

Use this analysis to check whether straight-ray path/chord summaries are stable under different VTK line-locator and surface-intersection de-duplication tolerances. It evaluates every tolerance pair on the same generated rays within each seed replicate and reports odd-intersection failures instead of silently discarding them.

```python
from gyroidmcs import BeamConfig, run_ray_tolerance_sensitivity
from gyroidmcs.geometry.rays import STLRayTracer

tracer = STLRayTracer.from_stl(
    "sample.stl",
    centre_mm=(0.0, 0.0, 8.0),
)
config = BeamConfig(
    n_rays=5000,
    seed=202612901,
    profile="elsa_gaussian",
    sigma_x_mm=4.0,
    sigma_y_mm=2.0,
)

report = run_ray_tolerance_sensitivity(
    tracer,
    config,
    tolerance_pairs=(
        (1e-9, 1e-5),
        (1e-9, 1e-6),
        (1e-9, 1e-7),
    ),
    n_replicates=5,
    base_seed=202612901,
)
```

Each pair is `(locator_tolerance_mm, dedup_tolerance_mm)`. The first pair is the reference for paired per-seed differences. Outputs include valid-ray fractions, odd-intersection fractions, mean/median/95th-percentile path lengths, mean chord count, between-seed intervals and paired differences.

The tool counts odd-intersection failures separately. Path summaries are calculated only from valid traced rays, while the failure fraction remains visible. It does not silently relabel a failed ray as a zero-material trajectory. A lower de-duplication tolerance is not automatically better: compare both the failure rate and the stability of path/chord distributions, and inspect failed ray indices when needed.

This is a numerical straight-ray CAD sensitivity test. It does not weld vertices, re-mesh the STL, establish the true topology of a physical sample, simulate multiple scattering, or validate detector classification. The tolerance sweep can be computationally expensive because rays are traced at every tolerance pair and seed.


## Batch analyse matched detector runs

Use `analyze-runs` when there are multiple target-sample runs and matched
empty-reference runs. A target entry must name its empty run explicitly.
Each pair must use the same `seed_group` and exactly the same declared
`acquisition_configuration`; the runner hashes that configuration and both
raw hit files. An empty-reference run can be matched to only one target run.

A minimal manifest has this structure:

    {
      "schema": "gyroidmcs-hit-run-manifest-1.0",
      "evidence_layer": "simulation",
      "analysis_configuration": {
        "nx": 16,
        "ny": 8,
        "min_tracks_per_cell": 10,
        "bootstrap_replicates": 2000,
        "confidence_level": 0.95,
        "bootstrap_seed": 20261211
      },
      "runs": [
        {
          "run_id": "network4-g1-target",
          "sample_id": "network4",
          "seed_group": "g1",
          "role": "target",
          "hits_csv": "data/network4-g1.csv",
          "empty_reference_run_id": "g1-empty",
          "acquisition_configuration": {
            "beam_energy_GeV": 3.2,
            "tracker_configuration": "six-plane-v1"
          }
        },
        {
          "run_id": "g1-empty",
          "sample_id": "empty",
          "seed_group": "g1",
          "role": "empty_reference",
          "hits_csv": "data/g1-empty.csv",
          "acquisition_configuration": {
            "beam_energy_GeV": 3.2,
            "tracker_configuration": "six-plane-v1"
          }
        },
        {
          "run_id": "network4-g2-target",
          "sample_id": "network4",
          "seed_group": "g2",
          "role": "target",
          "hits_csv": "data/network4-g2.csv",
          "empty_reference_run_id": "g2-empty",
          "acquisition_configuration": {
            "beam_energy_GeV": 3.2,
            "tracker_configuration": "six-plane-v1"
          }
        },
        {
          "run_id": "g2-empty",
          "sample_id": "empty",
          "seed_group": "g2",
          "role": "empty_reference",
          "hits_csv": "data/g2-empty.csv",
          "acquisition_configuration": {
            "beam_energy_GeV": 3.2,
            "tracker_configuration": "six-plane-v1"
          }
        }
      ]
    }

All hit-file paths are resolved relative to the manifest. The evidence layer
must be declared as `synthetic`, `simulation` or `measurement`; it is recorded,
not inferred. Every run needs a unique ID, file and raw-file hash. Every target
must have its own empty reference, and each sample needs at least two
independent seed groups before aggregation.

Run the batch analysis with:

    gyroidmcs analyze-runs configs/detector-runs.json \
      --output reports/detector-run-analysis.json

The report keeps each target/empty reconstruction and covariance difference
separate, then aggregates the per-seed difference maps with equal seed weight
and whole-seed bootstrap intervals. Tracks are never pooled across runs.
Only `event`, `plane`, `x_mm` and `y_mm` are used for reconstruction;
truth-angle and CAD-path columns are ignored.

The acquisition-configuration hash checks only that the metadata declared in
the manifest is identical within a pair. It does not prove the hardware used
those settings. Likewise, declaring `measurement` does not independently
establish that a file contains physical measurements. Preserve run logs,
calibration records and facility metadata alongside the CSV files.


## Manifest JSON Schemas and compatibility

The versioned input-manifest schemas are available at:

- `schemas/gyroidmcs-ray-comparison-manifest-1.0.schema.json`
- `schemas/gyroidmcs-hit-run-manifest-1.0.schema.json`


Output report schemas are available for the CLI and primary analysis workflows:

- `schemas/gyroidmcs-hit-run-batch-analysis-1.0.schema.json`
- `schemas/gyroidmcs-ray-comparison-batch-1.0.schema.json`
- `schemas/gyroidmcs-paired-ray-convergence-comparison-1.0.schema.json`
- `schemas/gyroidmcs-ray-count-convergence-1.0.schema.json`
- `schemas/gyroidmcs-ray-tolerance-sensitivity-1.0.schema.json`
- `schemas/gyroidmcs-stl-topology-audit-1.0.schema.json`
- `schemas/gyroidmcs-budgeted-view-selection-1.0.schema.json`
- `schemas/gyroidmcs-hit-only-analysis-1.0.schema.json`
- `schemas/gyroidmcs-straight-ray-beam-analysis-1.0.schema.json`
- `schemas/gyroidmcs-factorial-hit-only-analysis-1.0.schema.json`
- `schemas/gyroidmcs-provenance-verification-1.0.schema.json`
- `schemas/gyroidmcs-provenance-1.0.schema.json`

CI validates representative data-producing CLI reports, checks schema
validity, and confirms that repository schemas match the packaged copies.

All fourteen schema files are also shipped in the installed wheel as the
`gyroidmcs.schemas` package. Load them with `importlib.resources.files("gyroidmcs.schemas")`;
do not depend on a repository-root `schemas/` path. The Python development
extra installs `jsonschema` so the repository tests validate the schema
documents and checked-in examples. The runtime CLI also
performs additional cross-record checks (unique IDs and hashes, strictly
increasing ray schedules, one-to-one target/empty pairing and matching seed
groups) that cannot be expressed by these schemas alone. Read
[the output-schema versioning policy](./OUTPUT_SCHEMA_VERSIONING_POLICY.md)
before consuming reports in downstream automation.


An editable JSON file is also included at
`examples/geometry_comparison_manifest.template.json`. Replace its two
placeholder STL paths and adjust the beam and geometry transforms before
running it. The matching machine-readable schema is
`schemas/gyroidmcs-ray-comparison-manifest-1.0.schema.json`.


A complete generated-STL example is available in
[examples/geometry_comparison](../examples/geometry_comparison/README.md). It
generates two closed binary boxes and checks their paired CAD path difference.

See the [public API reference](./API_REFERENCE.md) for import paths, CLI commands, units and dependency boundaries.

See the [CLI reference](./CLI_REFERENCE.md) for every data-producing command, its input format, report schema and provenance fields.
