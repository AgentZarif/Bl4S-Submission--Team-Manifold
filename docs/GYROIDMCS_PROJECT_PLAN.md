# GyroidMCS — project plan and technical roadmap

**Project:** GyroidMCS  
**Repository:** AgentZarif/Bl4S-Submission--Team-Manifold  
**Plan version:** 1.0  
**Date:** 11 December 2026  
**Initial software milestone:** 0.1.0

## 1. Mission

GyroidMCS is an open-source scientific Python toolkit for geometry-aware analysis and experimental design in particle multiple-scattering studies of architected materials.

The long-term goal is to let a researcher move through a reproducible workflow:

1. describe and validate a 3D material geometry;
2. calculate geometry-dependent beam/path descriptors;
3. design a measurement configuration under explicit exposure and detector constraints;
4. connect to a particle-transport simulator such as Geant4;
5. reconstruct observables from detector hits;
6. quantify uncertainty and test whether candidate structures are distinguishable;
7. export a provenance-rich report that another researcher can reproduce.

The software is intended to be useful beyond the four current gyroid samples. The first benchmark will remain the four finite network/sheet gyroid STL files in GYROID_GEANT4_BENCHMARK_v2/geometry/.

## 2. Scientific problem and motivation

Architected materials can have similar gross dimensions and total material budgets while differing in connectivity, chord distributions and spatial arrangement. A single global scattering-width summary may therefore discard useful spatial information. Conversely, geometry-derived descriptors do not automatically become detector observables.

GyroidMCS will keep three evidence layers separate:

- **CAD prediction:** quantities computed directly from geometry, such as mesh topology, material path lengths, chord multiplicity and candidate view scores.
- **Transport simulation:** quantities produced by a declared simulation model, including simulated tracker hits and material/beam metadata.
- **Measurement:** quantities reconstructed from actual detector data, with calibration, acceptance, uncertainty and provenance recorded.

A CAD predictor must never be silently passed off as a measured detector feature. Detector-only classifiers must not read CAD path lengths, Geant4 truth columns or target-path labels.

## 3. First benchmark and current evidence

The first benchmark contains four finite STL geometries:

- network gyroid, 4 mm pitch;
- network gyroid, 8 mm pitch;
- sheet gyroid, 4 mm pitch;
- sheet gyroid, 8 mm pitch.

The current finite-boundary mesh audit found stable closed, connected, consistently oriented boundary surfaces across a weld-tolerance sweep. Their boundary genera were 245, 27, 490 and 54, respectively. These are invariants of the submitted finite triangulated boundary meshes; they are not phase-specific solid/void Betti numbers and not detector measurements.

A 20,000-ray CAD study found mean total material paths clustered around 7.63–7.72 mm but markedly different mean chord counts: approximately 3.680, 2.000, 6.068 and 3.106 for network-4, network-8, sheet-4 and sheet-8. This is a geometry-level observation only.

A CAD-only view scan initially suggested that combining normal incidence with a +25° x-axis tilt increased an unbudgeted quadrature score by 38.6%. That score was not normalized to a fixed total track budget. The corrected allocation-aware analysis selected normal incidence with 100% of tracks and assigned zero tracks to the tilted view. A 50/50 normal/+25° split reduced the held-out worst-pair score from 0.8549 to 0.8379 (about 1.98% lower). The earlier 38.6% figure is superseded and is not a valid equal-budget gain. The library now includes a linear-programming exposure allocator that can discover when extra views do not justify their cost. This is CAD-only screening, not detector performance, classifier accuracy or ROC-AUC.

The archived hit-only covariance analysis showed stronger CAD-moment correspondence for the two network samples than for the sheet samples. In particular, chord-count maps did not show strong detector correspondence. Direct detector observability of genus or chord multiplicity is therefore not established.

