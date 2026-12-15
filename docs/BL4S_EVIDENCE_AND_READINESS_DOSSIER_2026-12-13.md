# BL4S 2027 evidence and readiness dossier

**Snapshot date:** 13 December 2026  
**Repository branch:** `main`  
**Purpose:** a technical evidence pack for Team Manifold. This is not proposal prose and must not be submitted as a substitute for the students' own application.

## Executive assessment

The project has a credible, technically substantial simulation and software foundation. It does **not** yet establish reliable four-class experimental identification, and physical/facility feasibility remains conditional.

A candidate framing is a finite-specimen 2×2 measurement study: compare the four supplied gyroid designs using network/sheet and pitch labels, with the network-versus-sheet contrast primary and pitch secondary. But their CAD solid fractions are not fully matched, so the main effect is not yet a pure causal architecture estimate. The physical coupons must be weighed and dimensionally measured; either match the CAD/physical material budgets or state that the result applies to these four particular specimens. Uncertainty and negative outcomes must be explicit. Four-class classification remains a secondary, currently unsuccessful validation objective.

## 1. Evidence already available

### Geometry and CAD

- Four finite STL geometries are available: network 4 mm, network 8 mm, sheet 4 mm and sheet 8 mm.
- The documented finite-boundary mesh integrity/topology audit passed across its tested welding-tolerance range.
- CAD straight-ray calculations show similar mean total material paths (approximately 7.63–7.72 mm) but different disconnected-chord statistics.
- The CAD solid fractions are 0.499399 (network-4), 0.499422 (network-8), 0.503133 (sheet-4) and 0.500190 (sheet-8). The mean sheet fraction is +0.4508% relative to network; the sheet-4/network-4 mismatch is +0.7478%, while the sheet-8/network-8 mismatch is +0.1538%. The solid-fraction effect therefore follows architecture and pitch labels; the four-cell 2×2 design cannot estimate a separate mass covariate in addition to all factorial terms.
- The idealized masses (about 2.536–2.555 g for a 16 mm cube at assumed 1.24 g/cm³) are CAD-derived estimates only. Actual coupon masses and areal densities are unknown. See the [CAD solid-fraction confound audit](../GYROID_GEANT4_BENCHMARK_v2/reports/CAD_SOLID_FRACTION_FACTOR_CONFOUND_AUDIT_2026-12-13.md).
- These are properties of the supplied CAD meshes. They are not direct detector observables, physical sample measurements, or proof that the telescope measures genus/topology.

### Geant4 transport and detector-only analysis

The Stage-B campaign used Geant4 11.4.3 with EM Option 4, a 3.2 GeV/c electron scenario, a Gaussian beam assumption, a six-plane silicon tracker model, and a fixed 16 × 8 mm analysis window. It requested 40 runs × 20,000 primaries = 800,000 primaries.

The classifier input was restricted to six-plane tracker hits. Geant4 truth path and target identity were not used as classifier features.

**Stage-B result: 10/12 correct (83.3%) overall, but the predeclared validation gate failed.** Sheet-4 mm recall was 1/3 (33.3%), below the 70% per-class threshold. Both sheet-4 errors were assigned to network-8 mm. The ten-seed final-test phase was not launched and must remain sealed.

The Stage-B workflow's overall run was marked failed after the analysis JSON had been written, due to a console-summary dictionary-path bug. The recovered ZIP's GitHub digest was verified, and a post-hoc sidecar manifest now hashes all 121 archived files. All 40 run metadata records match their expected geometry/seed identity and configuration; see the [integrity audit](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_ARTIFACT_INTEGRITY_AUDIT_2026-12-13.md). The original artifact still lacks an in-campaign manifest because its post-analysis step did not complete.

The separate Geant4 truth-level path diagnostic suggests path-occupancy differences between sheet-4 and network-8 in simulation. It is **not** a detector feature and does not demonstrate that a real telescope can resolve the difference.

A new training-only audit of the five Stage-B development seeds found that the frozen seven-map template classifier identifies sheet-4 mm in only 1/5 leave-one-seed-group-out folds. The public repeatability API's mean pair-level cross-seed map correlation across seven features was -0.017 for sheet-4, versus 0.527 for network-4 and 0.607 for network-8; all classes had complete 128/128 cell coverage. This shows that the sheet-4 map-repeatability problem is already present in the development bank, rather than arising only in the three-seed validation result. It does not identify the physical cause. The reproducible training-only audit and its limitations are recorded in the [Stage-B training repeatability report](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_REPEATABILITY_AUDIT_2026-12-13.md). Its exact script was run end-to-end from a clean checkout in CI run [49077963300](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49077963300); the validation bank was removed from the job workspace before the diagnostic ran.

