# Changelog

All notable GyroidMCS package changes are recorded here.

## Unreleased

- Reject non-Boolean `nominal_tracker_acceptance` arrays in both full and chunked ray tracing, preventing silent truthiness conversion of malformed masks such as NaN.
- Add numerical regression tests for near-grazing sphere chords, disconnected closed components, and near-coincident crossings above/below the de-duplication threshold.
- Add scale-equivariance checks for analytic sphere chords at 0.1×, 1×, and 10× geometry scale with proportionally scaled tolerances.

- Add `STLRayTracer.iter_trace_beam`, an ordered chunk iterator that bounds additional per-ray path/result memory while preserving the materialized `trace_beam` outputs and acceptance-mask semantics. Add chunked-versus-materialized regression tests and usage documentation.
- Standardize provenance for every data-producing CLI workflow, including matched detector-run analysis, manifest-backed geometry comparison and fixed-budget view selection. Add the standard provenance-record schema and preserve undeclared input evidence as `unspecified`.

- Add a public provenance verifier for canonical configuration hashes and original input byte counts/SHA-256 digests, with explicit partial status when inputs are unavailable.
- Add the `verify-provenance` CLI command, a versioned verification-report schema, tamper-detection tests, user documentation and `CITATION.cff` software-citation metadata.

- Add a public hit-only blocked factorial analysis for central-68% scattering widths, matched pre/post empty references, and network/sheet × 4/8 mm contrasts with uncertainty across independent blocks.
- Add a versioned factorial analysis output schema and regression tests for factor contrasts, validation, and schema compliance.

- Add a public detector spatial-map repeatability diagnostic that reports within-class seed-to-seed and between-class feature-map correlations, with explicit limitations against treating pairwise correlations as independent inference.
- Add a reproducible Stage-B training-only audit showing the low repeatability of sheet-4 mm maps; no validation or sealed final-test data are loaded by the diagnostic script.


- Added deterministic matched detector-run and analytic STL examples, each
  with end-to-end tests and explicit synthetic/CAD evidence labels.
- Added versioned Draft 2020-12 schemas for both input manifests and five
  primary report payloads.
- Shipped all seven JSON schemas inside the wheel as `gyroidmcs.schemas`;
  clean-install CI now checks their presence and count.
- Added an output-schema compatibility policy and public API documentation.
- Added detector nuisance-model specification and explicit OLS/no-outlier-
  rejection audit fields and tests.

## 0.1.0 — initial development release

- Added installable src-layout Python package and CLI.
- Added strict binary STL reader and SHA-256 helper.
- Added tolerance-sweep boundary topology audit with edge-incidence,
  connected-component, Euler-characteristic and conditional genus reporting.
- Added deterministic Gaussian and uniform-disk beam phase-space sampling.
- Added empirical one-dimensional Wasserstein distance and normalized
  path/chord separation metrics.
- Added train-selected, held-out-evaluated minimax view-set selection.
- Added fixed-total-exposure minimax track-allocation optimization, which can assign zero exposure to unhelpful views.
- Added provenance records with input hashes and explicit CAD/simulation/measurement evidence layers.
- Added an optional VTK STL ray tracer with explicit material chords and strict odd-intersection errors.
- Added batch tracing of generated BeamSample rays while preserving original ordering and acceptance masks.
- Added six-plane hit-only track reconstruction, spatial covariance maps and target-minus-empty subtraction.
- Added an `analyze-hits` CLI that exports maps with input and configuration provenance.
- Added equal-seed covariance aggregation with 95% percentile intervals from whole-seed bootstrap resampling.
- Added finite-value and tracker-order validation for beam configurations.
- Added finite ray-segment membership checks for VTK intersection points.
- Added global and cellwise beam path/chord summaries with zero-path preservation, occupancy thresholds and Monte Carlo sampling errors.
- Added a trace-beam CLI for provenance-rich spatial CAD path/chord map generation.
- Added nested multi-seed ray-count convergence with independent replicate seeds, Student-t intervals and common-random-number support for paired geometry comparisons.
- Added paired multi-geometry convergence summaries with seed-matched differences and confidence intervals.
- Added ray-intersection tolerance sensitivity scans with odd-crossing failure accounting, paired seed comparisons and path/chord stability summaries. All-failed tolerance conditions preserve failure fractions and represent undefined path statistics as null.
- Added a manifest-driven multi-geometry comparison CLI with per-STL hashes, shared beam draws and paired convergence exports.
- Added matched-run detector batch analysis with strict target/empty pairing, acquisition-configuration hashes, raw-hit hashes and equal-seed aggregate maps.
- Added a reproducible 24-ray integration probe over each of the four actual benchmark STLs.
- Added analytic synthetic-mesh and deterministic numerical regression tests.

This is a pre-alpha research-software release. Geant4 execution and a validated
material classifier are not yet part of the package.
