# Team Manifold — BL4S 2027 readiness hardening audit

**Audit date:** 16 December 2026  
**Scope:** scientific framing, existing evidence, facility fit, materials, and entry requirements.  
**Status:** internal decision record. This is **not** proposal text and must not be submitted or copied as the students' written entry.

## Executive decision

The project has a credible simulation-backed experiment concept. It does **not** have experimental validation, facility approval, approved physical samples, or a complete eligible team roster. Those absences do not automatically prevent a BL4S proposal: the official 2027 invitation says teams are not expected to submit a fully developed experiment, and the only mandatory entry component is the written experiment proposal. The task is to describe a simple, creative, physically plausible measurement, not to pretend the experiment has already been carried out.

The strongest defensible concept is:

> Compare the measured transverse multiple-scattering response of four specified finite gyroid specimens using an electron beam and tracking before and after the sample. Use matched empty-holder measurements and repeated acquisition blocks. Test the network-labelled versus sheet-labelled specimen contrast first; treat pitch as secondary.

That wording describes the measurement objective, not proposal prose. It must not be inflated into a claim that the detector measures topology, that the four samples isolate a pure causal architecture effect, or that a four-class classifier has been validated.

**Current state has three distinct gates:**

| Gate | Status | Meaning |
|---|---|---|
| Scientific concept | <strong>Credible, simulation-backed</strong> | The observable, controls, initial event budget and limitations are documented. |
| Competition entry | <strong>Incomplete</strong> | Team/coach/contact details and the students' own written proposal still need completion. |
| Physical beam experiment | <strong>Not yet approved</strong> | Material, sample manufacture, holder, detector configuration and usable track rate remain external dependencies. |

Do not conflate these gates. In particular, physical beam validation is not a prerequisite to entering BL4S.

## 1. Freeze the scientific scope

### Primary measurement

For each event, fit an incoming direction from the three upstream tracker planes and an outgoing direction from the three downstream planes:

`Δθx = θx,out − θx,in`  
`Δθy = θy,out − θy,in`

For each acquisition run, calculate the central-68% half-width separately in each projection:

`W68 = [Q84(Δθ) − Q16(Δθ)] / 2`

Use a matched empty-holder reference for each block. The proposed protocol brackets the specimen sequence with an empty-holder run before and after the four sample runs. The specimen response is reported as the target width minus the block's mean pre/post empty width. This is a measured target-versus-reference width difference; it is **not** an intrinsic sample-only variance obtained by subtracting widths.

The predeclared primary comparison should be the balanced sheet-minus-network contrast, separately for x and y and averaged over the two nominal pitch levels. A positive value means a larger measured width for the sheet-labelled pair. Report both projections whether or not they agree. The current internal decision rule requires both 95% block-level intervals to exclude zero before making a two-axis response-difference claim.

### Secondary questions

- The 4 mm versus 8 mm pitch contrast is secondary. Current material-pilot intervals include zero; do not advertise pitch discrimination as an established result.
- The architecture-by-pitch interaction is exploratory.
- Position-resolved maps can be a secondary diagnostic. They should not be the primary success condition because the four-class spatial-map validation gate failed.
- Four-way classification is not required for a successful experiment and must not be used as the proposal's success criterion.

### Correct interpretation of the four specimens

The four CAD solid fractions are 0.499399 (network-4), 0.499422 (network-8), 0.503133 (sheet-4), and 0.500190 (sheet-8). Their average sheet/network difference is about 0.4508%; the within-pitch imbalances are not equal. With one geometry in each cell of a 2×2 design, architecture, pitch and interaction already use all four cell means. A separate solid-fraction effect cannot be independently estimated from those same four specimens.

Therefore:
- Describe comparisons among **these four finite specimens**.
- Measure actual finished-coupon mass and dimensions if samples are manufactured.
- Report CAD and measured material-budget differences.
- Do not call them mass-matched, do not attribute the contrast purely to topology, and do not generalize from four coupons to all gyroids.

The detector measures positions and reconstructed directions. It does not directly measure genus, Betti numbers, CAD chord counts, or internal path length.

## 2. What the simulations support

### Completed material pilot