**The current independent Stage-B classifier validation failed:** 10/12 overall, with sheet-4 recall 1/3. Stage-C fresh validation has not been run, sealed final-test seeds remain untouched, and the planned wide-beam target dataset is missing. These facts remain visible in all reports. The software project does not change or conceal them.

Detailed research records:
- GYROID_GEANT4_BENCHMARK_v2/BENCHMARK_STATUS.md
- GYROID_GEANT4_BENCHMARK_v2/reports/ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md
- GYROID_GEANT4_BENCHMARK_v2/reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md

## 4. Product definition

### 4.1 Target users

- materials-science and metamaterials researchers;
- TPMS/porous-material researchers;
- particle-imaging and detector-physics groups;
- university laboratories;
- students and educators using reproducible computational experiments.

### 4.2 User-facing interfaces

1. **Python API:** the primary interface for analysis notebooks and research pipelines.
2. **Command-line interface:** reproducible audits and batch jobs in CI or on a cluster.
3. **Graphical application:** a later optional layer, only after the underlying scientific APIs are stable.

The first releases prioritize the Python API and CLI. A GUI is not a prerequisite for a useful research library.

### 4.3 Product principles

- Reproducibility before visual polish.
- Explicit units in public APIs and serialized data.
- Strict separation of geometry truth, simulation truth and measured detector observables.
- Deterministic random-number handling with explicit seeds.
- Hash every geometry and raw-data input used in a report.
- Preserve zero-material trajectories; never silently drop failures.
- Fail closed on malformed meshes, missing metadata or inconsistent configurations.
- Make uncertainty and known failure modes visible.
- Optional heavyweight dependencies: core geometry inspection should not require Geant4.
- No hidden network calls, telemetry or upload of user data.

## 5. Planned software architecture

    src/gyroidmcs/
      __init__.py
      cli.py
      beam/
        profiles.py
      geometry/
        stl.py
        topology.py
        rays.py
      design/
        distances.py
        view_selection.py
      simulation/
        geant4.py
      detector/
        hits.py
        reconstruction.py
        observables.py
      validation/
        protocols.py
        metrics.py
      reporting/
        provenance.py

The first version will not create empty placeholder modules for future capabilities. Each module will be added when it has a defined interface and tests.

## 6. Release roadmap

### 0.1.0 — reproducible geometry, design and hit-only analysis
The package also now includes a blocked 2×2 architecture/pitch endpoint: whole-run central-68% projected scattering widths, matched pre/post empty references and independent-block confidence intervals. See `analyze_architecture_pitch_blocks` and the factorial report schema. This is analysis infrastructure, not a classifier or a physical validation claim.


**Current development release foundation.** The package is still pre-alpha and should not be described as a stable 1.0 library.

- installable src-layout package, Python API and CLI;
- strict binary STL reader and tolerance-sweep boundary topology audit;
- deterministic Gaussian/uniform-disk beam phase-space generation;
- optional VTK single-ray and batch-beam chord tracing, with deterministic ordered chunk iteration for bounded additional result memory;
- global and cellwise beam path/chord summaries with occupancy, hit fraction and Monte Carlo sampling errors;
- Wasserstein path/chord distances and fixed-total-exposure minimax view allocation;
- six-plane hit-only track reconstruction using only event, plane, x_mm and y_mm;
- per-cell position/angle covariance maps and matched target-minus-empty subtraction;
- equal-seed map aggregation with shared whole-seed bootstrap intervals;
- per-feature spatial-map repeatability summaries across independent seed groups, with explicit descriptive-only interpretation;
- input/configuration provenance with explicit CAD/simulation/measurement labels and hashes;
- a public provenance-verification API and CLI; all data-producing CLI workflows now emit the standard verifiable record, including `analyze-runs`, `compare-geometries` and `select-budgeted-views`; undeclared evidence origins remain explicitly `unspecified`;
- CLI workflows for STL audit, fixed-budget view selection, straight-ray beam path maps, manifest-backed multi-geometry comparison, matched detector-run analysis and provenance verification;
- nested multi-seed ray-count convergence, paired geometry comparisons and locator/de-duplication tolerance sensitivity;
- validated hit-run and geometry manifests, eleven output-report schemas, two input-manifest schemas and one standard provenance-record schema, all fourteen shipped in the wheel;
- deterministic synthetic detector and STL examples with regeneration/end-to-end tests;
- Linux and Windows CI, clean wheel smoke installs, optional VTK integration tests and archived-data/actual-mesh reproduction workflows.

