# MASTER WORK REGISTER — BL4S 2027 + GyroidMCS

**Last audited:** 16 December 2026 (ELSA commissioning audit workflow 49750229443)
**Branch:** `main`  
**Purpose:** single authoritative inventory of remaining work. This file supersedes scattered "next steps" in older project notes.  
**Working rule:** every item has an owner, dependency and a completion test. A task is not complete because a plan or code stub exists.


## 16 December 2026 execution update

The ELSA DAQ feasibility work now has a mode-aware readout analysis, a facility-facing configuration checklist and a normalized-data audit utility. These are technical preparation tools; none implies that ELSA has confirmed the assigned DAQ setup or supplied commissioning data.

- The MIMOSA26 readout analysis distinguishes legacy EUDET-TLU/global-busy from AIDA-TLU/trigger-ID operation and models the 115.2 μs minimum through 230.4 μs maximum double-frame telescope busy window. At 100 kHz the Poisson screen reports 11.52 trigger times per 115.2 μs and 23.04 per 230.4 μs. These are occupancy estimates, not track-loss probabilities or accepted-track rates.
- The operator-facing [ELSA DAQ configuration checklist](ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md) defines the questions and empty-beam evidence required to establish the assigned TLU mode, synchronization, event building, loss counters and sustained complete-six-plane track rate.
- The [ELSA commissioning-data schema guide](ELSA_COMMISSIONING_DATA_AUDITOR_SCHEMA_2026-12-16.md) and GYROID_GEANT4_BENCHMARK_v2/analysis/audit_elsa_commissioning_data.py provide a standard-library audit for normalized trigger, time-reference and reconstructed-track CSV tables. Eleven tests cover duplicate/orphan IDs, missing references, ambiguous/unassociated/incomplete tracks, intercept windows, malformed data and duration handling.
- Main-branch auditor workflow [49750229443](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49750229443) passed the 11-test suite and synthetic CLI smoke test. Artifact 16975078977 is explicitly synthetic, not facility evidence (archive SHA-256 `784132a1755b4350616dcd22804151a6bc3a3bcb4bd2bcec1dec0a7c3026f98c`; contained report.json SHA-256 `2e18e61d655262a9420b27a3ccb021489609b3acb0bbeb7fdcb5288029b277ab`).
- Stage-C workflow [49750229348](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49750229348) passed its tests, strict pinned-artifact selection and training-only replay. This does not constitute independent classifier validation.

The immediate external dependency remains ELSA's assigned configuration and an empty-beam commissioning export. Do not substitute the 90–100 kHz trigger-test references for a measured, spill-sustained, analysis-usable complete-six-plane track rate. No actual ELSA commissioning export has yet been audited.

## 13 December 2026 execution update

The minimum useful GyroidMCS research-tool increment is now implemented: public spatial-map repeatability analysis, tests, training-only Stage-B diagnostics and updated documentation. Package CI run [49075472411](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49075472411) passed all eight jobs; the Python 3.11 suite reports 160 passed and 15 skipped. Keep the package at 0.1.0 pre-alpha and freeze feature expansion unless a specific proposal blocker requires a change.

New scientific evidence:
- The frozen seven-map Stage-B classifier identifies sheet-4 mm in only 1/5 leave-one-training-seed-group-out folds; its cross-seed map repeatability is much lower than for the network classes.
- A separate exploratory training-only factor check classified network versus sheet architecture in 20/20 run records using two central-68 width features, while pitch checks were 4/10 for network and 5/10 for sheet. These features were selected after inspecting the development bank; this is hypothesis-generating only, not independent validation.
- Candidate proposal scope: network-versus-sheet architecture as the primary comparison, pitch as secondary, with matched-reference robust scattering-width contrasts and run-level uncertainty. Four-class classification remains unvalidated.

- A separate Geant4 truth-path mechanism diagnostic (not a classifier input) shows the sheet designs have 0.45–0.81% zero-path tracks versus 7.6–9.3% for network designs, despite similar mean path lengths; report and exact training-only script are committed.
- A post-hoc, no-refit review of the three archived Stage-B validation seeds finds the training-selected architecture width contrast positive in both x and y; this is not preregistered or physical validation.

- GYROID_GEANT4_BENCHMARK_v2/reports/estimate_stageB_training_event_budget.py and GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_EVENT_BUDGET_AUDIT_2026-12-13.md; exact training-only reproduction passed in workflow 49080008014. The resulting 10k accepted-track starting point remains simulation-only.
- GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_GYROIDMCS_FACTORIAL_API_REPRODUCTION_2026-12-13.md; the public API reconstructed all 25 training hit files and reproduced the five-seed architecture contrasts in workflow 49082023076. Historical single-empty input duplication is explicitly caveated.
- The public factorial API was also reproduced on the previously used Stage-B validation cohort (15 hit CSVs, training directory deleted) in workflow 49082739032; it reproduces the prior post-hoc architecture/pitch contrasts to rounding and does not access sealed final-test inputs.
- GYROID_GEANT4_BENCHMARK_v2/reports/CAD_SOLID_FRACTION_FACTOR_CONFOUND_AUDIT_2026-12-13.md; complete 2×2 solid-fraction decomposition shows the four CAD specimens are not fully material-matched, and a pure architecture effect cannot be separated from the material fraction using only these four design cells.
New working assets:
- docs/BL4S_2027_PROPOSAL_TECHNICAL_EVIDENCE_BRIEF_2026-12-13.md
- docs/BL4S_2027_PROVISIONAL_EXPERIMENT_PROTOCOL_2026-12-13.md
- GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_REPEATABILITY_AUDIT_2026-12-13.md
- GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_FACTOR_EFFECTS_AUDIT_2026-12-13.md

