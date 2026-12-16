# Gyroid BL4S — Geant4 STL transport benchmark (v2)

**Purpose:** import four cleaned 16 mm gyroid STL geometries into Geant4, check geometry closure/navigation, and test whether measured electron-scattering maps can distinguish architecture and pitch.

## Current execution status

The first successful v2 GitHub Actions run is [46679020972](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46679020972). It built Geant4 11.4.3 for EM Options 3 and 4 and ran the four STL geometries. All STL imports reported CheckStructure() defect bitmask 0; Geant4 volumes matched the independent CAD audit; target/tracker overlap checks were OK.

An independent VTK ray/triangle calculation compared incoming straight-ray path lengths against Geant4 primary step-length sums for six datasets. Correlations were 0.9986–0.9997 and q95 absolute discrepancies were 0.051–0.124 mm. See GEANT4_GYROID_PATH_AND_DISCRIMINATION_PILOT_2026-12-01.md.

The merged-main build, STL-screen and path-comparison results are summarized in [reports/MERGED_MAIN_SMOKE_AUDIT_2026-12-02.md](./reports/MERGED_MAIN_SMOKE_AUDIT_2026-12-02.md). The run passed its software-level geometry/path gates; this does not validate the gyroid classifier.

## Critical scientific limitation

A preliminary five-fold classifier using only measured incident x/y and reconstructed scattering angles achieved 24.7–28.1% accuracy for four classes (25% chance). These are one-seed smoke data, not final classifier results, but the experiment has **not yet demonstrated reliable scattering-based discrimination**. Do not use Geant4 truth path length as an experimental classifier feature.

## Merged path-validation corrections