**Not included in 0.1.0:** Geant4 execution, detector classification, GUI, material inference or claims of validated detector performance. The detector API produces analysis observables; it does not claim the four gyroid classes are reliably distinguishable.

### 0.2.0 — geometry-analysis depth and scalable ray ensembles

The initial nested ray-count, paired-geometry and ray-intersection tolerance
workflows are already present in 0.1.0. The next geometry milestone should
focus on deeper validation and scale rather than duplicating those APIs:

- independent analytic/reference ray benchmarks beyond axis-aligned boxes;
- tolerance interaction studies across mesh scale, triangle quality and near-coincident surfaces;
- profile peak memory and throughput of the new chunk iterator on representative gyroid meshes and large ensembles; extend to a truly streaming beam-source API if profiling justifies it;
- richer directional and chord-distribution descriptors with explicit normalization;
- comparative topology-signature stability reports kept distinct from ray-intersection tolerance scans.

Acceptance: reference path/chord calculations agree within a declared
numerical tolerance across multiple analytic geometries; chunked and
unchunked runs agree under common seeds; peak-memory/throughput behavior is
benchmarked; malformed intersections fail loudly and remain visible. The
initial ordered chunk iterator is present in 0.1.x; large-ensemble benchmarks
and any further source-streaming work remain in 0.2.x.

### 0.3.0 — experiment-design engine

- view-set objectives with explicit pairwise losses;
- maximin and mean-separation objectives;
- fixed total track/exposure allocation;
- train/design versus held-out seed separation;
- angle, beam and acceptance nuisance scans;
- reproducible design manifests.

Acceptance: design choice is frozen without using the held-out evaluation; equal-budget baseline is mandatory.

### 0.4.0 — calibrated detector analysis and uncertainty

Matched-run manifests, per-run covariance maps and whole-seed bootstrap
aggregation are already present in 0.1.0. The future detector milestone is
calibration-backed modelling:

- per-plane alignment transforms and covariance;
- calibrated hit-resolution and efficiency/acceptance maps;
- predeclared outlier diagnostics and residual distributions;
- correlated nuisance propagation shared by matched target/empty pairs;
- explicit trigger/live-time exposure and detector-response metadata;
- independent closure tests and uncertainty decomposition.

Acceptance: independent reproduction by a second implementation, synthetic
detector-response tests, and uncertainty coverage checks.

### 0.5.0 — identification and validation

- baseline classifiers and interpretable template methods;
- grouped splits by complete simulation seed / experimental run;
- locked analysis windows and thresholds;
- confusion matrices, per-class recall, balanced accuracy and calibration;
- permutation/negative controls and nuisance stress testing;
- pre-registered validation manifests.

Acceptance: no tuning on final-test groups; report failure cases and per-class uncertainty.

### 0.6.0 — Geant4 adapter

- optional build/run interface to the existing Geant4 benchmark;
- declarative beam, detector and material configuration;
- run manifests and metadata validation;
- no requirement for a Geant4 installation for the base package.

Acceptance: independent path checks, material/configuration audits and reproducible smoke tests.

### 1.0.0 — stable research release

- stable documented public API;
- versioned file formats;
- end-to-end example on a benchmark geometry;
- benchmark dataset card and license/provenance review;
- cross-report provenance compatibility tests covering every command family, plus migration policy for any future output-field changes;
- reproducible CI and tagged release;
- independent clean-environment reproduction of the public tutorials and at least one complete analysis by a researcher outside the core development team;
- tutorial and methods paper.

