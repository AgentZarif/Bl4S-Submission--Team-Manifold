# BL4S 2027 + GyroidMCS integrated completion plan

**Created:** 12 December 2026  
**Owner:** Team Manifold  
**Status:** Active execution plan; not a claim that the proposal or library is complete.

## Objective

Deliver two coordinated outcomes from one evidence base:

1. A scientifically defensible BL4S proposal whose claims match the evidence and whose experiment is feasible within a real beamline's constraints.
2. A documented, tested GyroidMCS research-software release candidate that reproduces the geometry and hit-only analyses used in the proposal.

The software is an enabling research contribution. It is not a substitute for a physics question or detector evidence.

## Execution priority (13 December 2026)

The active order is deliberately sequential:

1. **Close the minimum useful GyroidMCS 0.1.x research-tool release candidate.** The package must install cleanly, expose reproducible geometry and hit-only workflows, quantify run-to-run map repeatability, preserve provenance and limitations, and pass cross-platform CI. Do not expand it into a Geant4 engine or GUI for this submission.
2. **Freeze package feature development.** Use the released tool to reproduce and audit the evidence; add no feature unless it resolves a named scientific or proposal blocker.
3. **Make the BL4S experiment the main workstream.** Diagnose repeatability and pairwise observability, resolve sample/facility feasibility, and build a traceable evidence base. Students author the application themselves; AI support is limited to technical fact-checking and critique.
4. **Only after the proposal is scientifically complete**, resume optional library extensions.

The training-bank map audit found sheet-4 mm map repeatability is poor (1/5 correct in grouped leave-one-seed-out checks). A separate truth-path diagnostic suggests a possible mechanism: network designs have 7.6–9.3% zero-path events versus 0.45–0.81% for sheet designs, while the mean path lengths are similar. This is simulation truth only, not a telescope observable. A fixed post-hoc analysis of the archived Stage-B validation cohort also found the training-selected architecture width contrast positive in both axes across all three groups; this remains a small, non-preregistered simulation check.

## Current starting point

### Scientific evidence already in hand

- Four finite gyroid STL classes exist: network 4 mm, network 8 mm, sheet 4 mm, sheet 8 mm.
- The supplied meshes pass the documented finite-boundary integrity/topology audit across the tested welding-tolerance range.
- CAD ray studies show similar mean total material paths (about 7.63–7.72 mm) but different mean disconnected chord counts. These are geometry-only descriptors, not detector observables.
- Hit-only covariance maps have been extracted from archived Geant4 detector hits. Their associations with simple CAD descriptors are heterogeneous and descriptive; the sheet-4 mm response is especially poorly explained.
- The Stage-B independent four-class fit/validation gate failed: 10/12 overall, with sheet-4 mm recall 1/3. The sealed ten-seed final test remains untouched and must stay closed.
- The apparent 38.6% two-view improvement was invalid for equal-total-exposure comparison and has been withdrawn. The corrected fixed-budget CAD optimizer selected normal incidence only among the tested seven orientations.
- No detector-level oblique-view validation has been performed. No physical coupon mass/areal-density matching, exact filament approval, sample-holder confirmation or facility operator confirmation is complete.
- GyroidMCS 0.1.0 pre-alpha core exists; latest recorded package CI passed 87 tests on Python 3.10–3.12, six skipped per version, plus 13 optional-VTK tests and the benchmark-mesh reproduction job.

### Non-negotiable scientific rules

- Keep CAD, transport simulation and physical measurement as separate evidence layers.
- Classifiers may use detector-hit-derived features only. Never use CAD path/chord truth, Geant4 target path, truth angles or labels as detector inputs.
- Do not claim four-class identification has been demonstrated.
- Do not present the withdrawn 38.6% two-view figure as an equal-budget gain.
- Do not claim topology/genus is directly measured by the telescope.
- Do not call samples mass-matched until each physical coupon is weighed and its dimensions/areal density are documented.
- Do not describe simulation assumptions as confirmed facility specifications.
- Preserve the sealed Stage-B final-test groups. No fresh Stage-C or new expensive Geant4 campaign without explicit owner approval.
- Every proposal number must point to a report, data artifact, or reproducible script.

