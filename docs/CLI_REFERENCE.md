# GyroidMCS CLI reference

**Version:** 0.1.0 pre-alpha  
**Common output behavior:** every command writes indented JSON to stdout unless
`--output PATH` is supplied. Parent directories are created as needed.
Numerical calculations are unchanged by output destination.

Run `gyroidmcs --help` for the command list and
`gyroidmcs COMMAND --help` for the exact installed argument defaults.

## 1. `audit-stl`

Audit a binary STL boundary mesh over a coordinate-welding tolerance sweep.
No VTK is required.

```bash
gyroidmcs audit-stl geometry/sample.stl \
  --tolerances-mm 1e-7 1e-6 1e-5 1e-4 \
  --output reports/sample-topology.json
```

**Input:** one binary STL. The default tolerance list is defined by
`DEFAULT_WELD_TOLERANCES_MM`; the explicit list above is only an example.

**Report:** `gyroidmcs-stl-topology-audit-1.0`, with
`evidence_layer: cad`. Top-level provenance includes the STL path, byte
count, SHA-256, software version and the requested tolerance list. The
topology sweep includes component and boundary-edge diagnostics.

Interpret invariants as properties of the finite triangulated boundary
surface, not as direct solid/void Betti numbers. Genus is only meaningful for
components meeting the closed/orientable checks.

## 2. `select-budgeted-views`

Select a candidate view subset and allocate a fixed total track budget using
training/design separation rows, then evaluate the frozen choice on disjoint
held-out rows. No VTK is required.

```bash
gyroidmcs select-budgeted-views inputs/angle-scan.json \
  --candidate-views 2 \
  --output reports/budgeted-view-selection.json
```

The JSON input has an `orientations` object with `train` and `held_out`
arrays. Each row provides `tilt_x_deg`, `tilt_y_deg`, a `seed`, and
`pairwise_separation`; each geometry-pair entry contains a numeric
`combined_distance`. A normal-incidence `(0,0)` row is required as the
single-view baseline.

**Report:** `gyroidmcs-budgeted-view-selection-1.0`. Provenance includes the
input file name, byte count, SHA-256, software version and candidate-view
count. The report preserves training and held-out seed groups, selected
fractions, the normal-only baseline and held-out per-pair scores.

This is an allocation-aware screening objective. It assumes independent view
contributions whose squared standardized separation scales linearly with
track fraction. It is not detector accuracy or statistical power.

## 3. `analyze-hits`

Reconstruct one target hit CSV and one matched empty/reference hit CSV, then
calculate target-minus-empty covariance maps. No VTK is required.

```bash
gyroidmcs analyze-hits data/target.csv \
  --empty-csv data/empty.csv \
  --evidence-layer simulation \
  --nx 16 --ny 8 \
  --min-tracks-per-cell 10 \
  --output reports/hit-analysis.json
```

Required hit columns are `event`, `plane`, `x_mm` and `y_mm`. The
evidence layer must be declared as `simulation` or `measurement`. The
six-plane reconstruction uses ordinary least-squares line fits. It skips
incomplete events, applies the declared duplicate policy and does not reject
outliers or apply calibration corrections.

**Report:** `gyroidmcs-hit-only-analysis-1.0`. Provenance records the target
and empty input hashes, declared evidence layer, software version,
reconstruction/map configuration and ignored truth/CAD columns.

Covariance maps are descriptive observables, not a validated material
classifier. For multi-seed work, use `analyze-runs` so run identity and
independent seed groups are preserved.

## 4. `trace-beam`

Generate a deterministic beam and trace straight rays through one STL. VTK
is required.

```bash
gyroidmcs trace-beam geometry/sample.stl \
  --n-rays 20000 --seed 202612801 \
  --profile elsa_gaussian \
  --sigma-x-mm 4 --sigma-y-mm 2 \
  --map-x-half-width-mm 8 --map-y-half-width-mm 4 \
  --nx 16 --ny 8 \
  --output reports/sample-ray-map.json
```

The alternative `uniform_disk` profile uses `--disk-radius-mm`. Optional
sample tilts use `--tilt-x-deg` and `--tilt-y-deg`. By default, rays
failing the idealized tracker acceptance are excluded; use
`--include-tracker-rejected` to trace all generated rays.

**Report:** `gyroidmcs-straight-ray-beam-analysis-1.0`, with
`evidence_layer: cad`. Provenance records the STL hash, beam seed/config,
in-memory sample transform, locator/de-duplication tolerances, map settings
and software version.