A 1.0 release is earned by verified interfaces and documented limitations, not by calendar date. See `GYROIDMCS_1_0_0_RELEASE_GATES.md` for blocking acceptance criteria.

### 2.x and later — broader structured-material support

- additional TPMS families, lattices and porous geometries;
- alternative transport backends;
- experimental instrument adapters;
- plugin architecture for geometry sources and analysis methods;
- optional graphical workbench.

## 7. Research programme attached to the software

The leading research question is:

> Under a fixed total particle/track budget, can a geometry-aware, worst-case-optimized minimal set of incidence views improve hit-only GeV-electron MCS identification of a fixed library of finite gyroid architectures compared with a single normal-incidence view?

The current CAD fixed-budget maximin screen selects normal incidence alone within the seven tested candidate orientations. The +25° x-axis view remains a candidate to investigate only if a richer physical model or alternative task-specific objective justifies it. Before a detector-level claim:

1. Expand the CAD ray study with additional independent seeds and nearby angles.
2. Confirm the physical mounting and beamline geometry make the view mechanically and operationally feasible.
3. Compare normal-only and two-view acquisition at the **same total generated and accepted track budget**.
4. Use matched empty controls and independent seed groups.
5. Reconstruct from tracker hits only.
6. Include beam profile/divergence, alignment, view-angle error, detector resolution and acceptance as nuisance variables.
7. Preserve existing sealed validation data; use a new pre-registered held-out campaign for any new claim.
8. Report the difficult network-4/sheet-8 pair and sheet-4 recall explicitly.

The broad concepts of MCS tomography, multi-angle imaging, Fermi–Eyges covariance and optimal projection selection are prior art. The candidate contribution is the specific equal-budget, worst-case view-pair design and detector-domain evaluation for this finite gyroid classification task. A systematic prior-art review remains mandatory.

## 8. Quality, testing and scientific governance

Every release must satisfy:

- unit tests for numerical kernels and input parsing;
- integration tests on synthetic geometry/data;
- end-to-end examples with fixed random seeds;
- static type and lint checks where practical;
- CI on supported Python versions;
- no use of sealed test groups for tuning;
- input SHA-256 hashes and software version in generated reports;
- explicit classification of outputs as CAD, simulated or measured;
- a changelog entry for behavior-changing updates.

Scientific reports must state assumptions, configuration, sample size, uncertainty, failure cases and limitations. Spatial-cell correlations must not be treated as independent-cell p-values.

## 9. Open-source, data and licensing policy

- The GyroidMCS source package is intended to use the MIT License unless the project owner chooses another license before a tagged public release.
- The package license does **not** automatically relicense the existing STL geometries, Geant4 datasets, beamline documents, papers or third-party code in this repository.
- Each data/geometry asset needs its own owner, provenance and redistribution review before being bundled into a general public dataset.
- Public examples should use synthetic meshes or assets with verified redistribution rights.
- Contributions should include tests and a short description of scientific assumptions.

## 10. Grant and sustainability strategy

The grant proposition is scientific software infrastructure rather than a one-off classifier:

**Need:** researchers lack a cohesive, reproducible workflow joining 3D architected-material geometry, particle-scattering experiment design and hit-only detector analysis.

**Deliverables:** an installable open-source library, CLI, documented benchmark, reproducible examples, validated analysis workflows and a methods manuscript.

**Impact measures:** independent installations, reproducible runs by another group, external issues/contributions, reuse on a second material family, and citations or documented laboratory adoption.

The first grant should fund a bounded 0.1–0.4 milestone and external reproducibility—not promise a universal material-imaging platform prematurely.

## 11. Current project status and immediate priorities

