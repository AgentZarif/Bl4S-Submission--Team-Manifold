# Output schema and compatibility policy

**Status:** 0.1.x development policy; not yet a promise of long-term stable API.

## 1. Every machine-readable report

Every report must include:

- a stable schema identifier such as `gyroidmcs-hit-run-batch-analysis-1.0`;
- an explicit evidence layer (`cad`, `synthetic`, `simulation`, `measurement`, or a documented mixed layer) whenever the report represents such evidence; derived design/optimization reports may omit a top-level layer when their source layer is not declared, but must preserve input hashes and must not invent one;
- input SHA-256 hashes and a canonical configuration hash where inputs/configuration exist;
- units in field names or an accompanying units object;
- clear distinctions between missing/undefined values and measured numerical zero;
- interpretation limits stating which physical or statistical claims the report does not support.

JSON output must not contain NaN or Infinity. Undefined statistics and masked map cells serialize as `null`. A zero remains zero.

## 2. Current input schemas

The following Draft 2020-12 JSON Schemas describe the public manifest structures:

- `schemas/gyroidmcs-ray-comparison-manifest-1.0.schema.json`
- `schemas/gyroidmcs-hit-run-manifest-1.0.schema.json`

The runtime validators remain authoritative for relational constraints that ordinary JSON Schema does not conveniently express, including unique run IDs, unique raw-file hashes, monotonic ray-count schedules, one-to-one target/empty matching, seed-group compatibility, and per-sample replicate counts. A document passing JSON Schema validation is not automatically a scientifically valid experiment.

## 3. Current output report schemas

The following reports have versioned Draft 2020-12 JSON Schemas:

- `gyroidmcs-hit-run-batch-analysis-1.0`
- `gyroidmcs-ray-comparison-batch-1.0`
- `gyroidmcs-paired-ray-convergence-comparison-1.0`
- `gyroidmcs-ray-count-convergence-1.0`
- `gyroidmcs-ray-tolerance-sensitivity-1.0`
- `gyroidmcs-stl-topology-audit-1.0`
- `gyroidmcs-budgeted-view-selection-1.0`
- `gyroidmcs-hit-only-analysis-1.0`
- `gyroidmcs-straight-ray-beam-analysis-1.0`
- `gyroidmcs-factorial-hit-only-analysis-1.0`
- `gyroidmcs-provenance-verification-1.0`

Together with the two manifest schemas and the standard provenance-record
schema (`gyroidmcs-provenance-1.0`), these are fourteen Draft 2020-12
documents shipped inside the wheel as `gyroidmcs.schemas`. CI checks
schema validity, repository/package byte equality, and the actual
`audit-stl`, `select-budgeted-views`, `analyze-hits`, `trace-beam`,
`compare-geometries`, `analyze-runs` and `verify-provenance` report payloads.
All data-producing CLI commands now emit the standard provenance-record
format; an undeclared source layer is recorded as `unspecified`, never guessed.

Some nested diagnostic/audit objects intentionally permit additive fields;
their core units, estimator semantics, hashes, pairing and report identifiers
remain constrained. The manifest runtime validators also enforce relational
constraints beyond JSON Schema.

## 4. Versioning rules

Schema identifiers use `<report-name>-<major>.<minor>`.

**Compatible minor increment** is appropriate when adding optional fields that do not change existing field meanings, units, aggregation rules, ordering, or interpretation. Readers must tolerate unknown optional fields.

**Major increment** is required for any of the following:

- removing or renaming a field;
- changing a field's unit or coordinate convention;
- changing estimator definitions, normalization, sign convention or seed-weighting;
- changing missing-value semantics;
- changing which inputs are eligible to enter a metric;
- changing run-pairing or uncertainty semantics;
- changing the scientific interpretation of an existing field.

A numerical bug fix that changes existing output values must be documented in release notes and evaluated for a major schema increment if users could interpret the old and new values as the same quantity.

Input manifests are validated against an explicit schema identifier. New validators must not silently reinterpret an older manifest version. Add a migration function or a clearly versioned new schema when semantics change.

## 5. Compatibility and migration

- Keep a small fixture for every released schema version.
- Test that each fixture is accepted by the versioned reader and that output preserves its declared schema ID.
- Never relabel old output by merely changing its schema string.
- Include software version, manifest hash, raw-input hashes and configuration hash in archived reports.
- When a field is deprecated, retain it for at least one minor cycle, emit a warning, and document the replacement before removal in a major version.
- Keep unit-bearing field names explicit (for example, `mean_material_path_mm` and `mean_chord_count`).

## 6. Current limitations

The 0.1.0 package is pre-alpha. Public field names and report semantics can still evolve before 0.1.x. All current CLI report types now have schema identifiers and schema documents; further schema changes require versioned fixtures and migration notes. Do not tag a stable release or publish to PyPI until external clean-environment reproduction and the remaining release gates are complete.
