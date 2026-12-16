# Bl4S-Submission--Team-Manifold

## Current BL4S 2027 submission status — 16 December 2026

The earlier AI-generated proposal text has been withdrawn and is **not for submission**. BL4S permits transparent AI use for brainstorming and feasibility checks, but explicitly prohibits AI-written/generated proposal text; students must author the submission and disclose AI assistance as required. Use the [master work register](./docs/MASTER_WORK_REGISTER_2026-12-12.md), [official submission checklist](./docs/BL4S_2027_OFFICIAL_SUBMISSION_CHECKLIST.md), [facility comparison](./docs/BL4S_2027_FACILITY_COMPARISON.md), and [claim-to-evidence ledger](./docs/BL4S_CLAIM_EVIDENCE_LEDGER.md) as technical reference only.

**Scientific status:** the Stage-B four-class validation gate failed (10/12 overall; sheet-4 recall 1/3), so four-class identification is **not validated**. The sealed final-test groups remain untouched. A later Stage-C result of 20/20 is training-only replay on the development seed groups used for model/representation selection; it is **not independent validation** and does not reverse the Stage-B gate. The current defensible question remains whether network-versus-sheet architecture produces a reproducible matched-reference scattering-width contrast and whether pitch adds a detectable effect. The earlier unbudgeted 38.6% two-view improvement has been withdrawn. The corrected equal-total-exposure CAD screen selects normal incidence only among the seven tested views.

**Facility status:** ELSA's assigned TLU mode, telescope firmware/software, time-reference synchronization and sustained usable complete-six-plane track rate remain unconfirmed. Published AIDA-TLU trigger tests at 90–100 kHz are not guarantees of usable BL4S track rate. The MIMOSA26 double-frame readout has a 115.2–230.4 μs shutter-phase-dependent busy interval; see the linked readout analysis and commissioning checklist below. A normalized CSV auditor has been added, but **no actual ELSA commissioning data have yet been audited** and the tool does not parse raw DAQ formats.

The physical experiment is not yet fully feasibility-confirmed: sample mounting, written approval of the provisional AlSi10Mg manufacturing candidate, actual coupon manufacture/mass/dimensions, and facility configuration remain open. The EUDET telescope material-budget figures used in sensitivity accounting are literature references and exclude the DUT/sample; they are not an ANEMONE material map.


Current consolidated decision record: [BL4S 2027 readiness hardening audit (16 December 2026)](./docs/BL4S_2027_READINESS_HARDENING_AUDIT_2026-12-16.md). It separates scientific readiness, entry readiness and physical/facility readiness.

## BL4S evidence pack

See the [BL4S 2027 evidence and readiness dossier](./docs/BL4S_EVIDENCE_AND_READINESS_DOSSIER_2026-12-13.md) for the current scientific result boundaries, verified package CI, physical/facility blockers and submission acceptance gates. This is technical reference material, not proposal text.

## GyroidMCS — open-source research software

This repository now hosts **GyroidMCS**, an early-stage scientific Python library for geometry-aware analysis and experimental design in particle multiple-scattering studies of architected materials.

The software is being developed alongside the BL4S gyroid benchmark, but is intended to become reusable beyond the original four samples.