| Workstream | Status |
|---|---|
| Four-STL boundary topology audit | Completed |
| CAD chord/path and axial-moment analysis | Completed |
| Seven-orientation CAD screen | Completed |
| Fixed-budget CAD view-allocation replay | Completed; normal-only allocation selected |
| Hit-only covariance comparison on archived simulation | Completed; weak sheet-geometry correspondence |
| GyroidMCS hit-only API reproduction | Completed; 24 archived CSVs, all 24 maps match within 1e-8 (max difference 7.11e-15); seed-cluster intervals now included |
| Installable package foundation | In progress toward a 0.1.x release candidate; geometry, design, CLI, tolerance sensitivity, geometry manifests and matched detector-run batch analysis implemented; current CI green |
| Optional VTK ray engine | Single-ray and BeamSample batch tracing, spatial path/chord maps, multi-seed convergence, paired geometry comparison, tolerance sensitivity and manifest-driven geometry batch reports implemented; 24 deterministic probes per actual mesh pass |
| Matched detector-run manifest and batch hit analysis | Implemented; target/empty pair validation and seed-level bootstrap aggregation covered by synthetic tests |
| Versioned JSON schemas | Two manifest schemas plus nine output-report schemas; all eleven packaged in the wheel and repository/package copies byte-compared |
| Cross-platform packaging | Linux Python 3.10–3.12 matrix, Windows base-package suite/Ruff/CLI and clean wheel install, NumPy/SciPy minimums and VTK 9.2.6 minimum-backend suite all pass in CI |
| Detector-level tilted-view Geant4 comparison | Not run |
| Stage-B classifier gate | Failed: 10/12 overall; sheet-4 recall 1/3 |
| Stage-C artifact recovery | Completed; paginated lookup finds and verifies pinned mirror 16076355246; training-only replay passes |
| Stage-C manual preflight | Not yet dispatched; preflight workflow now has corrected pagination |
| Stage-C fresh validation | Not run; remains separately gated and requires explicit confirmation |
| Wide-beam target dataset | Missing |
| Physical sample mass/dimensions and material acceptance | Not yet measured/confirmed |
| ELSA beamline/track-rate approval | Not confirmed |

### Immediate build sequence

1. Complete external clean-machine reproduction of the source/wheel
   installation and the documented examples.
2. Audit numerical assumptions and error paths in confidence intervals,
   missing rays, zero-material paths, odd intersections and seed pairing.
3. Add memory/performance checks for large STL and beam arrays while keeping
   the core usable without VTK.
4. Review non-Linux platform/architecture coverage and dependency constraints
   beyond the tested NumPy/SciPy/VTK minimums.
5. Obtain the missing DESY guide and written facility answers on beam,
   readout/rate, mounting and sample safety.
6. Run manual Stage-C preflight only if the project owner still authorizes
   that diagnostic; it performs no detector transport. Fresh validation and
   sealed final-test access remain separately gated.
7. Continue detector nuisance modelling only after independent calibration
   inputs exist; do not insert guessed corrections.

**Success standard:** a top-level competition project should combine a useful open-source tool, a clearly stated scientific hypothesis, a defensible experimental design, independently reproduced results and honest negative findings. A package alone does not guarantee an international win; the decisive requirement is validated scientific performance.


## 12. Implementation status update — 12 December 2026

The following items previously listed as future work are now implemented in the 0.1.0 development tree:

- global and spatial beam-path/chord statistics with explicit zero-path and untraced-ray handling;
- the `gyroidmcs trace-beam` CLI, including spatial maps, occupancy and provenance;
- nested multi-seed ray-count convergence through `run_ray_count_convergence`, with independent seed replicates, Student-t intervals, nested ray prefixes and common-random-number support across geometries;
- synthetic-cube integration coverage for the ray-count workflow;
- paired multi-geometry ray-convergence comparison API with seed-matched differences, uncertainty intervals and input-compatibility checks.