This is straight-ray CAD analysis. It does not simulate multiple Coulomb
scattering, energy loss, detector response or Geant4 transport.

## 5. `compare-geometries`

Run nested ray-count convergence for multiple STL geometries using common
beam draws and paired seed comparisons. VTK is required.

```bash
gyroidmcs compare-geometries configs/comparison.json \
  --output reports/paired-geometry-comparison.json
```

The manifest schema is
`gyroidmcs-ray-comparison-manifest-1.0`; STL paths are resolved relative to
the manifest file. It records the beam configuration, ray-count schedule,
replicate count/base seed, tracker acceptance policy, tolerances and each
geometry's centre/rotation/translation.

**Report:** `gyroidmcs-ray-comparison-batch-1.0`, with
`evidence_layer: cad`. The provenance block records manifest hash and
configuration, software version, and per-geometry source STL hashes and
transforms. It embeds versioned per-geometry convergence results and paired
geometry-A-minus-geometry-B comparisons.

The confidence intervals quantify between-seed variability only. A
confidence interval containing zero does not prove geometric equivalence.

## 6. `analyze-runs`

Analyse multiple target/empty hit-run pairs while preserving run identity and
aggregating at the independent seed-group level. No VTK is required.

```bash
gyroidmcs analyze-runs configs/detector-runs.json \
  --output reports/detector-run-analysis.json
```

The manifest schema is `gyroidmcs-hit-run-manifest-1.0`. Every target run
must reference its own empty-reference run; each pair must share the same
seed-group label and canonical acquisition-configuration hash. Every sample
requires at least two independent seed groups. The manifest declares
`synthetic`, `simulation` or `measurement`; the program records rather
than independently proves that declaration.

**Report:** `gyroidmcs-hit-run-batch-analysis-1.0`. Provenance includes
manifest hash, software version, all target/empty run IDs, raw-hit hashes,
configuration hashes, pair mappings and reconstruction column restrictions.
Each run pair is reconstructed independently; only the per-seed differences
are aggregated with equal seed weight and whole-seed bootstrap intervals.

## 7. `verify-provenance`

Verify a provenance block embedded in an analysis report, or a standalone provenance JSON file. Original input bytes are checked only when their paths are explicitly supplied:

```bash
gyroidmcs verify-provenance reports/hit-analysis.json \
  --input target_hits=data/target.csv \
  --input empty_hits=data/empty.csv \
  --output reports/provenance-verification.json
```

The labels after `--input` must match keys in the provenance record. A full pass requires every recorded input to be supplied and match both byte count and SHA-256. Missing files, changed files, unknown labels or inconsistent metadata produce a non-zero exit status. If files are not supplied, the result is `partial`, never a full pass.
For `analyze-runs` reports, supply `manifest=PATH` and one
`run:<run_id>=PATH` argument for every raw hit CSV. For
`compare-geometries`, supply `manifest=PATH` and one
`geometry:<name>=PATH` argument for each STL. `select-budgeted-views` uses
`evidence_layer: "unspecified"` when the source scan does not declare its
evidence origin; this is an explicit absence of a label, not a claim that the
input is CAD, simulation or measurement.

**Report:** `gyroidmcs-provenance-verification-1.0`. The report separates metadata errors from input-integrity errors. A passing hash check does not validate the scientific model or interpretation.

## 8. Provenance and schema access

All report-producing commands expose a report schema identifier and
`software_version`. Where relevant, provenance records input file names,
byte counts, SHA-256 hashes, configurations, seed groups and evidence layers.
Reports distinguish undefined values (`null`) from measured zeros.

All fourteen Draft 2020-12 schemas are shipped in the wheel under
`gyroidmcs.schemas`. Load a schema using the installed package resources:

```python
from importlib.resources import files

schema = files("gyroidmcs.schemas").joinpath(
    "gyroidmcs-budgeted-view-selection-1.0.schema.json"
)
text = schema.read_text(encoding="utf-8")
```

See the [standard provenance-record schema](../schemas/gyroidmcs-provenance-1.0.schema.json) and [output-schema versioning policy](./OUTPUT_SCHEMA_VERSIONING_POLICY.md)
for compatibility and migration rules, and the
[detector nuisance-model specification](./DETECTOR_NUISANCE_MODEL_SPEC.md)
for the current limits on alignment, resolution, efficiency and outlier
corrections.
