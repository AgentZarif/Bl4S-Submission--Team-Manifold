# Team Manifold — BL4S 2027 Master Tracker
Last updated: 2026-12-15

This is the working status register for Team Manifold's GyroidMCS / gyroid-scattering proposal. Statuses distinguish completed digital work from unverified manufacturing and facility assumptions.

## 1. Decisions confirmed by the team
- **Geometry:** retain the four existing 16 × 16 × 16 mm CAD designs; do not redesign at this stage.
- **Material direction:** aluminium alloy is the preferred candidate family. For supplier enquiries, investigate **AlSi10Mg made by a qualified metal additive-manufacturing process** as the initial candidate specification. This is not a final material approval or purchase decision. Confirm alloy, process, powder/residue controls, finishing, density, and safety documentation with the supplier and BL4S facility.
- **Manufacturing timing:** do not manufacture physical specimens before selection and written approval of the material/process/specimen plan by the relevant BL4S organisers and host facility.
- **Video timing:** prepare the written proposal first; produce the optional one-minute video afterwards.
- **Budget constraint:** target total out-of-pocket manufacturing spend below BDT 5,000 if feasible, but this is an unverified target, not a promise. Do not place an order without a complete written quote and approval.

## 2. Existing CAD specimens
All four STL files are in GYROID_GEANT4_BENCHMARK_v2/geometry/:
- network_4mm_submission_centered.stl
- network_8mm_submission_centered.stl
- sheet_4mm_submission_centered.stl
- sheet_8mm_submission_centered.stl

Nominal dimensions: 16 × 16 × 16 mm each.

Mesh-audit solid fractions:
| Specimen | Solid fraction |
|---|---:|
| network-4 | 0.4993988457 |
| network-8 | 0.4994222831 |
| sheet-4 | 0.5031332891 |
| sheet-8 | 0.5001902620 |

These are CAD-derived values, not measured physical mass or manufactured density. The four designs are not exactly solid-fraction matched.

## 3. Completed digital work
- Four CAD/STL designs prepared and centered.
- Mesh structural screening and signed-volume/solid-fraction audit recorded.
- Geant4 benchmark and exploratory ELSA pilot work exist in the repository.
- Evidence/claim limitations documented; no claim that detector data directly measures CAD topology.
- Stage-B four-class classifier did not meet the predeclared per-class recall gate; it is not the primary success criterion.
- Exploratory Stage-A map result is not a validated final performance claim.
- A seeded balanced run-schedule generator and tests were added.
- GyroidMCS gained a provenance-verification API and `verify-provenance` CLI; it verifies configuration hashes and original input byte counts/SHA-256, and reports partial rather than passing when original inputs are missing.
- Added a versioned verification-report schema and packaged copy, tamper-detection tests, API/CLI documentation, and `CITATION.cff`.
- GitHub Actions run [49215067176](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49215067176) passed all eight jobs at code commit `aedcfaf8389abc838f4997247259293daef1ff17`: Python 3.10–3.12, Linux and Windows wheel installs, minimum dependencies, minimum/optional VTK, analytic sphere chord reference, streaming-vs-materialized ray parity, and reproduction of the four benchmark meshes. The prior complete-provenance migration also passed all eight jobs in run [49214306490](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49214306490).
- Draft analysis preregistration defines central-68 widths in x/y, matched empty-reference subtraction, architecture contrasts as primary, pitch secondary, interaction exploratory.

## 4. Material and manufacturing — open gates
**No physical specimens have been manufactured or approved.**

Before any purchase:
1. Ask BL4S / intended facility whether the proposed AlSi10Mg alloy, additive process, support-removal method, surface finish, and final specimens are acceptable.
2. Obtain supplier confirmation that the exact four STL geometries can be manufactured at the required scale and that the smallest features remain open/faithful after processing.
3. Obtain a written quote covering all four parts, setup, supports, heat treatment, machining/finishing, inspection, packaging, taxes, and delivery to Bangladesh.
4. Confirm actual alloy certificate, process, density, dimensions, mass, and any coatings/adhesives/contaminants.
5. Re-run material-dependent transport/simulation using the actual alloy and measured specimen properties before making quantitative predictions.
6. Keep the four specimens on the same alloy, process, and finishing route wherever possible.

**Budget:** BDT 5,000 total is a goal only. Current local online 3D-printing rate cards found during research describe filament/FDM materials (e.g. PLA/PETG/TPU), not metal additive manufacturing; those prices cannot be used to estimate AlSi10Mg parts. Metal AM feasibility and cost remain unknown.