A second training-only factor audit suggests that the global target-minus-empty central-68% scattering widths may carry a more stable network-versus-sheet architecture effect than a pitch effect. A grouped leave-one-seed-out development check classified architecture in 20/20 run records with the two projected central-68% widths, while pitch checks were 4/10 (network) and 5/10 (sheet). The paired architecture effect was positive in both projections across all five seeds. Because the features were selected after inspecting the development bank and the sample size is only five seed groups, this is a hypothesis-generating result—not independent validation. See the [Stage-B training factor-effects audit](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_FACTOR_EFFECTS_AUDIT_2026-12-13.md).

A fixed, no-refit secondary analysis of the three archived Stage-B validation seed groups evaluated the training-selected architecture/pitch width contrasts. The sheet-minus-network central-68 width contrast was positive in both projected axes in all three groups (mean +0.03189 mrad x; +0.03039 mrad y). Nominal t intervals were [0.01540, 0.04838] mrad and [0.02221, 0.03856] mrad, respectively, but n=3 makes these highly assumption-dependent. Pitch intervals included zero. This is a post-hoc secondary review of a cohort already used for the original Stage-B classifier validation; it is not prospective preregistration, physical measurement, or a new validation of four-way classification. Full method and limitations: [Stage-B validation architecture/pitch review](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_VALIDATION_ARCHITECTURE_PITCH_REVIEW_2026-12-13.md); CI workflow [49078211887](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078211887).

A separate training-only Geant4 truth-path diagnostic found near-equal mean path lengths (7.99–8.08 mm) but a large difference in zero-path fraction: 7.6–9.3% for network designs versus 0.45–0.81% for sheet designs. The hit-reconstructed median radial deflection was also higher for sheet designs. This may explain a geometry-dependent scattering-width response through path-occupancy distributions, but event-level truth-path/deflection correlations were weak (0.09–0.19). The truth path is not observable by the telescope and was not used as a classifier feature. See [truth-path mechanism report](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_TRUTH_PATH_MECHANISM_2026-12-13.md); CI reproduction [49078602470](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078602470).

A training-only track-resampling audit tested 1,000–18,000 accepted reconstructed complete six-plane tracks inside the fixed 16 × 8 mm² incoming-intercept window per coupon run. At 10,000 tracks, finite-track bootstrap SD of the balanced architecture contrast was 0.00676 mrad (x) and 0.00644 mrad (y); at 18,000, it was 0.00480 and 0.00514 mrad. The training-seed mean effects were +0.02631 and +0.02952 mrad. This supports 10,000 accepted reconstructed complete six-plane tracks inside the fixed 16 × 8 mm² incoming-intercept window as a **provisional simulation-based planning target**, not a physical power calculation. It omits real detector/beam systematics and print variability. Full analysis and reproducible workflow: [event-budget audit](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_EVENT_BUDGET_AUDIT_2026-12-13.md), run [49080008014](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49080008014).

### Fixed-budget view selection

The earlier reported 38.6% two-view gain was invalid because the comparison did not hold total exposure fixed; it has been withdrawn. The corrected CAD-only screen selected normal incidence alone among the seven tested orientations under its declared objective. This does not prove normal incidence is physically optimal, and no detector-level oblique-view gain has been demonstrated.

The public factorial API was exercised on both Stage-B data partitions without cross-contamination: training-only workflow [49082023076](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082023076) removed validation before reading the five development seeds; validation-only workflow [49082739032](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082739032) removed training before reading the three historical validation seeds. The validation API output reproduces the separately fixed contrast values to rounding. Both jobs hash their raw hit CSV inputs. The validation check is post-hoc and not a new independent validation; both workflows leave the ten sealed final-test seed groups untouched.

## 2. Verified software and packaging evidence

Latest verified GyroidMCS package CI for the factorial API and schema snapshot:

- Commit: [`1f5dfb21367c5cec8bab4c031494f3c41be5304e`](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/commit/1f5dfb21367c5cec8bab4c031494f3c41be5304e)
- Workflow run: [49081909706 — GyroidMCS package CI](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49081909706)
- Result: all eight jobs completed successfully.

Verified jobs include Python 3.10, 3.11 and 3.12 package tests; Windows package smoke; minimum NumPy/SciPy; minimum VTK; optional VTK integration; and reproduction of topology audits on the four benchmark STL meshes.

Detailed log checks on that run:

- Python 3.11 base suite: **168 passed, 15 skipped**. (The repeatability API and its four new tests are included in this run.) The skips are VTK-dependent tests in the base environment, where VTK is intentionally not installed.
- Optional VTK suite: **36 passed**, including exact perpendicular and oblique cylinder chord references.
- Wheel and source distribution both built and passed the distribution audit.
- Both archives contained all **11 JSON schema resources**.
- A clean virtual environment installed the wheel and ran the `gyroidmcs --version` and `gyroidmcs --help` smoke tests.
- Windows wheel installation, dependency check, CLI smoke and test suite all passed.
- All four actual benchmark meshes passed the automated GyroidMCS topology-audit reproduction job; VTK beam probes also completed.