The latest verified package CI run (run 48984519215) passed on Python 3.10, 3.11 and 3.12. The Python 3.12 package suite reported 137 passed and 10 skipped; the optional-VTK job reported 32 passed; benchmark-mesh reproduction passed.

**Completed since the earlier roadmap update:** ray-intersection tolerance sensitivity, paired multi-geometry manifest/CLI reports, strict paired-comparison schema validation, matched detector-run manifests and seed-level batch hit aggregation. Do not describe these as still missing.

The BL4S proposal work now has its own integrated execution plan and evidence-aligned draft:
- `docs/BL4S_2027_INTEGRATED_EXECUTION_PLAN.md`
- `docs/BL4S_2027_SUBMISSION_DRAFT.md`

The proposal's primary endpoint is pairwise detector-domain identifiability and uncertainty. It does not claim successful four-class classification; Stage-B failed its per-class recall gate. The earlier unbudgeted 38.6% two-view result is withdrawn; the corrected fixed-total-exposure CAD screen selects normal incidence only among the tested views.

Remaining external blockers include facility confirmation, sample mounting, exact material approval, and physical coupon mass/dimension measurements. These cannot be solved by software commits.


## 13. Ray-intersection tolerance sensitivity — 12 December 2026

The 0.1.0 development package now includes `run_ray_tolerance_sensitivity`. It traces identical seeded beam draws at multiple VTK locator/de-duplication tolerance pairs, reports odd-intersection failures and valid-ray fractions, summarizes path/chord statistics, and calculates paired per-seed differences against the first tolerance pair. It does not perform vertex welding or topology reconstruction.

A synthetic thin-box fixture reproduces the numerical failure mode in which a large de-duplication threshold merges a physically distinct narrow entry/exit interval. This API is intended for numerical diagnostics; it must not automatically choose a production tolerance or imply that smaller is always better.


## 14. Matched detector-run manifests and batch analysis — 12 December 2026

The 0.1.0 development tree now includes the `analyze_hit_run_manifest`
API and the `gyroidmcs analyze-runs` CLI command. A
`gyroidmcs-hit-run-manifest-1.0` manifest records each raw hit file, evidence
layer, sample ID, seed group, run role, matched empty-reference ID and
acquisition-configuration object. The tool hashes raw hit inputs and
canonicalized acquisition metadata.

Validation requires each target run to reference exactly one dedicated
empty-reference run, a matching seed-group label and an identical
acquisition-configuration hash. Empty references cannot be reused, all
declared empty runs must be consumed, and each sample must have at least two
independent seed groups. Duplicate raw hit-file contents are rejected to
avoid inadvertent double counting.

Each target and empty file is reconstructed independently. Only event,
plane, x_mm and y_mm are used; truth-angle and CAD-path columns are ignored.
Target-minus-empty covariance maps are retained per run pair, then aggregated
across independent seed groups with equal seed weight and whole-seed bootstrap
intervals. The output records a caller-declared simulation/measurement
evidence layer, input hashes, pairing audit and statistical limits.

Synthetic tests cover successful multi-seed aggregation, the CLI JSON export,
configuration/seed mismatches, duplicate empty-reference use, missing
references and duplicate raw-file hashes. Latest verified CI: run
[48983428900](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48983428900),
with 128 package tests passed/10 skipped on Python 3.12, 32 optional-VTK tests
passed, and benchmark-mesh reproduction passed.

This is a run-ingestion and descriptive covariance workflow, not a classifier.
It does not prove that declared acquisition metadata matches the physical
hardware, and simulation evidence is not measurement evidence.


## 15. Detector baseline, synthetic example and manifest schemas — 12 December 2026

A dedicated nuisance-model specification now freezes the equations and
implementation gates for plane alignment, hit resolution, efficiency,
acceptance, outliers and correlated calibration uncertainty. It is a
specification, not a correction pipeline: the current reconstruction remains
ordinary least squares, requires six hits, and does not reject outliers.
The reconstruction audit records `fit_method: ordinary_least_squares` and
`outlier_rejection_applied: false`. Synthetic tests demonstrate that an
injected end-plane outlier changes the fit and is retained.