## Workstream A — BL4S proposal

### A1. Freeze the scientific question and scope

Use a finite-specimen, measurement-first question:

> Under a fixed beam and tracker configuration, can position-resolved GeV-electron multiple-scattering measurements reproducibly distinguish the four supplied gyroid specimens, and are the network/sheet and pitch-labelled response contrasts larger than run-to-run variability and robust to measured mass/areal-density differences?

The supplied CAD solid fractions are not fully matched: mean sheet is +0.4508% relative to mean network, and the sheet family has a larger 4/8 mm fraction difference than the network family. Therefore the current 2×2 contrasts are specimen-level effects, not an isolated causal architecture effect. The team must decide between mass-matching/re-engineering the CAD designs and explicitly limiting the conclusion to the four specific specimens.

Candidate primary outcome: quantify the matched-reference whole-window central-68% scattering-width contrast between the network-labelled and sheet-labelled specimens, with run-level uncertainty; interpret it as a specimen-level contrast until material-budget matching is established. A five-seed track-resampling audit supports 10,000 accepted reconstructed complete six-plane tracks **inside the fixed 16 × 8 mm² incoming-intercept window** per coupon run as a provisional simulation-based starting point, with 18,000 as a higher-statistics option; physical facility rate and systematics remain open. Treat it as a target-versus-empty width contrast, not a deconvolved sample-only variance.

Secondary outcome: test whether pitch (4 mm versus 8 mm) adds a detectable effect; use position-resolved maps to examine spatial structure, but do not make four-way classification the success criterion.

The training-only factor audit is hypothesis-generating. The public GyroidMCS factorial API has now reproduced the fixed architecture/pitch contrasts on both the five-seed development bank and the three previously used validation seed groups, with the training and validation data kept in separate workflows. This verifies the analysis implementation but does not create a new independent validation. A later fixed, no-refit secondary analysis of the three archived Stage-B validation groups also found the sheet-minus-network central-68 width contrast positive in both axes in all three groups. This is post-hoc, not prospectively preregistered or physical validation. The matched-reference width contrast is not a material-only variance; compare predeclared robust-width and covariance/variance observables on fresh physical data. The Stage-B held-out four-class gate remains failed.

Do not make 100% four-class classification the success criterion. The existing Stage-B failure makes that claim indefensible. A scientifically useful result may be that some pairs are distinguishable and others are not.

### A2. Student-authored submission structure

Follow the live 2027 proposal guidelines and form:

- The written experiment proposal is a PDF of up to **1,000 words**. The online form accepts a 10% margin up to 1,100 words, but the team should target 1,000 rather than rely on the tolerance.
- The written proposal must cover three required elements: (1) the team's motivation to participate and choose the topic, (2) the experiment idea and how the beam will be used, and (3) what the team hopes to take away. The official guidelines do **not** prescribe a 100/800/100 allocation among those elements.
- A separate approximately **50-word summary** is entered in the online form.
- Diagrams/pictures may support the proposal. Acknowledgements, references, formulas and a reasonable amount of words inside figures are excluded from the word count.
- Optional: a science-education/outreach activity of up to 200 words, describing an activity the team has already organised or plans to organise in its community; and an optional one-minute video.
- Only the written experiment proposal is judged when selecting the winning beam-time teams.

Official AI guidance permits transparent AI assistance for brainstorming and feasibility checking, but says AI must not write or generate the proposal. The FAQ also requires the team to clearly indicate AI use in its submission. Students must create and understand the proposal themselves.

Official 2027 sources:
- Proposal guidelines: https://beamlineforschools.cern/proposal-submission/
- Live submission form (word limit, summary field, team fields, PDF upload): https://beamlineforschools.cern/registration-2027/
- Responsible AI and eligibility FAQs: https://beamlineforschools.cern/faqs/
- Experiment feasibility and AI guidance: https://beamlineforschools.cern/experiment-feasibility/

### A3. Resolve facility and sample blockers