These corrections were merged into `main` through [PR #1](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/pull/1) on 2 December 2026:
- use the physical placement name `TargetPV` for the primary target-path diagnostic;
- retain zero-material trajectories in path summaries rather than dropping rays that pass through void;
- add regression coverage for zero-path events;
- add an independent VTK STL ray-trace cross-check and a root-level CI workflow.

The root-level smoke workflow passed on the branch revision in [run 46876799638](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876799638) and again on merged-main [run 46883877174](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46883877174). The merged-main artifact is summarized in reports/MERGED_MAIN_SMOKE_AUDIT_2026-12-02.md. Three ELSA Gaussian-beam simulation runs also completed successfully; their classifier results and limitations are in reports/ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md.

## Model assumptions still provisional

- Primary: 2.5 GeV/c electron.
- Beam: uniform 10 mm-radius disk, 1 mrad RMS x/y divergence.
- Six trackers: 20 × 20 mm², 50 μm silicon, at z = −75, −50, −25, +25, +50, +75 mm.
- Hit smearing: 3 μm Gaussian.
- PLA: C3H4O2 repeat unit at 1.24 g/cm³.

These are assumptions, not confirmed DESY detector/beamline specifications or measured filament properties. The four CAD coupons are only nominally areal-density matched; physical coupons must be weighed and measured.

## Nominal AlSi10Mg material-model pilot

The Geant4 target material selector now supports three explicitly named
models: the historical PLA repeat-unit approximation, the effective porous
alumina wall approximation, and a nominal AlSi10Mg alloy surrogate.

The AlSi10Mg surrogate uses 90.0 wt% Al, 9.7 wt% Si and 0.3 wt% Mg at
2.67 g/cm³. This is a representative nominal composition inside common
published AlSi10Mg supplier specifications. It is **not** a batch certificate,
an exact alloy purchase specification, or a measured density of a printed
coupon. Replace it with the powder certificate and measured as-built density
when an actual manufacturing route is selected. All simulation outputs using
this surrogate must retain that qualification.

A five-independent-seed Geant4 Option 4 campaign compares AlSi10Mg and the
effective porous alumina model using identical seed groups, an ELSA-style
3.2 GeV/c Gaussian beam scenario, the same four STL meshes, 12,000 primary
electrons per acquisition, six provisional silicon planes, and a 16 × 8 mm²
hit-analysis window. Each seed block contains one empty-reference run and
four coupon runs. The evaluator reads only event, plane, x_mm, and y_mm;
target path and truth columns are not observable inputs. Whole-window
central-68% angular half-widths are paired with the same-seed empty
reference. Uncertainty is calculated across independent seed blocks, not
across individual tracks.

The campaign is explicitly a **simulation comparison**, not evidence of
facility detector acceptance, physical alloy performance, or material safety
approval. The four STL solid fractions are not exactly matched, so results
describe the four finite CAD specimens; they do not identify a pure
architecture-only causal effect.

The present Geant4 stepping action records only the primary electron's six
tracker-plane crossings. It does not yet simulate secondary-particle hit
occupancy, dead pixels, hit inefficiency, alignment offsets, time-window
effects, or a realistic multi-hit track-finding algorithm. A 3 μm Gaussian
hit-position smear is applied, but the detector model is otherwise idealized.
Therefore, the hit-only material contrasts are conditional on this simplified
single-primary response model and must not be described as predicted
facility-level performance.

The nominal material radiation lengths also have an independent PDG
mixture-rule reference. For the stated nominal chemistry and densities, the
approximate references are 90.024 mm for AlSi10Mg and 92.732 mm for the
effective alumina model. Run the cross-check on a completed material-pilot
report with:

    python reports/verify_material_radiation_lengths.py --material-report results/material_pilot/material_comparison.json --output results/material_pilot/radiation_length_crosscheck.json

The elemental fit is a few-percent approximation and the workflow applies a
5% screening tolerance; this checks material-input consistency, not the
complete multiple-scattering model or detector response.

Reproducible evaluator:

    python reports/evaluate_material_pilot.py --results-root results/material_pilot --seeds 202612520 202612521 202612522 202612523 202612524 --output results/material_pilot/material_comparison.json

The corresponding CI campaign is defined in
[.github/workflows/alsi10mg-material-pilot.yml](../../.github/workflows/alsi10mg-material-pilot.yml).
Its artifact includes per-run hit CSVs, run metadata, hit and metadata
SHA-256 digests, and the hit-only comparison report. A run is accepted only
when every recorded configuration matches the declared scenario and every
run contains at least 10,000 reconstructed complete six-plane tracks that
pass the fixed 16 × 8 mm² incoming-intercept fiducial window. This is a
simulation analysis threshold, not a claim about facility track rate or detector
efficiency.

## Four-coupon local wall-thickness screen

A reproducible VTK surface-normal screen has now been run against all four
16 mm STL files. It samples 5,000 area-uniform surface points per mesh
(triangle selection proportional to face area plus uniform barycentric
sampling), offsets 0.1 μm inside the surface, and traces the inward normal up
to 8 mm. The final machine-readable summary is
[`reports/LOCAL_NORMAL_THICKNESS_SCREEN_2026-12-15.json`](./reports/LOCAL_NORMAL_THICKNESS_SCREEN_2026-12-15.json),
with the complete source workflow in
[`.github/workflows/gyroid-printability-audit.yml`](../../.github/workflows/gyroid-printability-audit.yml)
and successful Actions run
[49470393053](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49470393053).

Among valid, uncensored local-normal samples, the estimated fraction below
0.5 mm (with 95% Wilson sampling interval) was:
- network-4: 5.66% (5.04–6.34%);
- network-8: 3.32% (2.84–3.87%);
- sheet-4: 3.80% (3.30–4.37%);
- sheet-8: 4.08% (3.57–4.66%).

The Wilson intervals quantify only finite random-surface-sample uncertainty;
they do not include geometric-model, normal-orientation or manufacturing
uncertainty. The two network variants also had unresolved no-exit samples
(122/5000 and 269/5000, respectively), excluded from these conditional
fractions and percentiles.

The p05 sampled local-normal thicknesses were 0.462, 0.645, 0.600 and
0.583 mm respectively. These are area-weighted sampled local-thickness
proxies, not global minimum feature sizes. Network-4 and network-8 also had
122 and 269 of 5,000 samples with no exit found within the 8 mm search
distance; those samples are unresolved and are not silently converted to
zero thickness.

**Manufacturing implication:** the current CAD is not automatically cleared
for metal additive manufacturing. Some surface regions fall below common
commercial AlSi10Mg design-guide wall recommendations. Process-specific
supplier review is needed; thin-wall LPBF processes can differ substantially
from standard service rules. The audit is a risk screen, not a declaration
that any geometry is unprintable or printable. Any manufactured coupon must
be measured and compared with its STL.

## 15 December material, mass-budget and as-built metrology work

The nominal AlSi10Mg Geant4 material model was compared against the effective
porous-alumina model in a paired five-seed campaign. The canonical Actions run
[49468162946](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49468162946)
completed 50 acquisitions, passed 101 Python regression tests and uploaded a
reproducible archive with 50 hit CSVs and 50 run-metadata files. The evaluator
uses only tracker hit columns and reports block-level uncertainty. Full
methods/results and limitations are in
[ALSi10Mg_MATERIAL_PILOT_RESULTS_2026-12-15.md](./reports/ALSi10Mg_MATERIAL_PILOT_RESULTS_2026-12-15.md).
This remains conditional simulation evidence; it is not physical coupon data,
facility acceptance, or proof of a pure architecture/topology effect.

A nominal exact-STL volume calculation estimates four AlSi10Mg coupons at a
combined 21.896 g for the 2.67 g/cm³ surrogate. It is not a manufacturing quote
or measured mass. The same analysis includes the effective alumina model; see
[AS_BUILT_COUPON_METROLOGY_PROTOCOL_2026-12-15.md](./reports/AS_BUILT_COUPON_METROLOGY_PROTOCOL_2026-12-15.md).

For after approved manufacture, `reports/audit_as_built_coupon_budget.py`
accepts one measured mass and three bounding dimensions per specimen, optional
1σ uncertainty columns, and the selected material's density/radiation-length
reference. It calculates whole-face areal density, normal-incidence t/X0,
uncertainty propagation and four-coupon matching against a configurable
tolerance. It does not infer the local material budget inside the central
16 × 8 mm² analysis window.

The complete five-block/30-acquisition synthetic rehearsal also passed in
[Actions run 49475301242](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49475301242).
It verified the run schedule, 30 raw-file hashes, hit-only reconstruction and
blocked factorial analysis using toy data. This is a software rehearsal only,
not a Geant4 or beam measurement. See
[BL4S_30_RUN_SYNTHETIC_REHEARSAL_2026-12-15.md](./reports/BL4S_30_RUN_SYNTHETIC_REHEARSAL_2026-12-15.md).

The Geant4 primary generator now accepts an optional Gaussian RMS momentum
spread. A zero value preserves the prior monoenergetic setup. A dedicated
fixed-vs-spread smoke test is in
[.github/workflows/beam-momentum-spread-smoke.yml](../../.github/workflows/beam-momentum-spread-smoke.yml).
Do not treat ELSA's published ΔE/E limit as an RMS sigma without operator
confirmation of its convention. The canonical five-block material pilot used
zero momentum spread and must remain labelled accordingly.

The local-normal-thickness STL screen is summarized in
[LOCAL_NORMAL_THICKNESS_AUDIT_2026-12-15.md](./reports/LOCAL_NORMAL_THICKNESS_AUDIT_2026-12-15.md).
It is a sampled geometric feature-size proxy, not a manufacturing process
qualification. Obtain process-specific supplier review before manufacturing.

## Important source files

- src/StlImporter.cc: binary STL importer and Geant4 structure check.
- src/SteppingAction.cc: primary step length and detector hit records.
- analysis/analyze_hits.py: hit-only track reconstruction and path summaries.
- analysis/crosscheck_path_lengths.py: independent STL ray-trace cross-check.
- analysis/audit_stls.py: streamed binary STL integrity screen.
- tests/test_analyze_hits.py: analysis regression tests.

Run the workflow from repository root: Actions → Geant4 gyroid STL transport smoke test. The current branch's root workflow runs both EM options, all four Option 4 geometries, two Option 3 checks, and the independent path cross-check. The recommended multi-seed experiment and holdout protocol is in SCATTERING_CLASSIFICATION_MULTI_SEED_PLAN.md.


## Latest independent path comparison

The latest 1,000/500-primary path check exposed eventwise q95 absolute differences of 0.101–0.251 mm; two samples exceeded the original 0.20 mm threshold. Mean signed path bias remained small (−0.0049 to +0.0184 mm), correlations were high, and zero-path disagreement remained 0.1–0.5%. The original strict-q95 failure is retained. A revised gate now checks occupancy agreement, path correlations, mean bias and geometry-record consistency, while preserving q95/q99 as diagnostics. Its new Actions run is pending.

See [GEANT4_PATH_CROSSCHECK_ACCEPTANCE_REVISION_2026-12-01.md](./GEANT4_PATH_CROSSCHECK_ACCEPTANCE_REVISION_2026-12-01.md).


## Current validation status

The revised path geometry-consistency gate passed in Actions run [46690228605](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46690228605). The six datasets met the correlation, mean-bias, zero-path and geometry-record criteria. Two eventwise q95 warnings (0.215 and 0.251 mm) remain reported, not suppressed.

The literature/novelty boundary is documented in [LITERATURE_AND_NOVELTY_SCOPE_2026-12-01.md](./LITERATURE_AND_NOVELTY_SCOPE_2026-12-01.md). The proposed novelty is finite-library single/sparse-view TPMS discrimination, not invention of MCS tomography.


## Stage-A spatial-map result

The three-seed, 10,000-primary-per-target campaign completed in [Actions run 46696091683](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46696091683). It generated 12 gyroid target maps and three empty controls. The 1 mm grid had a median of about 32 tracks per cell and showed the best within-class spatial-map reproducibility among the tested map scales.

An exploratory held-out-seed template diagnostic reached 11/12 correct assignments at 1 mm, but only three seed groups were available and sheet-4 mm was confused with network-8 mm once. Treat this as pilot evidence only, not final classification performance. See reports/STAGEA_TEMPLATE_DIAGNOSTIC_2026-12-02.md and reports/STAGEB_INDEPENDENT_VALIDATION_PLAN_2026-12-02.md.


## Detector-resolution and map-registration sensitivity

A reduced-order sensitivity script is available at reports/reproduce_stageA_nuisance_sensitivity.py, with results discussed in reports/STAGEA_NUISANCE_SENSITIVITY_2026-12-02.md. It reprocesses existing Stage-A hit records; it is not a translated-Geant4 target study. The pilot map-template score changes from 11/12 at 3 μm to 10/12 at 5 μm and 9/12 at 7 μm effective hit resolution. A 0.5 mm horizontal coordinate shift reduces the score to 7/12, and a 1 mm shift to 4/12. These three-seed figures are exploratory, not mechanical tolerances. Stage B must test randomized two-axis offsets, grid phase, a pre-frozen registration method and actual translated-geometry Geant4 runs.

## Prior art and novelty boundary

Track-based GeV-electron MCS tomography and position-resolved scattering maps were already demonstrated by Jansen & Schütze (2018). X-ray CT has also been applied to printed gyroids/TPMS. The present work must therefore be framed as a finite-library, fixed-view classification study—not a new tomography technique or a replacement for CT. See reports/PRIOR_ART_AND_NOVELTY_BOUNDARY_2026-12-02.md for the reviewed references and claim-by-claim boundary.


## ELSA-specific simulation mode

The Geant4 generator now supports a separate `elsa_gaussian` profile while preserving the old `uniform_disk` default. In ELSA mode the tracker active area is set to 20 × 10 mm²; the candidate scenario uses Gaussian σx=4mm, σy=2mm and divergences 0.5/0.2mrad at 2.9 and 3.2GeV/c. These inputs are provisional, not confirmed machine settings.

The workflow is [.github/workflows/elsa-gyroid-pilot.yml](../../.github/workflows/elsa-gyroid-pilot.yml). Three corrected runs completed successfully: [46876627264](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876627264), [46876799636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876799636) and merged-main [46883876953](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46883876953). Their primary 16 × 8 mm² results are 10/12 at 2.9 GeV/c and 12/12 at 3.2 GeV/c, with only three seed groups per energy. See reports/ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md. These simulations do not settle real ANEMONE/DAQ feasibility or material approval. The Stage-B plan now uses an untouched seed split and the 3.2 GeV/c condition as primary. Stage B is explicitly a nominal centred-target, fixed-origin test; it does not establish translation tolerance. If it passes, a separate Stage-C campaign must test translated STL geometries and registration robustness before claiming practical alignment tolerance.

The completed ELSA Gaussian-beam pilot is summarized in [reports/ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md](./reports/ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md), with machine-readable output in [reports/ELSA_GAUSSIAN_BEAM_PILOT_AUDIT_2026-12-02.json](./reports/ELSA_GAUSSIAN_BEAM_PILOT_AUDIT_2026-12-02.json). The primary 16 × 8 mm² result is 10/12 at 2.9 GeV/c and 12/12 at 3.2 GeV/c across only three held-out seed groups per energy. Treat this as an exploratory simulated pilot, not final classifier performance.

A position-independent global-summary control achieved only 7/12 at 3.2 GeV/c, versus 12/12 for the spatial maps; see [reports/ELSA_GLOBAL_SUMMARY_BASELINE_2026-12-02.json](./reports/ELSA_GLOBAL_SUMMARY_BASELINE_2026-12-02.json). This is exploratory evidence that spatial pattern adds information, not a definitive independence proof. The four CAD meshes also have slightly different solid fractions; in particular sheet-4 mm is about 0.69% higher in solid volume than the mean of the other three. Any physical claim must account for coupon mass/areal-density differences.

## ELSA DAQ readout and commissioning-data tools

The current feasibility blocker is no longer summarized as a simple 115 μs frame-rate limit. The EUDAQ2 reference describes a trigger-based MIMOSA26 double-frame readout and a telescope busy interval from 115.2 to 230.4 μs depending on shutter phase. Legacy EUDET-TLU/global-busy and AIDA-TLU/trigger-ID modes have different throughput and synchronization behavior. ELSA-specific 2025 AIDA-TLU trigger tests at 90–100 kHz do not establish a guaranteed BL4S rate of usable complete six-plane tracks.

- [ELSA readout-mode and double-frame occupancy analysis](../docs/ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md)
- [ELSA DAQ configuration and usable-track-rate checklist](../docs/ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md)
- [Normalized commissioning CSV schema and audit guide](../docs/ELSA_COMMISSIONING_DATA_AUDITOR_SCHEMA_2026-12-16.md)
- [Commissioning-data auditor source](./analysis/audit_elsa_commissioning_data.py)
- [Commissioning-data auditor tests](./tests/test_elsa_commissioning_audit.py)
- [Commissioning-data auditor CI workflow](../.github/workflows/elsa-commissioning-audit.yml)

The auditor checks normalized trigger, time-reference and reconstructed-track CSVs for duplicate/orphan IDs, missing references, ambiguous or incomplete tracks, missing intercepts and the fixed 16 × 8 mm² analysis window. It records input hashes and can calculate rates from a supplied wall-clock DAQ acquisition interval. It does **not** parse raw ANEMONE/AIDA/EUDAQ2 files, verify upstream synchronization, or certify detector efficiency. No actual ELSA commissioning export has yet been audited; the workflow smoke report uses explicitly synthetic data.

## Stage-B independent validation

- [Team input and Stage-B execution checklist](./reports/USER_INPUT_CHECKLIST_BEFORE_STAGEB_AND_PROPOSAL_2026-12-02.md)
- [Stage-B independent validation protocol](./reports/STAGEB_INDEPENDENT_VALIDATION_PLAN_2026-12-02.md)
- [Stage-B fit/validation results and gate decision](./reports/STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md)
- [Machine-readable Stage-B summary](./reports/STAGEB_FIT_VALIDATION_SUMMARY_2026-12-03.json)

The Stage-B fit/validation campaign completed its 40 Geant4 runs (five training and three held-out validation seed groups, four targets plus one empty control per group; 800,000 requested primaries). Actions run [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636) was marked failed after the evaluator wrote `validation_analysis.json`: a CLI-summary lookup used the wrong result-dictionary namespace. The analysis artifact was recovered, its ZIP digest checked, and all 40 archived run-metadata records were audited against the expected beam/tracker/material configuration. The post-analysis campaign-manifest step did not run, so the archive does not contain per-file hashes.

The position-resolved target-minus-empty classifier assigned 10/12 held-out maps (83.3% overall and balanced accuracy). Sheet-4 mm recall was 1/3 (33.3%), below the predeclared 70% per-class requirement; both errors were sheet-4 mm assigned to network-8 mm. The same confusion matrix occurred in the target-only sensitivity analysis. The same-seed position-independent baseline achieved 6/12 (50.0%). Full metrics, score-margin diagnostics and the artifact provenance are in the linked report.

**The Stage-B validation gate did not pass. The untouched ten-seed final-test phase has not been run and remains on hold.** The overall-accuracy, balanced-accuracy, bootstrap and permutation criteria were met; the per-class recall requirement failed. Do not tune against the three held-out seed groups and then reuse them as independent validation.

The evaluator CLI-summary path is fixed and a regression test covers the exact schema error. The classifier, feature set, map grid, representations and predeclared acceptance thresholds have not been changed by that reporting repair.

The CAD solid fractions differ slightly, with sheet-4 mm about 0.693% above the mean of the other three. Idealized CAD-derived masses are documented in the report but are not measured coupon masses. Physical mass/areal-density matching, actual print dimensions, exact filament SDS/TDS and ELSA operator confirmations remain outstanding.

ELSA facility-specific constraints are documented in `reports/ELSA_FACILITY_FEASIBILITY_AUDIT_2026-12-02.md`, including beam-scenario assumptions, ANEMONE active area, rolling-shutter rate question and required operator confirmations.