A separate three-seed post-hoc Stage-B validation review found the training-selected sheet-minus-network central-68% width contrast positive in both axes in every validation seed group; pitch contrasts remained unclear. This does not repair the failed four-class gate or count as physical confirmation.

Facility comparison now confirms that both ELSA and DESY have high-energy electron beams and beam-telescope availability in the main BL4S 2027 guide. ELSA remains the closest match to the current ANEMONE-like simulation; CLEAR would require a different design. No facility has approved the exact configuration yet.

## Status vocabulary

- **DONE** — implemented or verified with an evidence link.
- **IN PROGRESS** — active work; acceptance test remains.
- **OPEN** — work not yet done.
- **BLOCKED: TEAM** — requires student/team/coach action.
- **BLOCKED: FACILITY** — requires confirmation from BL4S, ELSA, DESY or CLEAR staff.
- **GATED** — must not run until explicit approval; especially expensive transport/validation.
- **NOT A SUBMISSION ASSET** — internal AI-generated planning scaffold only.

## A. Project-wide evidence and governance

- [x] **A01 — Inventory current repository.** Audited the recursive Git tree: 266 tracked files; current default branch is `main`.
- [x] **A02 — Establish evidence layers.** Keep CAD geometry, Geant4 simulation and physical measurement separate in every report and API.
- [x] **A03 — Record the failed Stage-B gate.** 10/12 overall; sheet-4 recall 1/3; per-class gate failed. Do not write "validated four-class classifier".
- [x] **A04 — Correct the two-view claim.** Withdraw the earlier unbudgeted 38.6% figure from current-facing claims. Corrected fixed-total-exposure CAD allocation chooses normal incidence only among the seven tested orientations.
- [x] **A05 — Preserve sealed final-test data.** Stage-B final-test groups 202612309–202612318 remain untouched.
- [x] **A06 — Establish simulation authorization boundary.** No new Geant4 transport or fresh Stage-C validation is launched by ordinary documentation/software work.
- [ ] **A07 — Maintain claim-to-evidence ledger.** For every numerical or novelty claim, record source report, raw artifact, script, workflow run, evidence layer and limitations. Update after every new result. Owner: software/research maintainer.
- [ ] **A08 — Audit old documents for stale claims.** Search README, reports, proposal notes and notebooks for "Stage-B pending", "38.6% gain", "four-class success", "mass-matched", and other superseded language. Owner: software/research maintainer.
- [ ] **A09 — Reconcile conflicting project status notes.** Ensure one canonical status page identifies the latest decisions; mark historical material as historical instead of silently deleting it.
- [ ] **A10 — Create a release/submission freeze manifest.** Record commit SHA, source hashes, input geometry hashes, report hashes, workflow IDs and environment versions for each review snapshot.

## B. BL4S 2027 rules, team and submission process

### B1. Official requirements already checked