## 5. Experiment and interpretation
- Intended study: finite-specimen response comparison across network/sheet architecture and two pitch settings.
- Detector observables: reconstructed angular deflections and scattering maps; not direct measurements of CAD topology, genus, Betti numbers, or chord counts.
- Avoid claiming a pure causal topology effect. The 2×2 design is saturated, and one specimen per cell cannot independently identify architecture, pitch, interaction, and a separate solid-fraction covariate.
- Measure actual dimensions and mass/areal density for each manufactured specimen.
- Provisional acquisition design: five independent blocks; each block contains empty-pre, four randomized specimen acquisitions, empty-post (30 runs total). This is a planning design, not facility-confirmed.
- Provisional track counts, beam momentum, telescope arrangement, and detector assumptions remain unconfirmed by any host facility.
- Primary candidate endpoint: matched-reference central-68 width in x and y separately; architecture contrast primary, pitch secondary, interaction exploratory.

## 6. Proposal, video, outreach
- Written proposal: student-authored; AI support is limited to brainstorming, feasibility checks, fact-checking, and critique. The official written proposal is the beam-time selection basis.
- Video: create after the proposal draft is stable; optional ~60-second concept:
  1. 0–8 s: four existing gyroid designs and the question.
  2. 8–20 s: network versus sheet architecture.
  3. 20–35 s: explanatory beam/scattering animation (clearly labelled simulation).
  4. 35–48 s: actual simulation outputs and reconstructed-track/map visualisation.
  5. 48–56 s: team and motivation.
  6. 56–60 s: concise research question.
- Use actual CAD, code, and simulation visuals; do not imply a real beam experiment has already occurred.
- Outreach activity: optional; decide after proposal is in good shape.

## 7. Team, eligibility, and dates
- Four teammates confirmed; fifth teammate search remains open.
- Check each member's age and eligibility separately. Official 2027 terms specify 16+ for entry to the experimental premises; under-16 submission participation options do not themselves grant onsite/travel eligibility.
- Official BL4S 2027 deadline recorded: 12 March 2027, 23:59 CET. Re-check official rules before submission.