The canonical Geant4 11.4.3 / electromagnetic Option 4 campaign is Actions run [49468162946](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49468162946). It covered two nominal material models × five independent seed blocks × five acquisitions per block = 50 transport runs, with 12,000 primary electrons per acquisition (600,000 requested primaries total). It used the four supplied STL geometries, a 3.2 GeV/c electron scenario, a six-plane idealized tracker, and the fixed 16 × 8 mm² incoming-intercept analysis window.

Under those simulation assumptions:
- The sheet-minus-network central-68% width contrast was positive in both projections in all five seed blocks for both nominal material models.
- For nominal AlSi10Mg, the mean contrasts were +0.05917 mrad (x) and +0.04953 mrad (y), with five-block 95% intervals [+0.03632, +0.08202] and [+0.03954, +0.05951] mrad.
- For the porous-alumina surrogate, the corresponding means were +0.04047 mrad (x) and +0.05659 mrad (y).
- All four pitch-contrast intervals and all four interaction intervals included zero.

A reduced-order independent-Gaussian hit-noise augmentation kept the simulated AlSi10Mg architecture contrast positive in both projections through the tested 3.24–6 μm per-hit RMS scenarios. This is a limited noise-perturbation study of stored simulated hits, not a full detector/systematics simulation and not independent experimental validation.

The event-budget resampling suggests about 10,000 accepted reconstructed complete six-plane tracks within the 16 × 8 mm² fiducial per acquisition as a provisional starting point. At that count, the finite-track sampling SD of the architecture contrast was about 0.0068 mrad (x) and 0.0064 mrad (y) in the development simulation. This excludes physical beam and detector systematics, calibration drift, print variability, and material uncertainty. It is not a facility rate or a validated power calculation.

Primary report: [AlSi10Mg material pilot](../GYROID_GEANT4_BENCHMARK_v2/reports/ALSi10Mg_MATERIAL_PILOT_RESULTS_2026-12-15.md). Resolution caveats: [tracker angular-resolution audit](../GYROID_GEANT4_BENCHMARK_v2/reports/TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md).

### Evidence that must remain negative

The Stage-B four-class validation gate **failed**: 10/12 correct overall, but sheet-4 recall was 1/3, below the predeclared per-class requirement. The sealed Stage-B final-test cohort remains untouched. The later 20/20 Stage-C run was a training-only replay, not independent validation.

The correct statement is that the four-class classifier is not validated. This does not invalidate a simpler proposal centred on measuring a continuous angular-spread response. It does mean the proposal must not promise reliable four-way recognition.

## 3. A simple, defensible acquisition plan

The internal planning protocol uses one normal-incidence view and five independent blocks. Each block has:
1. an empty-holder run;
2. one acquisition for each of the four coupons in a pre-generated balanced order;
3. a second empty-holder run.

That is 30 acquisitions in total. It is a planning design, not a requirement imposed by BL4S and not yet a facility-approved beam-time schedule.

The block—not the individual track—is the uncertainty unit. Tracks within a run share beam, alignment, detector and acquisition conditions; they are not independent experimental replicates. Report the five block-level contrasts, their mean, spread and interval. Record both empty-reference widths and all operational deviations. Do not drop a block because its specimen result is inconvenient.

A valid result includes any of the following:
- a reproducible sheet/network-labelled specimen-response difference;
- an axis-dependent or otherwise more complicated response;
- no difference resolved at the achieved precision;
- sufficient data-quality limitations that the result is inconclusive.

All are scientifically interpretable. A four-way classifier is not needed.

### Keep the apparatus uncomplicated

The required concept is an electron beam, a target station, and a tracking arrangement capable of reconstructing directions before and after the target. Prefer the facility's standard telescope and standard readout path. Do not make an extra FE-I4 plane, a second detector system, a camera, a TPC, sample rotation, or multiple-angle acquisition essential to the proposal unless facility staff confirm that the combination is already supported and does not create an integration burden.

A time-reference plane or trigger-ID path may improve event association, but it must be optional rather than a hard dependency until the host facility confirms the configuration. The ELSA guide specifically warns against complex multi-detector combinations because of readout integration challenges.

## 4. Material and manufacturing gate

### Current candidate

AlSi10Mg is the leading **candidate for facility and supplier discussion**, not an approved or ordered material. The Geant4 model uses nominal composition 90.0 wt% Al, 9.7 wt% Si and 0.3 wt% Mg at 2.67 g/cm³. This is not a supplier certificate or a measured density.