- [x] **B01 — Verify proposal requirements.** Written experiment proposal: up to 1,000 words; PDF; diagrams may support it; references/formulas/acknowledgements and a reasonable amount of words in figures are outside the word count. Source: official [proposal guidelines](https://beamlineforschools.cern/proposal-submission/) and [submission form](https://beamlineforschools.cern/registration-2027/).
- [x] **B02 — Verify deadline.** 12 March 2027, 23:59 CET (Geneva time). Source: [official terms](https://beamlineforschools.cern/terms-and-conditions/).
- [x] **B03 — Verify optional components.** Optional one-minute team/proposal video; optional outreach proposal up to 200 words. Only the written experiment proposal is used to select winning experiment teams. Source: official proposal guidelines and invitation.
- [x] **B04 — Verify team size/supervision.** At least 5 students for a winning-team invitation; up to 9 students and 1–2 adult supervisors. Source: official terms.
- [x] **B05 — Verify under-16 privacy and travel rules.** Under-16 participants at submission must be anonymous or have parental consent for data processing; only students aged 16+ at the September 2027 visit may travel. The submission form also asks for an at-least-16 student contact in addition to coach contacts. Source: official [terms](https://beamlineforschools.cern/terms-and-conditions/) and [submission form](https://beamlineforschools.cern/registration-2027/).
- [x] **B06 — Verify AI-authorship restriction.** Official guidance permits transparent AI use for brainstorming and feasibility checking, but says AI must not write or generate the proposal; any AI assistance must be disclosed as required. Students must write and understand the submission themselves. Sources: [official experiment-feasibility guidance](https://beamlineforschools.cern/experiment-feasibility/) and [FAQs](https://beamlineforschools.cern/faqs/).
- [x] **B07 — Verify logo/copyright restrictions.** Do not use CERN, DESY, ELSA or University of Bonn logos without permission; BL4S logo is allowed. Third-party images/media require permission. Source: official proposal guidelines and terms.
- [x] **B08 — Verify facility assignment model.** BL4S assigns the facility that best matches the proposal; teams do not select the final site. 2027 facilities are CERN CLEAR, DESY and ELSA. Source: official invitation/submission information.
- [ ] **B09 — Verify all current official rules once more before submission.** Recheck deadline, form fields, exact PDF/parental-consent requirements, and any changes after this audit.

### B2. Student/team actions — not software tasks

- [ ] **B10 — Confirm eligible team membership.** Confirm there are at least 5 student members and identify the likely 5–9 students who would form the winning team.
- [ ] **B11 — Confirm adult coach(es).** At least one coach; preferably two, with at least one school-affiliated teacher if possible. Confirm that a coach can accompany and supervise the team if selected.
- [ ] **B12 — Confirm 16+ student contact.** The form requests a student contact who is at least 16. Identify an eligible student and a reachable email.
- [ ] **B13 — Decide under-16 participation mode.** Each under-16 student must be anonymous or submit parental consent for data processing; personalised participation certificates require consent.
- [ ] **B14 — Check travel eligibility individually.** Identify which students will be 16 or older on the September 2027 visit date. Do not imply every contributor can travel.
- [ ] **B15 — Confirm team/school information.** Team name spelling, school(s), country, student count, gender-count totals, coach details and team email/contact fields must match the form.
- [ ] **B16 — Subscribe to optional BL4S updates and attend useful online sessions.** Team-owned; save dates, notes and any official rule updates.

### B3. Proposal authorship and packaging

- [ ] **B17 — Student-authored proposal.** Students must write the actual proposal together in their own words. AI may support transparent brainstorming, feasibility questions, technical fact-checking, independent critique and calculation checks, but must not write or generate proposal text. Disclose AI assistance as required.
- [ ] **B18 — Re-author from scratch.** The existing AI-generated draft files are internal scaffolds only. Do not submit them or copy their prose. Students should use the task checklist and technical evidence, then author an original proposal themselves.
- [ ] **B19 — Review the student-authored proposal for scientific correctness.** Provide critique and flag unsupported claims without replacing the students' writing.
- [ ] **B20 — Check proposal sections.** Ensure motivation, experimental idea/how the beam is used, and what students hope to take away are present.
- [ ] **B21 — Check word count.** Count the final student-authored proposal using the official convention; target no more than 1,000 words, not the 1,100-word tolerance ceiling.
- [ ] **B22 — Add optional outreach proposal only if real.** Up to 200 words; describe an activity already organised or concretely planned, inclusive of underserved/less-exposed groups. Do not invent a past activity.
- [ ] **B23 — Decide on optional one-minute video.** Only after the written proposal is stable; students introduce themselves and explain the proposal in their own words.
- [ ] **B24 — Prepare the PDF.** Check legibility, figure credits/permissions, page order, word count and no protected facility logos.
- [ ] **B25 — Prepare the approximately 50-word form summary.** It must be student-authored; the existing AI-generated summary is not for submission.
- [ ] **B26 — Complete the actual online form.** Use coach as primary contact, eligible student fallback contact, correct ages and consent options, school/team info, category and summary.
- [ ] **B27 — Keep a verified submission backup.** Save final PDF, optional assets, form values, submission timestamp and confirmation.

## C. Scientific core: gyroid MCS hypothesis and evidence

### C1. Existing results that are completed, with limits

- [x] **C01 — Audit the four supplied STL boundary meshes.** Closed, connected, consistently oriented boundary surfaces under the reported welding-tolerance sweep. Their Euler characteristics/genera belong to finite triangulated boundary surfaces, not direct solid/void Betti numbers.
- [x] **C02 — Compute CAD path/chord distributions.** Common-ray straight-line CAD summaries exist. Mean total paths are close; mean disconnected chord counts differ. These are geometric predictions, not detector measurements.
- [x] **C03 — Build Geant4 v2 geometry/transport smoke pipeline.** All four STL imports and documented geometry checks were exercised.
- [x] **C04 — Independently cross-check Geant4 path diagnostics.** VTK/STL straight-ray checks and revised geometry/path acceptance gate are archived.
- [x] **C05 — Produce Stage-A spatial-map pilot.** Three-seed exploratory map-template analysis exists; it is not final validation.
- [x] **C06 — Produce ELSA-like Gaussian-beam pilot.** 2.9/3.2 GeV/c simulated pilot results exist; only three seed groups per energy.
- [x] **C07 — Run Stage-B independent fit/validation.** Completed and failed the per-class gate: 10/12; sheet-4 recall 1/3.
- [x] **C08 — Compare hit-only detector maps with CAD descriptors.** Archived hit-only covariance/path comparisons exist; results are heterogeneous and descriptive.
- [x] **C09 — Correct the fixed-total-exposure angle-selection analysis.** Current tested CAD screen chooses normal incidence only; no validated two-view gain.
- [x] **C10 — Audit surface-intersection tolerance failure.** A 10 nm deduplication threshold merged a distinct 2.86 nm crossing pair in one sheet-4 ray; the benchmark analysis moved to 1 nm and added regression/offset checks. This is a numerical ray-intersection issue, not an STL edit or Geant4 transport result.

### C2. Research tasks still needed

- [ ] **C11 — Freeze the exact primary scientific endpoint.** Candidate: matched-reference whole-window central-68% scattering-width contrast in x/y; position-resolved maps secondary. The team must approve the endpoint and it must be frozen before fresh validation.
- [ ] **C12 — Define the primary pairwise hypotheses.** Candidate: network-versus-sheet architecture primary; 4 mm versus 8 mm pitch secondary; include a valid negative outcome. Team approval and independent validation remain outstanding.
- [ ] **C13 — Re-check the prior-art boundary.** Targeted searches found established electron MCS tomography and gyroid SAXS/micro-CT work, but no direct MCS gyroid study surfaced. This is not a systematic review and does not establish a first-ever claim. Limit novelty to the application-specific question and verify with a domain expert.
- [ ] **C14 — Quantify expected MCS scale.** Independently calculate expected angular broadening using material radiation length, effective path, beam energy and the stated approximation; compare with tracker resolution and beam divergence. Check against Geant4 outputs and state validity range.
- [ ] **C15 — Audit all physical model inputs.** Material composition/density, PLA additives, support material, solid fraction, sample dimensions, surface/mesh representation, beam spread, detector material and hit response.
- [ ] **C16 — Explain the Stage-B failure.** Development-bank analysis shows sheet-4 map repeatability is poor (1/5 leave-one-training-seed-group-out correct; -0.017 mean pair-level cross-seed map correlation). The physical cause—weak spatial modulation, finite statistics, alignment, material budget or model mismatch—remains unresolved. Do not tune against spent Stage-B validation seeds.
- [x] **C17 — Audit global vs spatial observables on the Stage-B training bank.** Global central-68 width contrasts suggest an exploratory architecture-level effect (20/20 grouped LOO); pitch separation remains weak (network 4/10, sheet 5/10). The Stage-B held-out four-class gate still failed, so this is not independent validation.
- [ ] **C18 — Freeze a repeatability/pairwise analysis protocol.** A provisional five-block, normal-incidence protocol and run-level uncertainty plan now exist in docs/BL4S_2027_PROVISIONAL_EXPERIMENT_PROTOCOL_2026-12-13.md; thresholds and exposure still require facility/rate confirmation and fresh validation.
- [x] **C18a — Draft the internal BL4S analysis preregistration.** Added docs/BL4S_2027_ANALYSIS_PREREGISTRATION_DRAFT_2026-12-13.md with the two-axis primary decision rule, run/block uncertainty, empty-reference drift handling, material-confound limits and null-result interpretation. This is an internal technical draft, not proposal prose; final approval remains with the student team and assigned facility.
- [x] **C18b — Add reproducible balanced specimen run ordering.** Added scripts/generate_bl4s_balanced_run_schedule.py and tests/package/test_bl4s_run_schedule.py, including a CLI execution regression test. The seeded cyclic Latin-square schedule balances four sample positions over each complete four-block cycle. Full GyroidMCS package CI passed all 8 jobs on commit `3a6fc132a7cc314ab334fab65ae3ebcf9c8fcb15` (run [49135167725](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49135167725)), covering Python 3.10–3.12, Windows, minimum dependencies, optional VTK and benchmark mesh reproduction. Generate and archive the actual JSON schedule before acquisition.
- [ ] **C19 — Decide the final scientific scope with the students.** Candidate: specimen-level network/sheet contrast primary, pitch secondary. The CAD solid fractions are not matched (+0.4508% mean sheet vs network), so either redesign/match the CAD samples or explicitly avoid a pure architecture-causality claim.
- [ ] **C20 — Remove the withdrawn 38.6% two-view claim everywhere current-facing.**
- [ ] **C21 — Write a scientific methods/limitations report for the final chosen endpoint.** Include assumptions, negative findings, and all known confounders.

## D. Facility, apparatus and experimental feasibility

### D1. Current facility evidence

- [x] **D01 — Review current ELSA feasibility guide.** It lists 0.8–3.2 GeV electron beam; six Mimosa26 planes; ANEMONE few-µm tracking, 2 × 1 cm² active area and 115 μs rolling-shutter readout; high-rate guidance capped/recommended at 100 kHz. This aligns most closely with the current ELSA-like simulation but does not verify actual run conditions.
- [x] **D02 — Review current CLEAR feasibility guide.** It lists 60–220 MeV/c electron beam and a different detector set; the current 3.2 GeV/c six-plane ANEMONE setup cannot be transferred unchanged.
- [x] **D03 — Check DESY feasibility guide link.** The current BL4S page's DESY-document link did not return a usable technical PDF in this audit; detailed DESY feasibility remains unverified.
- [x] **D04 — Re-read the current BL4S Beam & Detectors guide.** It confirms DESY 1–6 GeV/c electron/positron beam and beam-telescope availability, with general six-plane telescope information.
- [x] **D05 — Compare current facility evidence.** Added ELSA/CLEAR/DESY status comparison. ELSA is closest to the existing 3.2 GeV/six-plane model; CLEAR requires a different design; DESY's linked technical guide was unavailable during this audit. Follow-up confirmation remains open.
- [ ] **D06 — Ask BL4S technical contacts which facility matches this proposal.** Send concise, student-owned feasibility questions; record the response in the repository.

### D2. ELSA/beamline questions

- [ ] **D07 — Confirm beam energy selection and schedule.** 2.9/3.2 GeV energy changes take 1–3 hours and availability depends on the primary experiment; confirm which condition can be supplied.
- [ ] **D08 — Confirm usable intensity and rate.** Do not equate the listed 100 kHz limit with a usable six-plane coincidence/track rate.
- [ ] **D09 — Resolve rolling-shutter occupancy.** Confirm how 115 μs rolling-shutter readout, beam spills, track overlap, triggers and TLU association affect unique reconstructed tracks.
- [ ] **D10 — Confirm beam profile, divergence and energy spread at the sample.** Treat all Gaussian widths/divergences used in existing pilots as assumptions until confirmed.
- [ ] **D11 — Confirm exact telescope planes, spacing, materials, active area, resolution and efficiency.**
- [ ] **D12 — Confirm sample holder/clearance and mounting limits.** Verify 16 mm cube plus holder fits without obscuring active area or violating safety rules.
- [ ] **D13 — Confirm translation/alignment procedure and achievable repeatability.** No rotation stage is required by the current primary proposal; do not promise one.
- [ ] **D14 — Confirm DAQ format, event association, dead time, trigger logic and data export.**
- [ ] **D15 — Confirm beam-time allocation and access constraints.** ELSA guide gives a maximum of less than 10 days; devise a realistic sequence with setup and contingency time.
- [ ] **D16 — Confirm whether online feedback is possible.** Decide what diagnostics can be checked during beam time, not solely after the run.

### D3. Sample and safety readiness

- [ ] **D17 — Identify exact filament.** Manufacturer, product name, SDS, technical datasheet, density, additives, pigments, flame retardants, support material and cleaning/adhesive materials.
- [ ] **D18 — Obtain written facility safety approval.** The guides strongly discourage flammable target materials; do not assume PLA is automatically accepted.
- [ ] **D19 — Obtain/print the four physical coupons.** Keep the submitted STL files unchanged unless the team explicitly chooses a new, versioned geometry study.
- [ ] **D20 — Weigh each coupon and measure external dimensions.** Record instrument precision and measurement method.
- [ ] **D21 — Estimate actual bulk/areal-density differences.** Compare mass, projected thickness and CAD solid fraction; include uncertainty.
- [ ] **D22 — Decide whether physical coupons need redesign/matching.** Sheet-4 CAD solid fraction is about 0.69% above the mean of the other three. Any geometry change must be versioned and re-audited.
- [ ] **D23 — Decide whether a homogeneous same-material reference can be made and approved.**
- [ ] **D24 — Freeze sample identity and run labels.** Preserve traceability between physical coupon, STL hash, print batch, mass/dimensions and detector file IDs.

### D4. Run-plan and statistics

- [ ] **D25 — Choose the primary sample position and incidence.** Current CAD fixed-budget baseline is normal incidence only within the seven tested orientations.
- [ ] **D26 — Finalize empty-reference and repeat runs.** A provisional five-block plan uses randomized/balanced sample order and bracketing empty references; confirm run count with facility rate/time and team.
- [ ] **D27 — Calculate event requirements from real cell occupancy and repeatability.** Replace current simulation-only arithmetic after facility rate confirmation.
- [ ] **D28 — Set map window/grid and occupancy thresholds.** Ensure the window lies within the usable beam/telescope overlap.
- [ ] **D29 — Freeze analysis and exclusion criteria before looking at class labels.**
- [ ] **D30 — Specify data quality monitoring.** Plane efficiency, track-quality, beam position, occupancy, spill variation, timestamp/trigger integrity.
- [ ] **D31 — Define uncertainty.** Separate track-count statistics, run-to-run variation, beam conditions, alignment, detector response and coupon-to-coupon material uncertainty.
- [ ] **D32 — Prepare a beam-time Gantt/run sequence.** Include setup, empty reference, four coupons, repeats, controls, alignment checks and contingency.
- [ ] **D33 — Prepare fallback outcomes.** If classification fails, report pairwise non-identifiability and repeatability limits; do not force a positive conclusion.

## E. Stage-C and detector validation governance

- [x] **E01 — Recover Stage-C training artifact.** Pinned training bank was recovered and its content audit/manifest are documented.
- [x] **E02 — Create a preflight-only Stage-C runbook.** It distinguishes source/build preflight from fresh-validation transport.
- [ ] **E03 — Decide whether Stage-C preflight is still useful.** If so, dispatch only the `preflight` phase with `confirm_fresh_validation=false`; verify it does not access the sealed final-test data.
- [ ] **E04 — Review the fresh-validation protocol and whether it answers the proposal question.** Do not run simply because a workflow exists.
- [ ] **E05 — Obtain explicit owner approval before any fresh validation.** The proposed Stage-C campaign is 50 Geant4 runs (10 fresh seed groups × 5 runs) at 20,000 primaries/run; it is a separate compute campaign.
- [ ] **E06 — If authorized, freeze code, geometry, environment and evaluator hashes before transport.**
- [ ] **E07 — If authorized, run fresh Stage-C validation once and evaluate only after complete provenance/hash audit.**
- [ ] **E08 — If validation fails, stop and preserve the failure.** New method requires a new independent seed bank; never recycle validation as final test.
- [ ] **E09 — Do not access Stage-B sealed final-test seeds without a separately justified, authorized final-test decision.**
- [ ] **E10 — Physical beamline validation remains separate.** Simulation success does not imply measured ELSA performance.

## F. GyroidMCS core library

### F1. Implemented foundation

- [x] **F01 — Installable src-layout package and CLI.**
- [x] **F02 — Strict binary STL reader and SHA-256 helper.**
- [x] **F03 — Boundary topology audit with tolerance sweep, edge incidence, connected components, Euler characteristic and conditional genus.**
- [x] **F04 — Deterministic Gaussian/uniform-disk beam generation and idealized tracker acceptance.**
- [x] **F05 — Optional VTK single-ray and batch-beam chord tracing.**
- [x] **F06 — Strict odd-intersection handling and finite segment checks.**
- [x] **F07 — Global/spatial path and chord statistics, occupancy maps and ray-sampling errors.**
- [x] **F08 — `trace-beam` CLI with provenance-rich outputs.**
- [x] **F09 — Wasserstein distance and minimax view-selection primitives.**
- [x] **F10 — Fixed-total-exposure minimax allocation.**
- [x] **F11 — Six-plane hit-only reconstruction and target-minus-empty covariance maps.**
- [x] **F12 — Whole-seed covariance aggregation/bootstrap intervals.**
- [x] **F13 — Provenance records with input/configuration hashes and explicit evidence layers.**
- [x] **F14 — Nested multi-seed ray-count convergence API.**
- [x] **F15 — Paired multi-geometry ray-convergence comparison API.**
- [x] **F16 — API documentation for ray-count convergence and paired geometry comparison.**
- [x] **F17 — CI across Python 3.10, 3.11 and 3.12, Windows, optional VTK and actual benchmark STL probes.** Latest fully green cross-platform workflow including the repeatability API: [49075472411](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49075472411); all eight jobs passed.
- [x] **F18 — Build source/wheel distributions and smoke-install wheel in clean Linux and Windows environments.** The wheel includes all eleven JSON schemas, CLI entry point, project metadata and MIT license. Clean wheel checks and `pip check` pass on Linux and Windows; both wheel and sdist archives pass the content audit in [run 48995963409](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48995963409).
- [x] **F46 — Add public spatial-map repeatability diagnostics.** summarize_map_repeatability reports within-class and between-class map correlations with explicit descriptive-only limitations; four tests are included.
- [x] **F47 — Add training-only Stage-B repeatability and architecture/pitch audit scripts.** The scripts use frozen hit-only evaluator routines and explicitly avoid validation and sealed final-test data; end-to-end execution passed in CI runs 49078602470 and 49082023076.
- [x] **F48 — Add a public blocked factorial API for the BL4S primary endpoint.** `scattering_width_summary` and `analyze_architecture_pitch_blocks` calculate central-68% x/y widths, matched pre/post-empty contrasts and architecture/pitch/interaction effects with Student-t intervals over independent blocks. The versioned output schema is shipped in the package; unit, report-schema and public-export tests pass in CI run 49081909706.

### F2. Next library implementation and hardening

- [x] **F19 — Implement ray-intersection tolerance sensitivity API.** `run_ray_tolerance_sensitivity` evaluates identical seeded rays across locator/deduplication tolerance pairs. It reports odd-intersection and valid-ray fractions, path/chord summaries and paired seed uncertainty. All-failed conditions are retained with undefined path statistics represented as `null`. VTK integration and analytic geometry example tests pass (33 tests in run 48995963409).
- [x] **F20 — Implement paired multi-geometry batch report/export.** Added `run_ray_comparison_manifest` and the `gyroidmcs compare-geometries` command: relative STL paths, per-geometry transforms/hashes, shared beam draws, nested ray-count curves, paired geometry comparisons and JSON report export. Synthetic VTK integration test passes.
- [x] **F21 — Harden comparison input schemas.** Paired-comparison validation checks required keys, 64-character SHA-256 format, seed/count integer types and order, finite metric values, metric completeness, schedule monotonicity, and nested beam-configuration compatibility. Malformed records fail with actionable `ValueError` messages.
- [x] **F22 — Add metadata/data manifests for multi-run detector input.** Added `gyroidmcs-hit-run-manifest-1.0` with explicit run IDs, sample IDs, seed groups, target/empty roles, one-to-one empty-reference IDs, evidence layer, acquisition-configuration hashes and raw-file SHA-256. Pair compatibility and unique-file requirements are validated before reconstruction.
- [x] **F23 — Add batch hit ingestion and run-level aggregation.** Added `analyze_hit_run_manifest` and the `gyroidmcs analyze-runs` command. Every target/empty pair is reconstructed separately; per-seed covariance differences are kept distinct and aggregated with equal seed weight and whole-seed bootstrap intervals. Truth/CAD columns remain excluded from reconstruction.
- [x] **F24 — Freeze the detector nuisance/registration mathematical specification.** `docs/DETECTOR_NUISANCE_MODEL_SPEC.md` defines the transverse alignment transform, per-plane resolution covariance, efficiency/missing-hit model, outlier policy, occupancy handling, correlated nuisance propagation and closure tests. No correction is implemented without calibration inputs.
- [ ] **F24b — Implement calibrated nuisance corrections only when inputs exist.** Require independently measured per-plane alignment, resolution, efficiency/acceptance maps and calibration covariance; never insert guessed defaults.
- [x] **F25 — Add explicit missing-plane, duplicate-hit, outlier and low-occupancy synthetic tests.** Incomplete middle-plane events are audited/skipped; duplicate event/plane rows and malformed hits are rejected or explicitly handled; low-occupancy map cells remain invalid; an injected end-plane outlier is shown to bias ordinary least-squares fits and is not silently removed. Latest package tests include these cases; the Python 3.11 suite reports 160 passed and 15 skipped in run [49075472411](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49075472411).
- [x] **F26 — Add end-to-end synthetic detector hit-run example.** `examples/detector_runs/` contains a deterministic standard-library generator, four toy six-plane CSVs, a matched-run manifest and data card. CI regenerates the CSVs byte-for-byte and executes `analyze-runs`; evidence is labelled `synthetic`, not simulation.
- [x] **F26b — Add a standalone synthetic STL geometry example.** `examples/geometry_comparison/` contains a standard-library binary-STL generator, versioned manifest and data card. The optional-VTK end-to-end test runs `compare-geometries` and checks the paired CAD path difference against the analytic 1 mm thickness difference.
- [x] **F27 — Add input manifest schemas and compatibility/version policy.** Draft 2020-12 JSON Schemas cover hit-run and multi-geometry manifests; CI validates both schemas and repository examples. `docs/OUTPUT_SCHEMA_VERSIONING_POLICY.md` defines additive versus breaking changes, units, null semantics and migrations.
- [x] **F27b — Formalize JSON Schemas for all current CLI and analysis report payloads.** Eleven Draft 2020-12 schemas cover two input manifests and nine output reports: STL topology audit, budgeted-view selection, hit-only analysis, straight-ray beam analysis, detector batch, geometry batch, paired geometry comparison, ray-count convergence and tolerance sensitivity. CLI and batch tests validate real reports against their packaged schemas.
- [x] **F28 — Add complete CLI help/examples and provenance fields for every command.** `docs/CLI_REFERENCE.md` documents all six data-producing commands, required inputs, examples, report IDs, provenance fields and scientific limits. CLI outputs now include software-version markers and input hashes/provenance; tests validate all four CLI report schemas and compare reported hashes against the exact source CSV/STL bytes.
- [x] **F29 — Run static lint and style checks.** CI now runs Ruff with an explicit correctness-focused baseline (`E4`, `E7`, `E9`, `F`) and passes. Broader stylistic rule families remain a separate gradual-cleanup task rather than an unreviewed all-at-once gate.
- [x] **F30 — Review and document the public API surface.** `docs/API_REFERENCE.md` documents root imports, CLI commands, units, optional VTK boundaries and evidence layers. A base-environment test checks root exports without VTK.
- [ ] **F31 — Audit numerical assumptions.** Confidence intervals, independent replicate definitions, zero paths, untraced rays, odd intersections, near-duplicate crossings, and tolerance stability.
- [x] **F32 — Audit reproducibility.** The manifest runner uses the same validated BeamConfig and seed schedule for every geometry; synthetic VTK tests verify the paired thin-versus-thick path difference remains exactly 2 mm at every nested ray count.
- [ ] **F33 — Add memory/performance checks for large STL and beam arrays.** Keep core usable on low-resource machines; VTK remains optional.
- [x] **F34 — Test on Windows as well as Ubuntu.** The Windows job runs the full base package suite, Ruff, CLI checks, wheel build, clean install, `pip check` and schema-resource verification. Synthetic CSV reproduction normalizes platform newline conventions. Verified in run [48995963409](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48995963409).
- [x] **F35 — Check minimum runtime and optional-backend versions.** The base Python 3.10 job pins NumPy 1.24.0 and SciPy 1.10.0, passes `pip check`, and reports 140 passed/11 skipped with Ruff and CLI checks. A separate job pins VTK 9.2.6 alongside those same runtime minima and passes 28 optional ray-analysis tests. Base clean-wheel install and latest-VTK CI remain separate. See [run 48995963409](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48995963409).
- [x] **F36 — Review package README vs root README and remove duplicate/stale instructions.** The wheel README now describes current matched-run and multi-geometry workflows, packaged schemas, install options and scientific limits; duplicate root README links were removed.

### F3. Release and sustainability

- [x] **F37 — Complete source/wheel/sdist audit.** The standard-library verifier inspects both built archives. CI run [48995963409](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48995963409) confirms all eleven schemas in both wheel and sdist, wheel project metadata and CLI entry point, MIT license in both archives, and sdist `pyproject.toml` plus package README.
- [ ] **F38 — Audit license/provenance for every example asset.** MIT package license does not relicense supplied STL meshes, Geant4 outputs, BL4S documents or papers.
- [x] **F39 — Create a synthetic example dataset card.** `examples/detector_runs/README.md` documents the standard-library generator, six-plane geometry/units, schema, deterministic regeneration, MIT license and `synthetic` evidence label; analysis output records SHA-256 hashes.
- [ ] **F40 — Write release notes and known limitations.**
- [ ] **F41 — Create a reproducible install/test guide and troubleshooting section.**
- [ ] **F42 — External clean-machine reproduction.** A second person should install from a clean environment and run the synthetic tutorial.
- [ ] **F43 — Set release version only after release gate.** Current `0.1.0` is pre-alpha; do not call it stable or publish to PyPI prematurely.
- [ ] **F44 — Tag release candidate and archive CI artifacts.**
- [ ] **F45 — Prepare a methods/software paper only after API stability and independent reproduction.**

## G. Research and software integration

- [ ] **G01 — Make every BL4S proposal evidence statement traceable to GyroidMCS or benchmark scripts/reports.**
- [ ] **G02 — Create a one-command reproduction bundle for the safe, license-cleared synthetic pipeline.**
- [x] **G03 — Ensure package output distinguishes CAD, synthetic, simulated and measured detector data.** Geometry and detector batch reports carry explicit evidence-layer fields; synthetic toy inputs are not labelled as Geant4 or measurement data.
- [ ] **G04 — Compare CAD descriptors with detector-only hit observables using run-level uncertainty and no truth leakage.**
- [ ] **G05 — Do not present CAD-only separation as detector accuracy or physical MCS performance.**
- [ ] **G06 — Review whether the library itself is a credible standalone open-source contribution independent of the BL4S classifier outcome.**
- [ ] **G07 — Build external user documentation around actual stable workflows, not future roadmap features.**

## H. Submission and final acceptance gates

### BL4S proposal acceptance

- [ ] Students have written the proposal themselves; AI-generated scaffold text is not submitted.
- [ ] All students can explain the physics, apparatus, analysis and null result.
- [ ] Proposal is within 1,000 words and in English PDF format.
- [ ] Team and coach details, 16+ student contact, under-16 privacy consent and school data are correct.
- [ ] Facility fit uses current official documents and marks every unconfirmed item.
- [ ] Sample safety/material, holder, dimensions and run-rate feasibility are not assumed.
- [ ] All numerical claims have traceable evidence and all negative evidence is reported.
- [ ] Optional outreach/video assets, if used, are genuine student work and separately checked.
- [ ] Final form is submitted by 12 March 2027, 23:59 CET; backup retained.

### GyroidMCS 0.1.x release-candidate acceptance

- [ ] Core base install works without VTK.
- [ ] Optional VTK install works and ray workflow passes.
- [ ] Unit/integration tests, lint and build all pass.
- [ ] Wheel and sdist install/run from a clean environment.
- [ ] API docs match implementation.
- [ ] Every output contains appropriate provenance and evidence-layer labels.
- [ ] Synthetic examples reproduce deterministically.
- [ ] License/asset rights are clear.
- [ ] Known limitations include no Geant4 engine and no validated four-class classifier.
- [ ] A second person reproduces the tutorial before public release.

### Scientific-result acceptance

- [ ] Primary observable and pairwise hypotheses frozen.
- [ ] Experimental beam/detector configuration confirmed by facility.
- [ ] Exact samples/material and areal density measured and approved.
- [ ] Predeclared, independent validation completed only with explicit approval.
- [ ] Detector-only results use hit-derived inputs only.
- [ ] Uncertainty and failure cases are reported by class and independent run group.
- [ ] Physical beam result is not inferred from Geant4 simulation success.

## I. Immediate execution queue

1. Add a checked-in synthetic STL generator/data card and complete the geometry-comparison tutorial.
2. Formalize JSON Schemas for output reports, not just input manifests, and add compatibility fixtures.
3. Review public API units, optional-dependency boundaries, numerical assumptions and error behavior.
4. Add memory/performance checks for large STL/beam arrays and test Windows clean installs.
5. Request the missing DESY technical guide and written facility answers on ELSA rate/readout, beam profile, mounting and sample safety.
6. Keep the BL4S proposal student-authored; provide technical fact-checking and critique only, not proposal prose.

## J. External blockers and non-authorized work

- **Team-owned:** team size, coaches, privacy consent, sample printing, coupon mass/dimensions, student-authored proposal, final PDF/video/outreach, form submission.
- **Facility-owned:** beam profile/rate, telescope configuration, DAQ/readout, sample holder/clearance, alignment, sample safety approval, actual beam-time plan.
- **Gated:** any new Geant4 transport campaign, fresh Stage-C validation, or opening sealed test data. An ordinary request to continue software work does not authorize these runs.
- **Not a current deliverable:** claim of universal 3D reconstruction, direct detector measurement of genus/chord count, or a validated four-class classifier.

## Numerical-integrity audit — 12 December 2026

- `run_ray_count_convergence" now records the actual `base_seed" as the seed in its base beam configuration, rather than echoing a possibly different initial `BeamConfig.seed".
- `run_ray_tolerance_sensitivity" likewise records the first replicate seed in its beam configuration.
- `compare_ray_count_convergence" rejects reports whose declared base beam ray count differs from the largest ray-count prefix or whose declared seed differs from the first replicate seed.
- Convergence input validation rejects Boolean/non-numeric tolerances, non-Boolean acceptance flags, invalid confidence levels, invalid `BeamConfig" objects and non-tracer inputs with explicit errors.
- Low-level `STLRayTracer.trace_beam", `trace_segment" and `pair_surface_intersections" reject Boolean, string, non-finite and non-positive tolerance values as appropriate.
- A dedicated regression test preserves the distinction between invalid intersections and a valid zero-path/no-crossing ray.
- All numerical-integrity tests pass in CI run [48996988786](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48996988786).