The CI run succeeded, but its logs exposed deprecated project license metadata. This snapshot updates `pyproject.toml` to SPDX-style MIT metadata and raises the build backend floor accordingly. The SPDX metadata change and the new map-repeatability API were included in successful package CI run 49075472411.

The new blocked factorial analysis API and its report schema are included in the verified package snapshot. The public API was independently exercised on the five-seed Stage-B training bank; see [factorial API reproduction report](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_GYROIDMCS_FACTORIAL_API_REPRODUCTION_2026-12-13.md), CI workflow [49082023076](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082023076).

The package remains **0.1.0 pre-alpha**. It is not a Geant4 engine, not a validated material classifier, and not yet a stable 1.0 research release.

## 3. What is still missing before the BL4S submission is genuinely strong

### Scientific validation

- Explain the sheet-4/network-8 confusion without tuning against the Stage-B holdout.
- Develop any revised representation or classifier using training/development data only.
- Freeze the revised method and protocol before using a genuinely fresh validation set.
- Preserve the Stage-B final-test seeds; do not relabel them as independent after inspecting the Stage-B outcomes.
- Report pairwise distinguishability and uncertainty, not only a headline accuracy.
- Keep CAD, Geant4 truth, detector-hit-derived observables and physical measurements visibly separated.

### Physical samples

- Print or obtain all four final coupons.
- Measure and record each coupon's mass and dimensions.
- Record exact filament manufacturer/type, SDS/TDS, additives, support material, adhesives/coatings and print settings.
- Quantify actual areal-density variation; CAD-derived ideal masses are not measurements.
- Document mounting, alignment and sample-holder geometry.

### Facility feasibility

Obtain operator confirmation of the actual beam profile/divergence at the sample, momentum, tracker geometry/material/resolution, usable six-plane track rate, trigger/DAQ/dead time, readout limits, sample clearance and whether rotation is possible. Do not convert simulation inputs into facility facts.

### Reproducibility and release

- Preserve raw run outputs and checksums for any new campaign.
- Generate a complete per-file campaign manifest during the campaign, before evaluation. The recovered Stage-B artifact now has a post-hoc sidecar integrity manifest, but future campaigns should write provenance before analysis.
- Publish a clean, independently installable release candidate with a versioned example workflow and explicit evidence labels.
- Obtain independent reproduction by a teammate who did not write the analysis.
- Re-run package CI after the packaging metadata update.

## 4. Submission claim guardrails

| Topic | Defensible statement | Do not claim |
|---|---|---|
| Geometry | The four supplied finite STL meshes passed the documented mesh audit. | The mesh genus is a measured detector observable. |
| CAD transport | Straight-ray CAD calculations show geometry-dependent path/chord distributions. | CAD chord counts are measured by the telescope. |
| Stage-B | 10/12 overall; sheet-4 recall 1/3; predeclared gate failed. | Four-class identification is validated. |
| View selection | Normal incidence won the tested equal-budget CAD screen. | A two-view gain or physical optimum has been demonstrated. |
| Material matching | CAD solid fractions differ systematically: mean sheet is +0.4508% relative to mean network; physical masses remain unmeasured. | A pure causal architecture effect is isolated, or coupons are mass-matched before weighing. |
| Facility | A simulation scenario has been constructed around a candidate facility envelope. | Unconfirmed beam, rate, tracker or material settings are guaranteed. |
| GyroidMCS | The 0.1.0 pre-alpha package passes the recorded cross-platform and optional-backend CI. | The software proves the experiment works or provides a validated classifier. |

## 5. Immediate critical path

1. Complete physical sample and facility fact collection. These cannot be solved by more code.
2. Have a teammate independently reproduce the Stage-B analysis and the package example.
3. Diagnose the sheet-4/network-8 failure on development data and decide whether the project should emphasize pairwise observability rather than four-way classification.
4. Only after the revised method and fresh-validation protocol are frozen, seek explicit approval for a new Geant4 campaign.
5. Use this dossier, the claim-evidence ledger and the official checklist as references while the students write and review their own BL4S application.

## Primary source files

- [Stage-B full result report](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md)
- [Stage-B machine-readable summary](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_FIT_VALIDATION_SUMMARY_2026-12-03.json)
- [Claim-to-evidence ledger](BL4S_CLAIM_EVIDENCE_LEDGER.md)
- [Facility feasibility blockers](BL4S_2027_FACILITY_FEASIBILITY_AND_BLOCKERS.md)
- [Integrated execution plan](BL4S_2027_INTEGRATED_EXECUTION_PLAN.md)
- [GyroidMCS project plan](GYROIDMCS_PROJECT_PLAN.md)