The repository includes a checked-in synthetic hit-run dataset in
`examples/detector_runs/`. Its standard-library generator reproduces four
CSV files byte-for-byte, and the manifest executes through the same
`analyze-runs` CLI used for external data. It declares its evidence as
`synthetic`; it is not Geant4 output or a physical measurement. The package
now treats `synthetic` as an evidence layer distinct from `simulation` and
`measurement`.

Draft 2020-12 JSON Schemas now cover both input manifests and all nine output
reports. In addition to the detector/geometry batch and convergence reports,
the CLI report contracts cover STL topology audits, budgeted-view selection,
hit-only analysis and straight-ray beam maps. All eleven schemas ship inside
the wheel as `gyroidmcs.schemas`. CI byte-compares repository/package copies,
validates actual generated reports, and checks the resources in a clean
install.

The package README used as wheel metadata now documents the current APIs,
install extras, CLI workflows, packaged schemas and scientific limits. The
repository README was cleaned of duplicate work-plan links.

Latest fully green cross-platform, minimum-dependency and distribution CI:
[run 48995963409](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48995963409).
Python 3.12 and Windows each reported 140 passed/11 skipped; the minimum
runtime job passed 140/11 with NumPy 1.24.0 and SciPy 1.10.0; optional VTK
reported 33 passed; all four benchmark STL files passed their 24-probe ray
checks. The standard-library archive auditor passed: both wheel and sdist
contain all eleven schemas; the wheel contains project metadata, CLI entry
point and MIT license; the sdist contains its project metadata, package
README and MIT license.


## 16. Cross-platform package, documentation and wheel schema resources — 12 December 2026

The Windows runner now executes the base test suite, Ruff, compile/CLI checks,
a wheel build, a separate clean virtual environment, `pip check`, and
schema-resource verification. The synthetic detector dataset test normalizes
CRLF/LF line endings before comparing generated files, so the same dataset is
verified on Windows and Linux without weakening value-level reproducibility.
The Windows PowerShell steps use explicit exit-code checks to prevent an
earlier failing native command from being masked by a later successful one.

All eleven Draft 2020-12 schema documents are packaged as
`gyroidmcs.schemas`. The clean wheel check confirms they are present after
installation, and tests byte-compare each package copy with its repository
counterpart. A standard-library archive auditor checks the wheel and sdist for
schema assets, distribution metadata, the console script and MIT license.
The archive audit passed in CI run [48995963409](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48995963409), verifying both wheel and sdist contents and required metadata/license assets.


## 17. CLI report provenance and complete output schema coverage — 12 December 2026

The CLI now documents all data-producing commands in
`docs/CLI_REFERENCE.md`: `audit-stl`, `select-budgeted-views`,
`analyze-hits`, `trace-beam`, `compare-geometries` and `analyze-runs`.
Each has a versioned report identifier and exposes a software-version marker
plus relevant input-file hashes, configuration and evidence/run metadata.
The two legacy commands that lacked these fields now report provenance:
`audit-stl` uses the standard CAD provenance record, while
`select-budgeted-views` hashes the angle-scan input and records its candidate
view configuration. The geometry and detector batch commands retain their
manifest and per-input hashes, with the software version included in their
provenance blocks.

The four corresponding legacy report schemas—STL topology audit,
budgeted-view selection, hit-only analysis and straight-ray beam analysis—
bring the current schema set to eleven files (two manifest schemas and nine
output report schemas). The tests validate actual generated reports against
the packaged copies and compare the target/empty and geometry input hashes to
the exact source bytes. The complete CI run
[48995963409](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48995963409)
passes all Python, Windows, VTK, benchmark and minimum-runtime jobs.