## 8. Official 2027 eligibility and submission rules — rechecked 2026-12-14
- The official Terms and Conditions and FAQ confirm that a team needs at least five students to be eligible for the winning experimental-site invitation. A team with fewer than five may still submit and be shortlisted, but cannot win the invitation.
- Students under 16 on proposal-submission day may participate anonymously or with parental/legal-guardian consent for data processing.
- Only students who are at least 16 on the first day of the September 2027 stay may travel to the experimental site. The Terms and Conditions explicitly state there is no flexibility on this safety rule.
- The FAQ describes remote participation/data analysis through data transmission and web link-ups for additional students. The team must confirm directly with BL4S whether and how this applies to a member who cannot travel because of the age rule.
- Do not store individual dates of birth in this repository. The coach should verify each member's submission/privacy status and travel eligibility privately.
- The proposal deadline is 12 March 2027 at 23:59 CET. The written proposal is up to 1,000 words; the video and outreach proposal are optional. AI assistance must be disclosed, and the students must write the proposal themselves.
- Sources: [Terms and Conditions 2027](https://beamlineforschools.cern/terms-and-conditions/), [FAQs](https://beamlineforschools.cern/faqs/), [How to take part](https://beamlineforschools.cern/how-to-take-part).

## 9. Next actions (priority order)
1. Confirm the fifth student and adult coach; privately review under-16 consent and September travel eligibility. Ask BL4S about remote participation for any non-travelling member.
2. Send the facility/material questions in [the proposal-readiness board](BL4S_2027_PROPOSAL_READINESS_BOARD_2026-12-14.md), especially the AlSi10Mg acceptance and detector configuration questions.
3. Do not order material or manufacture samples before selection and written approval.
4. Confirm the actual facility beam, detector, sample-holder, and measurement constraints before freezing the protocol.
5. Re-run transport simulation with the approved material and facility beam configuration.
6. Have the students write the proposal themselves; use this tracker and the readiness board for technical fact-checking and critique.
7. After proposal completion, make the optional one-minute video.
8. Only after selection and written material/process approval, manufacture, inspect, weigh, and dimension the specimens.

## 9. GyroidMCS reusable-library work
- Current package version remains **0.1.0 pre-alpha**; no 1.0.0 release or stable API promise has been made.
- The new `verify_provenance_record` API and CLI support standard `gyroidmcs-provenance-1.0` records in workflows such as `audit-stl`, `trace-beam`, and `analyze-hits`.
- `analyze-runs` emits standard provenance for its manifest and every raw hit CSV; the detector-run example shows how to verify all five inputs. `compare-geometries` emits the same format for its manifest and STLs. `select-budgeted-views` now also uses the standard contract and labels absent source evidence explicitly as `unspecified`. The record format has its own shipped JSON Schema.
- Added `STLRayTracer.iter_trace_beam()` for ordered chunked ray processing; its per-chunk outputs are bounded by `chunk_size`, while the original `BeamSample` arrays remain resident. A synthetic-cube regression test compares its per-ray outputs with `trace_beam`.
- Next software priorities: profile peak memory/throughput on the actual gyroid STLs; add near-tangent/grazing, near-coincident, disconnected-mesh and mesh-scale ray references; expand end-to-end provenance verification to every report family; obtain an external researcher reproduction of the public examples.
- 1.0.0 remains blocked on the gates in `docs/GYROIDMCS_1_0_0_RELEASE_GATES.md`.

## 10. Decision log
- 2026-12-14: Team selected aluminium-alloy direction, deferred physical manufacture until selection and approval, and deferred video production until after the proposal.
- 2026-12-14: BDT 5,000 set as a desired total ceiling, not a confirmed feasible cost.

## 11. 15 December execution update
- Added the nominal AlSi10Mg material surrogate to the Geant4 v2 target material selector. It uses 90.0 wt% Al, 9.7 wt% Si and 0.3 wt% Mg at 2.67 g/cm³ as a nominal simulation input only. This is not a batch certificate, chosen vendor material, physical coupon density, safety approval or manufacturing recommendation.
- Added a hit-only evaluator and tests for a paired AlSi10Mg-versus-alumina simulation comparison. The analysis reads only tracker fields event, plane, x_mm and y_mm; internal truth/path columns are excluded. It reports block-level Student-t uncertainty and paired same-seed material differences.
- Added a five-block material campaign workflow (2 material models × 5 independent seed blocks × 5 runs per block = 50 Geant4 runs). Canonical run [49468162946](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49468162946) passed 101 regression tests, built Geant4 Option 4, completed all 50 acquisitions, verified 50 metadata files, 50 hit files and 100 SHA-256 digests, and enforced ≥10,000 complete six-plane tracks per run after the fixed 16 × 8 mm² incoming-intercept fiducial cut (not an uncut telescope-acceptance count). The evaluator now records a separate pre-window six-plane hit-event count; empty-reference CSVs are byte-identical across the two material-labelled folders for each seed. Results are recorded in `GYROID_GEANT4_BENCHMARK_v2/reports/ALSi10Mg_MATERIAL_PILOT_RESULTS_2026-12-15.md`. Four duplicate campaigns from earlier code pushes also completed; they were redundant, and the workflow is now manual-only.
- Changed the expensive material-pilot workflow to manual-only to prevent every code push from starting another full campaign.
- Added a VTK local surface-normal thickness proxy and analytic controls. The corrected audit passed the cube, sphere and open-plane tests and screened all four gyroid meshes in workflow [49470221278](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49470221278). The lowest sampled local values are about 0.115–0.202 mm. This is a preliminary geometric proxy; some rays have no exit within the depth limit and are excluded. It is not a process qualification, certified minimum wall thickness, or supplier approval.
- Added the technical execution checkpoint [BL4S_2027_EXECUTION_SPRINT_2026-12-15.md](BL4S_2027_EXECUTION_SPRINT_2026-12-15.md), which consolidates the live official 2027 portal requirements, beamline compatibility, evidence limits, material state and current blockers.
- The proposal form specifically requires a student fallback contact aged 16 or older. Under-16 students may participate anonymously or with parental consent for data processing, but only students aged 16 or older on the first day of the September visit can travel. Each member's situation must be checked privately; do not store birth dates in this repository.
- The proposal must be student-authored. The official feasibility guidance says AI must not write or generate the proposal. Use AI only as a feasibility sounding board and for fact/calculation checks; the students must verify source documents and own the reasoning.
- No physical material has been purchased or manufactured. The BDT 5,000 manufacturing target remains unverified. Do not source or handle metal powder; any physical manufacturing decision belongs with a qualified, supervised supplier and written facility approval.

## 12. Current critical-action order
1. Confirm the fifth student and adult coach; identify a student fallback contact aged 16+ for the portal.
2. Check the age/consent requirements for every team member privately and ask BL4S about remote participation for non-travelling members.
3. Ask BL4S which of ELSA or DESY is the realistic fit for the high-energy tracking concept, and whether CLEAR is excluded unless the team redesigns the measurement.
4. Obtain written confirmation of detector/readout details, especially the clean complete-track rate, active-area fit, sample mounting and alignment.
5. Obtain written acceptance of the exact final solid alloy specimen and its complete supplier documentation. Do not treat the nominal simulation surrogate as the real material.
6. Wait for one material-pilot run to complete every analysis and artifact step before quoting material-specific Geant4 results.
7. Keep the written proposal student-authored; after the students have written it, review factual consistency and whether the method and limitations are understood.
8. Make the optional one-minute video after the written proposal is stable; manufacture physical specimens only after selection and written approval.

