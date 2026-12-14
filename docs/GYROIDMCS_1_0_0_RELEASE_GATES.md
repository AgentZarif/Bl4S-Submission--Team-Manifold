# GyroidMCS 1.0.0 — release gates

**Current package version:** 0.1.0 pre-alpha. **No stable-release date is set.**

A 1.0.0 release is a compatibility and evidence promise to researchers who may build analysis around this package. It is not a competition milestone or a marketing target.

## Intended scope

The stable library should provide documented Python and CLI workflows for finite STL mesh auditing, deterministic beam sampling, optional straight-ray CAD analysis, paired geometry comparisons, hit-only six-plane reconstruction, matched-reference observables, blocked architecture/pitch summaries, versioned reports and reproducibility metadata.

A GUI and an embedded Geant4 installation are not required for 1.0.0. The distinction between CAD predictors, transport-simulation output and detector measurements must remain explicit.

## Blocking acceptance gates

### G1 — Public API and compatibility
- [ ] Review every export in `gyroidmcs.__all__`; document every supported public object.
- [ ] Freeze units, input semantics, return types, error behavior and report schema IDs.
- [ ] Publish compatibility and migration rules for any pre-1.0 output fields that change.
- [ ] Confirm VTK remains optional for the base package and Geant4 is not silently required.

### G2 — Provenance consistency
- [x] Standard provenance records contain software identity, input labels, byte counts, SHA-256, evidence-layer labels and a canonical configuration hash.
- [x] Publish a Draft 2020-12 schema for the standard provenance record; support an explicit `unspecified` evidence layer when the source does not declare one.
- [x] A public verifier distinguishes full input-byte verification from partial metadata-only checks; missing or tampered inputs do not pass.
- [x] Migrate `analyze-runs` to a standard provenance record covering its manifest and every raw hit CSV; preserve run-pairing context as additional report metadata.
- [x] Migrate `compare-geometries` to a standard provenance record covering its manifest and every STL input.
- [x] Migrate `select-budgeted-views` to the standard contract; an absent source evidence label is recorded as `unspecified`, never inferred.
- [ ] Extend end-to-end provenance verification tests to every report family and keep them in release CI.

### G3 — Numerical and scientific validation
- [x] Add initial independent analytic ray/path references for an axis-aligned box, a cylinder at perpendicular and oblique incidence, and a triangulated sphere chord.
- [x] Add VTK regression references for near-grazing sphere chords and two disconnected closed components.
- [x] Test near-coincident separate crossings on both sides of the de-duplication threshold: gaps above tolerance remain distinct; gaps below tolerance raise `OddIntersectionError` rather than silently producing a false path.
- [x] Test sphere chord scale-equivariance at 0.1×, 1×, and 10× geometry scale with proportionally scaled locator/de-duplication tolerances.
- [ ] Test sensitivity to mesh resolution; scale-equivariance alone does not establish convergence with finer triangulation.
- [ ] Quantify full VTK locator/de-duplication tolerance interactions across actual mesh scales; the current exact-coordinate tests establish the pairing threshold, not the complete locator behavior.
- [x] Add an ordered streaming ray-result iterator with bounded additional path memory and regression tests against the materialized API on a synthetic cube.
- [ ] Profile peak memory and benchmark chunked/unchunked throughput on representative gyroid meshes and larger ray ensembles.
- [ ] Verify convergence and uncertainty calculations against independently calculated references.
- [ ] Never describe CAD straight-ray paths as MCS transport or detector predictions.

### G4 — Detector-analysis credibility
- [ ] Keep reconstruction restricted to declared hit columns; test truth/CAD-column non-leakage.
- [ ] Document OLS fitting, incomplete events, duplicate handling and outlier limitations.
- [ ] Add calibration-backed alignment/resolution/efficiency corrections only with independent calibration data and closure tests.
- [ ] Validate uncertainty coverage at independent run/seed-group level.
- [ ] Keep classifier claims separate from descriptive observables; require fresh predeclared independent validation for any accuracy claim.

### G5 — Researcher reuse
- [x] Include deterministic synthetic detector and analytic STL examples.
- [x] Include install, getting-started, API and CLI documentation.
- [x] Include citation metadata and explicit code-versus-data license boundaries.
- [ ] Give every example an expected output and a reproducible command.
- [ ] Have at least one person outside the core team reproduce a documented analysis in a clean environment.
- [ ] Record that external environment and resulting issues; CI is not evidence of independent adoption.

### G6 — Packaging and release
- [x] CI covers Python 3.10–3.12 on Linux and Windows.
- [x] CI checks minimum dependencies and optional VTK workflows.
- [x] CI builds and smoke-tests clean wheel installs.
- [x] CI checks repository/package JSON Schema equality.
- [ ] Confirm source-distribution contents include examples, schemas, license and documentation references.
- [ ] Inspect release-candidate artifacts in a clean environment.
- [ ] Tag an immutable version and archive the exact source/data state.
- [ ] Publish release notes, supported-version policy and a persistent citation/DOI record.

## Current limitations to retain in public documentation

- The package is 0.1.0 pre-alpha; its API and output contracts are not yet promised stable.
- The Python package does not execute Geant4 transport.
- CAD ray paths/chord counts are geometric descriptors, not MCS observables.
- Hit reconstruction does not automatically correct detector alignment, resolution, efficiency or outliers.
- GyroidMCS does not establish a validated four-class gyroid classifier.
- Four BL4S gyroid specimens do not demonstrate generalization to all TPMS or lattice structures.
- The streaming ray iterator bounds additional path/result memory but the full `BeamSample` arrays are still resident; it is not a fully streaming beam-source generator.

## Version roadmap

| Version | Purpose | Exit condition |
|---|---|---|
| 0.1.x | Reproducible geometry/design/hit-analysis foundation | Harden current workflows; no premature stable-release claims |
| 0.2.x | Geometry depth and scalable ray ensembles | Independent analytic references, tolerance interaction, memory/throughput benchmarks, and large-ensemble chunked reproducibility |
| 0.3.x | Experiment design | Frozen train/design selection and held-out evaluation at fixed exposure |
| 0.4.x | Calibrated detector analysis | Calibration-backed response and uncertainty closure |
| 0.5.x | Identification/validation | Independent grouped validation and negative controls |
| 0.6.x | Optional Geant4 adapter | Reproducible adapter without making Geant4 a base dependency |
| 1.0.0 | Stable reusable release | All blocking gates passed and external reproduction recorded |
| 2.x+ | Broader ecosystem | Additional structured-material families and transport/instrument adapters |

## Relationship to BL4S

BL4S is the first focused application and a possible source of real detector data. The library must remain useful if the team is not selected. Its geometry APIs, examples, tests and report formats should be useful for other finite structured specimens. Experimental results will be included only if real beam-time data are acquired and documented.

**Release rule:** do not tag 1.0.0 to make the BL4S proposal look mature. Release only when the compatibility, numerical-validation, provenance, documentation and independent-reproduction gates are passed.