- [Master BL4S + GyroidMCS work register](./docs/MASTER_WORK_REGISTER_2026-12-12.md)
- [BL4S facility comparison](./docs/BL4S_2027_FACILITY_COMPARISON.md)
- [BL4S proposal technical evidence brief](./docs/BL4S_2027_PROPOSAL_TECHNICAL_EVIDENCE_BRIEF_2026-12-13.md)
- [Provisional experiment protocol and run budget](./docs/BL4S_2027_PROVISIONAL_EXPERIMENT_PROTOCOL_2026-12-13.md)
- [Integrated BL4S/GyroidMCS plan](./docs/BL4S_2027_INTEGRATED_EXECUTION_PLAN.md)
- [BL4S facility feasibility and blockers](./docs/BL4S_2027_FACILITY_FEASIBILITY_AND_BLOCKERS.md)
- [Formal project plan and release roadmap](./docs/GYROIDMCS_PROJECT_PLAN.md)
- [GyroidMCS 1.0.0 release gates](./docs/GYROIDMCS_1_0_0_RELEASE_GATES.md)
- [Getting started](./docs/GYROIDMCS_GETTING_STARTED.md)
- [Complete CLI reference](./docs/CLI_REFERENCE.md)
- [Public API reference](./docs/API_REFERENCE.md)
- [Detector nuisance-model specification](./docs/DETECTOR_NUISANCE_MODEL_SPEC.md)
- [Manifest and report JSON Schemas](./schemas/)
- [Software citation metadata](./CITATION.cff)
- [Output schema/versioning policy](./docs/OUTPUT_SCHEMA_VERSIONING_POLICY.md)
- [Standard provenance-record schema](./schemas/gyroidmcs-provenance-1.0.schema.json)
- [Synthetic detector-run example dataset](./examples/detector_runs/README.md)
- [Synthetic STL comparison example](./examples/geometry_comparison/README.md)
- [Provenance verification example](./examples/provenance_verification/README.md)
- [Package changelog](./CHANGELOG.md)
- [Scientific benchmark status](./GYROID_GEANT4_BENCHMARK_v2/BENCHMARK_STATUS.md)
- [Stage-B training-bank repeatability audit](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_REPEATABILITY_AUDIT_2026-12-13.md)
- [Stage-B architecture/pitch factor-effects audit](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_FACTOR_EFFECTS_AUDIT_2026-12-13.md)
- [Stage-B validation architecture/pitch review](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_VALIDATION_ARCHITECTURE_PITCH_REVIEW_2026-12-13.md)
- [Stage-B truth-path mechanism diagnostic](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_TRUTH_PATH_MECHANISM_2026-12-13.md)
- [Stage-B track-count event-budget audit](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_EVENT_BUDGET_AUDIT_2026-12-13.md)
- [CAD solid-fraction factor confound audit](./GYROID_GEANT4_BENCHMARK_v2/reports/CAD_SOLID_FRACTION_FACTOR_CONFOUND_AUDIT_2026-12-13.md)
- [Stage-B training reproduction through the public GyroidMCS factorial API](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_GYROIDMCS_FACTORIAL_API_REPRODUCTION_2026-12-13.md)
- [Stage-B validation architecture/pitch review and API reproduction](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_VALIDATION_ARCHITECTURE_PITCH_REVIEW_2026-12-13.md)

### Current package foundation (0.1.0)

The installable Python package currently provides binary STL reading, tolerance-sweep boundary-topology auditing, deterministic Gaussian/uniform-disk beam sampling, optional VTK chord ray tracing with ordered chunk streaming and spatial beam path/chord maps, ray-count convergence, paired multi-geometry and ray-intersection tolerance sensitivity analyses, manifest-driven geometry comparison, empirical Wasserstein separation metrics, fixed-total-exposure minimax view/track allocation, hit-only six-plane reconstruction, matched target/empty detector-run manifests, run-level covariance maps, equal-seed bootstrap aggregation, per-feature cross-seed spatial-map repeatability diagnostics, blocked 2×2 architecture/pitch scattering-width analysis with matched pre/post empty references, and evidence-layer provenance records with a byte-level verifier, fourteen JSON Schemas shipped inside the wheel, and CLI workflows (compare-geometries, analyze-runs, verify-provenance).

Install a development copy from the repository root:

    python -m pip install -e ".[dev]"

Run the package tests:

    python -m pytest

The package is pre-alpha. It does **not** yet provide Geant4 execution or a validated material classifier. CAD path maps and hit-only covariance observables are implemented, but neither establishes reliable four-class identification.

The source package is MIT-licensed. This does not automatically relicense the existing STL geometries, simulation outputs or third-party assets; their provenance and redistribution rights are handled separately.

---


## Geant4 benchmark work

### v1 — homogeneous PLA slab baseline

The v1 Geant4 slab benchmark is preserved in [GYROID_GEANT4_BENCHMARK/](./GYROID_GEANT4_BENCHMARK/). The original Actions runs are [46463789054](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46463789054) and [46461821898](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46461821898).

### v2 — actual gyroid STL transport

The four cleaned STL geometries, Geant4 C++ source, hit-only analysis, regression tests and run results are in [GYROID_GEANT4_BENCHMARK_v2/](./GYROID_GEANT4_BENCHMARK_v2/).

The first successful v2 Actions run [46679020972](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46679020972) imported all four gyroids with Geant4 CheckStructure() defect bitmask 0 and passed tracker-overlap checks. An independent VTK ray-trace matched Geant4 primary material paths with correlations above 0.9986 and 95th-percentile absolute differences below 0.125 mm.