- Obtain operator answers on beam profile/divergence at sample plane, momentum, six-plane geometry/material/resolution, usable track rate, trigger/DAQ/dead time and readout constraints.
- Confirm sample mounting, translation/alignment, clearance and whether rotation is actually available. Primary plan remains normal incidence; no rotation-dependent promise.
- Confirm material policy in writing using exact filament SDS/TDS and full list of additives, support materials, adhesives and coatings.
- Print or otherwise obtain the actual four coupons, weigh each, measure dimensions, document print settings and estimate areal-density uncertainty. Decide whether to re-engineer the four CAD designs to match solid fraction or to restrict the causal claim to a finite-specimen comparison.
- Revise event budget from the confirmed usable rate; current estimates are simulation-only arithmetic.
- Confirm current official application questions, word limits, deadline and submission format before final formatting.

### A4. Proposal acceptance gate

The proposal is ready for team review only when:
- all scientific claims are traceable to evidence;
- the Stage-B failure is represented honestly;
- no unverified equipment or material assumption is presented as confirmed;
- the run plan fits the confirmed facility constraints;
- there is a predeclared primary observable and a meaningful null outcome;
- the students can explain every equation, analysis step and limitation themselves.

## Workstream B — GyroidMCS core library

### B1. Finish the 0.1.x public release candidate

1. Reconcile documentation with implemented APIs, especially nested ray-count convergence.
2. Add or complete mesh-tolerance convergence analysis with explicit sensitivity outputs; do not silently choose a tolerance.
3. Add reproducible multi-geometry comparison reports using common random numbers and matched beam configurations.
4. Strengthen schema/input validation and error messages for provenance, geometry transforms and detector CSVs.
5. Add end-to-end examples using synthetic or redistribution-cleared data only.
6. Verify package build, wheel/sdist contents, clean installation, CLI entry points and optional VTK dependency behavior.
7. Add a release checklist and known-limitations page.
8. Run full CI; fix all failures; tag only after tests and docs agree.

### B2. Explicitly out of scope for this release

- A validated four-class detector classifier.
- A Geant4 transport engine inside the package.
- Volumetric phase-specific Betti-number computation.
- A GUI or cloud service.
- Automatic claims of detector accuracy from CAD distances.
- Redistribution of benchmark STL/data assets without rights review.

### B3. Library acceptance gate

A 0.1.x release candidate is ready when a clean user can install it, run the documented synthetic examples, reproduce outputs from fixed seeds, inspect complete provenance, and understand which outputs are CAD-only versus hit-only detector analysis. The package must pass CI and have no known release-blocking defect.

## Workstream C — evidence and integration

- Maintain a claim-to-evidence ledger mapping each proposal claim to exact report, script, dataset and workflow.
- Reproduce the CAD topology/path summaries and hit-only maps from committed inputs.
- Audit all old proposal drafts for stale Stage-B-pending language and the withdrawn 38.6% two-view statement.
- Keep the proposal's primary design aligned with the corrected fixed-budget result: normal incidence is the current CAD-screen baseline, not a proven physical optimum.
- Keep detector-level classification status as failed/inconclusive at the four-class gate until a separately authorized, genuinely independent validation passes.
- Package only synthetic or license-cleared examples in the public library distribution.

## Execution order and time budget

These are engineering estimates, not promises of calendar completion.

| Priority | Deliverable | Estimated focused effort |
|---|---|---:|
| P0 | Proposal evidence freeze + claim ledger + draft | 2–4 days |
| P0 | Facility/sample feasibility questions and unresolved-assumption table | 1–2 days, plus external response time |
| P1 | GyroidMCS docs/API reconciliation and convergence examples | 1–2 days |
| P1 | Mesh-tolerance convergence + tests | 2–3 days |
| P1 | Multi-geometry reproducible comparison + tests | 2–3 days |
| P1 | Package build/install/release audit | 1–2 days |
| P2 | Proposal revision after facility answers and team review | depends on replies |

The proposal can reach an internally reviewable draft before facility replies, but it cannot honestly be called final until the facility and material blockers are resolved. The library can reach a software release candidate independently of those replies.