For the four exact 16 mm STL solids, the nominal CAD-material mass is approximately 5.46–5.50 g per specimen and 21.90 g total at that assumed density. These are volume×density estimates only; they exclude manufacturing supports, machining, finishing, rejects, minimum-order charges, inspection, packaging, tax and delivery. They do not demonstrate that four parts can be made within the team's budget.

A separate local-normal-thickness screen found sampled feature-thickness proxies as low as roughly 0.115–0.202 mm, with about 1.0–2.1% of valid sampled measurements below 0.3 mm. This is not a minimum-feature guarantee or process qualification. A metal-AM supplier must inspect the actual STLs and confirm manufacturability before the parts are described as printable.

### Material decision rule

- Do not revert to generic PLA without written approval of the exact finished formulation. The official BL4S example-experiment material says CERN and DESY permit only non-combustible, non-biological samples; the ELSA and current CLEAR feasibility prompts strongly discourage flammable targets.
- Use one exact, certified material and one manufacturing route for all four coupons if feasible.
- Obtain the exact alloy/ceramic grade, composition certificate, density evidence, safety documentation, cleaning/finishing details and written facility acceptance.
- Obtain an itemised supplier quotation and minimum-feature review before promising fabrication or a budget.
- After approved manufacture, measure finished mass and dimensions with stated uncertainties, then replace nominal inputs with as-built values.

The porous-alumina Geant4 model is an alternative material study, not a ready-to-use fallback. Its current 50%-solid STL geometry cannot simply be relabelled as a 14.6%-solid ceramic design; a ceramic pivot would require regenerated geometries, new thickness/shrinkage checks and new material-dependent transport.

Do not manufacture, purchase, or ship samples before supplier feasibility and written facility/material review.

## 5. Facility compatibility — do not overclaim

BL4S assigns the host site; the team must not write as though it can choose ELSA. The published 2027 envelopes make ELSA and DESY the natural high-energy tracking candidates. CLEAR is not a drop-in replacement for the current simulation.

| Facility | Published 2027 envelope | Project consequence |
|---|---|---|
| **ELSA** | Electron beam 0.8–3.2 GeV; six-plane Mimosa26 ANEMONE telescope; 20 × 10 mm² active area; rolling-shutter readout | Closest to the current GeV / six-plane model. The 16 × 8 mm² fiducial fits inside the active area; the full 16 × 16 mm² coupon face does not. Confirm mechanical clearance, plane geometry, beam phase space, event association and sustained usable-track rate. |
| **DESY** | Electron/positron beam 1–6 GeV/c; beam telescope described in the main 2027 guide | Plausible high-energy alternative. Exact telescope configuration, active area, trigger/readout, usable track rate and mounting must be confirmed. |
| **CLEAR** | Electron beam 60–220 MeV/c; TimePix3, scintillators, calorimeter and YAG/camera systems listed; compact 1 × 1 m² area | The 3.2 GeV six-plane model cannot be transferred. A CLEAR assignment requires a new low-energy transport and a detector arrangement that demonstrably reconstructs incoming and outgoing directions. Do not imply that this currently exists. |

For ELSA, the 100 kHz figure is a beam-rate limit/recommendation, not a measured rate of unique analysis-usable six-plane tracks. The MIMOSA26 115.2 μs rolling-shutter period does not by itself specify the track rate. The facility must establish trigger association, double-frame handling, live time and the sustained rate after all six-plane and 16 × 8 mm² fiducial cuts. Do not put a fixed beam-time promise in the proposal using the 100 kHz number.

For all facilities, the essential questions are: can the standard telescope reconstruct incoming and outgoing tracks around a target; what is the actual beam energy and phase space; what sample envelope and mount fit; and can matched empty-holder data be taken? If not, the design must be adapted before claiming facility fit.

## 6. BL4S entry requirements rechecked on 16 December 2026