**Important:** the initial per-track classifier was near four-class chance. The later three-seed spatial-map pilot reached 11/12 exploratory leave-one-seed-out assignments at 1 mm binning, but one sheet-4 mm map was confused with network-8 mm. The scale was selected after exploratory comparisons, and three seed groups are not a final generalization test. Reliable experimental discrimination remains unproven. [PR #1](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/pull/1) was merged into `main` on 2 December 2026; it corrects the Geant4 target-volume path lookup, retains zero-material trajectories, adds the independent STL ray-trace gate, and includes the conditional ELSA feasibility pilot. See the v2 reports before interpreting the results.


## BL4S 2027 research notes

- [Geant4 v2 benchmark status](./GYROID_GEANT4_BENCHMARK_v2/BENCHMARK_STATUS.md)
- [ELSA Gaussian-beam pilot results and audit](./GYROID_GEANT4_BENCHMARK_v2/reports/ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md)
- [Position-independent global-summary control](./GYROID_GEANT4_BENCHMARK_v2/reports/ELSA_GLOBAL_SUMMARY_BASELINE_2026-12-02.json)
- [Global-summary baseline evaluator](./GYROID_GEANT4_BENCHMARK_v2/reports/evaluate_elsa_global_summary_baseline.py)
- [Stage-B independent validation protocol](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_INDEPENDENT_VALIDATION_PLAN_2026-12-02.md)
- [Team input and Stage-B execution checklist](./GYROID_GEANT4_BENCHMARK_v2/reports/USER_INPUT_CHECKLIST_BEFORE_STAGEB_AND_PROPOSAL_2026-12-02.md)
- [Stage-B fixed-window evaluator](./GYROID_GEANT4_BENCHMARK_v2/reports/evaluate_stageB_fixed_window.py)
- [Stage-B manually gated workflow](./.github/workflows/stageb-elsa-independent-validation.yml)
- [Merged-main Geant4 smoke and path audit](./GYROID_GEANT4_BENCHMARK_v2/reports/MERGED_MAIN_SMOKE_AUDIT_2026-12-02.md)
- [Path-validation and detector-only classification pilot](./GYROID_GEANT4_BENCHMARK_v2/GEANT4_GYROID_PATH_AND_DISCRIMINATION_PILOT_2026-12-01.md)
- [Literature and novelty scope](./GYROID_GEANT4_BENCHMARK_v2/LITERATURE_AND_NOVELTY_SCOPE_2026-12-01.md)
- [BL4S facility-feasibility audit](./GYROID_GEANT4_BENCHMARK_v2/BL4S_FACILITY_FEASIBILITY_AUDIT.md)
- [Multi-seed classification plan](./GYROID_GEANT4_BENCHMARK_v2/SCATTERING_CLASSIFICATION_MULTI_SEED_PLAN.md)
- [Single-view MCS identifiability and topology limits](./GYROID_GEANT4_BENCHMARK_v2/SINGLE_VIEW_IDENTIFIABILITY_AND_PHYSICS.md)
- [Stage-A spatial-map pilot code and protocol](./GYROID_GEANT4_BENCHMARK_v2/stageA/README.md)
- [Stage-A analysis protocol freeze](./GYROID_GEANT4_BENCHMARK_v2/STAGEA_ANALYSIS_PROTOCOL_FREEZE_2026-12-01.md)

The Stage-A campaign is complete, but it remains exploratory: its three seed groups establish a useful development result, not a final classifier performance estimate.


## Latest Stage-A research result

The Stage-A gyroid spatial-map campaign completed successfully: [GitHub Actions run 46696091683](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46696091683). Its three-seed pilot produced a promising 11/12 exploratory leave-one-seed-out map-template result at 1 mm binning, but one sheet-4 mm map was confused with network-8 mm. The sample contains only three seed groups; this is not a final classification result.

The independent geometry/path validation gate also passed: [run 46690228605](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46690228605). See the Stage-A report and Stage-B independent validation plan in GYROID_GEANT4_BENCHMARK_v2/reports/.


## Stage-A nuisance sensitivity

The Stage-A pilot is also sensitive to detector and map-registration assumptions. In reduced-order reprocessing of its existing hit files, the exploratory 11/12 map-template score became 10/12 at 5 μm and 9/12 at 7 μm effective hit resolution; a 0.5 mm horizontal map shift gave 7/12 and a 1 mm shift 4/12. This is not full Geant4 re-transport and does not establish a mechanical tolerance. See GYROID_GEANT4_BENCHMARK_v2/reports/STAGEA_NUISANCE_SENSITIVITY_2026-12-02.md and the reproducibility script in the same reports folder.

## Prior-art boundary

The core GeV-electron track-based multiple-scattering map technique is prior art (Jansen & Schütze, 2018). X-ray CT has also been used for printed gyroid/TPMS characterization. The current candidate contribution is a constrained, detector-observable comparison of four specified finite gyroid specimens. Their CAD solid fractions are not fully matched (mean sheet fraction is 0.4508% above mean network fraction), so the project must not claim a pure architecture/topology effect without additional material-budget controls. This is not invention of MCS tomography or a claim of superiority to CT. See GYROID_GEANT4_BENCHMARK_v2/reports/PRIOR_ART_AND_NOVELTY_BOUNDARY_2026-12-02.md.


## ELSA feasibility work

A separate ELSA Gaussian-beam Geant4 scenario has been added, with 20 × 10 mm² tracking planes and separate 2.9/3.2 GeV/c pilot settings. The original uniform-disk mode remains the default. Three corrected ELSA runs completed successfully: [46876627264](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876627264), [46876799636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876799636) and merged-main [46883876953](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46883876953). The primary 16 × 8 mm² diagnostic gave 10/12 at 2.9 GeV/c and 12/12 at 3.2 GeV/c across only three held-out seed groups per energy; sheet-4 mm remains the weak class. This is exploratory simulated pilot evidence, not final validation. See the ELSA pilot result report.

The Stage-A retrospective crop study found a promising 16 × 8 mm² analysis window for ELSA's 20 × 10 mm² telescope. The ideal centered Gaussian-beam calculation gives 97.53% containment in the full 20 × 10 mm² tracker area and 91.11% in the 16 × 8 mm² incoming-intercept analysis window. These are geometric fractions, not tracking efficiency or DAQ acceptance.

The readout review now distinguishes legacy EUDET-TLU/global-busy operation from AIDA-TLU/trigger-ID operation. The 115.2 μs MIMOSA26 rolling-shutter period is not an unconditional trigger-rate ceiling; the EUDAQ2 double-frame telescope busy interval can range from 115.2 to 230.4 μs with shutter phase. ELSA-specific 2025 AIDA-TLU studies report trigger tests around 90–100 kHz, but they do not establish the usable unique complete-six-plane track rate for the BL4S configuration. Require the actual TLU mode, event-builder/time-reference setup and spill-sustained reconstructed-track rate from ELSA.

Use the [ELSA rolling-shutter/rate analysis](./docs/ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md), [operator-facing DAQ confirmation checklist](./docs/ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md), and [normalized commissioning CSV schema/tool guide](./docs/ELSA_COMMISSIONING_DATA_AUDITOR_SCHEMA_2026-12-16.md). The executable audit tool is [audit_elsa_commissioning_data.py](./GYROID_GEANT4_BENCHMARK_v2/analysis/audit_elsa_commissioning_data.py). It audits normalized CSV exports only; no actual facility data are currently available to run through it.

ELSA facility-specific constraints are documented in `GYROID_GEANT4_BENCHMARK_v2/reports/ELSA_FACILITY_FEASIBILITY_AUDIT_2026-12-02.md`, including beam scenario assumptions, ANEMONE active area, rolling-shutter rate question and required operator confirmations.

## Stage-B independent validation

The Stage-B fit/validation simulations completed in [Actions run 46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636), producing 40 Geant4 run outputs (800,000 requested primaries) and a recoverable analysis artifact. The workflow was marked failed only after the JSON analysis had been written: its CLI summary used an incorrect result-dictionary path. The evaluator reporting bug has now been fixed and a regression test added.

**Validation result: 10/12 (83.3%)** for the position-resolved target-minus-empty classifier, versus **6/12 (50.0%)** for the position-independent global-summary baseline on the same three held-out seed groups. However, sheet-4 mm recall was only **1/3 (33.3%)**, below the predeclared 70% per-class threshold. Both errors were sheet-4 mm assigned to network-8 mm. Therefore the overall Stage-B validation gate **did not pass**, and the ten-seed final-test phase remains unlaunched.

See the [full Stage-B fit/validation report](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md) and [machine-readable summary](./GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_FIT_VALIDATION_SUMMARY_2026-12-03.json). The recovered artifact is available from the run page. The beam, tracker and PLA inputs are simulated scenarios, not confirmed facility settings or measured filament properties.

The CAD solid fractions are also not identical: sheet-4 mm is 0.693% above the mean of the other three. The corresponding idealized mass calculations are not actual print measurements; physical coupon weights and dimensions are still needed before making a physical mass-matching claim.


A small, reproducible synthetic detector-run example is checked in under
[examples/detector_runs](./examples/detector_runs/README.md). It exercises
matched target/empty files and seed-level aggregation without claiming a
physical transport result. The detector currently uses ordinary least-squares
fits and does not reject outliers; see the [nuisance-model specification](./docs/DETECTOR_NUISANCE_MODEL_SPEC.md).