## Immediate next actions — refreshed 13 December 2026

1. **Student scope decision:** the team must choose whether to proceed with the four supplied finite specimens (and explicitly limit the claim) or pursue additional independently designed/material-budget-matched coupons. Do not modify the supplied STL files without a versioned redesign, complete geometry audit and renewed transport validation.
2. **Freeze the acquisition plan for review:** generate the seeded run-order JSON from `scripts/generate_bl4s_balanced_run_schedule.py`, archive its SHA-256, and have the students/facility review `docs/BL4S_2027_ANALYSIS_PREREGISTRATION_DRAFT_2026-12-13.md`. It is a technical decision record, not application prose.
3. **Resolve physical sample blockers:** identify the exact filament grade and all additives/support materials; obtain current safety documentation and written facility acceptance; print/obtain all coupons, weigh them and measure their dimensions with stated precision.
4. **Resolve facility blockers:** request the assigned facility's beam momentum/profile/divergence, usable complete six-plane track rate, plane positions/resolution/efficiency, trigger/readout/dead-time details, sample holder clearance and alignment procedure. Recompute the number of blocks/event budget from those answers.
5. **Student-authored application:** students write the proposal and form summary themselves using the official requirements. Assistant support is limited to feasibility fact-checking, calculation checks and critique of text the students have already written; do not generate or rewrite submission prose.
6. **Keep GyroidMCS frozen unless a named blocker appears:** the balanced-order utility and its CLI tests pass the full 8-job CI workflow [49135167725](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49135167725). Resume mesh-tolerance or other optional library work only after the BL4S experiment design and physical/facility feasibility questions are resolved.

## Definition of done

**BL4S proposal:** complete, internally consistent, facility-aware and student-defensible; unresolved external confirmations are explicit rather than hidden.

**GyroidMCS:** installable, documented, tested, reproducible 0.1.x release candidate with explicit scientific boundaries.

**Integrated project:** every number in the proposal can be reproduced or traced to a committed artifact, and no software milestone is misrepresented as a physics result.


## Official BL4S 2027 submission requirements checked on 12 December 2026

The current official requirements have now been checked and recorded in `docs/BL4S_2027_OFFICIAL_SUBMISSION_CHECKLIST.md`:

- written experiment proposal up to 1,000 words; the submission form accepts at most 1,100 words;
- PDF upload and an approximately 50-word form summary;
- optional outreach proposal up to 200 words and optional one-minute video;
- deadline 12 March 2027 at 23:59 CET;
- at least five team members to be invited as a winning team, with up to nine students and one or two adult supervisors;
- BL4S 2027 uses CERN CLEAR, DESY and ELSA; the organizers assign the facility that best matches the proposal, so the proposal must not assume a particular site or unconfirmed equipment;
- students under 16 on submission day may participate anonymously or with parental consent for data processing; only students aged 16 or older at the September 2027 visit can travel.

The concise proposal draft and its form summary are:
- `docs/BL4S_2027_1000_WORD_PROPOSAL.md` (961 whitespace-separated words including headings/references at drafting time);
- `docs/BL4S_2027_FORM_SUMMARY_50_WORDS.md`.

The longer `docs/BL4S_2027_SUBMISSION_DRAFT.md` remains the technical master draft, not the upload-ready proposal. The concise draft still requires collective student review, facility-document review and final PDF formatting.


## Important authorship correction — 12 December 2026

The current official BL4S 2027 experiment-feasibility page explicitly says AI may be used as a sounding board but must not write or generate the proposal. Therefore, the previous AI-generated proposal text and 50-word summary have been withdrawn and replaced with `NOT FOR SUBMISSION` notices. Students must write the actual proposal and form summary themselves. Assistant support is limited to fact-checking, feasibility Q&A, calculation checks and critique of student-authored material without rewriting it.

Official source: https://beamlineforschools.cern/experiment-feasibility/

The authoritative remaining-task inventory is now `docs/MASTER_WORK_REGISTER_2026-12-12.md`; the current facility comparison is `docs/BL4S_2027_FACILITY_COMPARISON.md`.