- The written experiment proposal is mandatory, in English, PDF, up to 1,000 words. The submission form asks for an approximately 50-word summary.
- The 2027 invitation says a fully developed experiment proposal is **not** expected. The proposal should explain motivation, the experiment idea/how the beam is used, and what students hope to learn.
- The one-minute video and outreach proposal (up to 200 words) are optional. They are not prerequisites for submitting or for selection of experiment teams.
- BL4S states that a team needs at least five students to be eligible for a winning-site invitation; up to nine students and one or two adult supervisors may be invited. The current working roster has four confirmed students, so a fifth must be confirmed before the team can assume it meets the winning-team requirement.
- The online form asks for at least one coach and a student fallback contact who is at least 16 years old. The student-count, age-group, gender and school fields must reconcile.
- Students younger than 16 on submission day may participate anonymously or with parental consent for data processing; a personalised participation certificate requires the consent document. Students must be 16 or older on the September 2027 visit to travel to the host facility. These personal details belong in the official form/private team records, not this repository.
- AI may be used as a feasibility sounding board and for factual/calculation checking. The official feasibility page says AI must not write or generate the proposal. The students must author the application themselves.

Official references:
- [2027 invitation](https://beamlineforschools.cern/wp-content/uploads/2026/10/Invitation_English_2027.pdf)
- [Eligibility and terms](https://beamlineforschools.cern/terms-and-conditions/)
- [Live 2027 submission form](https://beamlineforschools.cern/registration-2027/)
- [AI and facility-feasibility guidance](https://beamlineforschools.cern/experiment-feasibility/)
- [ELSA prompt](https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf)
- [Current CLEAR prompt](https://beamlineforschools.cern/wp-content/uploads/2026/12/Feasibility_Prompt_CLEAR-CERN.pdf)
- [2027 Beams & Detectors guide](https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf)
- [2027 Example Experiments](https://beamlineforschools.cern/wp-content/uploads/2026/10/BL4S_Example_Experiments_2027.pdf)

## 7. External dependencies and current action state

Two emails have already been sent:
- **ELSA technical questions:** whether the proposed standard telescope/readout configuration can provide suitable track association, what the actual sustained usable-track rate is, what plane geometry and calibration data are available, and what sample dimensions/material/holder restrictions apply.
- **BL4S eligibility question:** whether a student who cannot travel because of the age rule can still contribute remotely and what the fallback student-contact role requires.

No facility response or commissioning dataset is recorded in the repository snapshot used for this audit. The normalized ELSA CSV auditor is ready for properly exported trigger, time-reference and track tables, but it does not read raw DAQ formats and cannot substitute for facility-side reconstruction or validation.

## 8. Priority order — do these, not more speculative simulations

1. **Team eligibility:** confirm the fifth student and adult coach; privately identify an eligible 16+ student fallback contact. Resolve parental-consent/anonymous-participation choices with the coach; never put birth dates in GitHub.
2. **Facility answer:** use the already-sent ELSA/BL4S requests. Ask for a standard, low-complexity telescope/readout path first; make any extra time-reference device optional.
3. **Material feasibility:** ask a supplier to inspect the exact four STLs and quote AlSi10Mg (or a documented non-combustible alternative), including minimum-feature and post-processing constraints. Obtain facility approval for the exact final material/process before purchase.
4. **Student ownership:** each student should be able to explain MCS, the upstream/downstream track measurement, the empty reference, the primary contrast, the limitations and the null outcome. The students then write their own proposal from their understanding.
5. **Technical review:** after the students have written their own text, check every claim against the evidence ledger and official facility documents without rewriting or generating proposal prose.
6. **Submission packaging:** prepare the student-authored PDF, form summary, accurate team details and backup. Do the optional video/outreach only if the students have a genuine, useful contribution and time.

### Explicit stop list

- Do not launch another Stage-C fresh-validation run for the sake of making the submission look more complete.
- Do not open the sealed Stage-B final-test bank.
- Do not build a new four-class classifier or claim the current one succeeded.
- Do not run another 50-run Geant4 material campaign without a specific owner-approved question.
- Do not print or purchase specimens before exact material/process review and facility acceptance.
- Do not spend time preparing an optional video before the students' written proposal is stable.

## Final assessment

**The experiment concept is credible enough to take into the student proposal-development stage.** It is not yet ready to submit because the team roster and student-authored proposal are incomplete. It is not yet ready to run because sample and facility approvals are unresolved. Neither gap requires pretending that experimental validation was a BL4S entry requirement. The strongest improvement now is disciplined scope, a fifth team member, low-complexity facility fit, and a material/manufacturing decision—not another classifier.
