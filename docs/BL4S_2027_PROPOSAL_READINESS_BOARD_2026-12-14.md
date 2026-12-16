# Team Manifold — BL4S 2027 proposal-readiness board

**Last checked:** 16 December 2026  
**Purpose:** internal execution board and organizer-question list. This is not proposal text. The students must write their own submission.

## 1. Current decision

Keep the existing four 16 × 16 × 16 mm gyroid designs. Do not start a geometry redesign, manufacture specimens, or spend money now. The next milestone is a technically honest, student-authored proposal that describes one measurable question and distinguishes what is simulated from what a beam experiment would measure.

GyroidMCS remains supporting research software at **0.1.0 pre-alpha**. It is not the experiment's sole novelty claim and must not be described as a stable 1.0.0 library.

## 2. Eligibility and roster — resolve before treating the trip as assured

Official 2027 rules rechecked on 16 December 2026:

- A team needs at least **five students** to be eligible for the winning invitation to CERN, DESY or ELSA. Teams with fewer than five may still submit and can be shortlisted, but cannot win that invitation.
- A student who is under 16 on the day the coach submits the proposal can still participate anonymously or with parental/legal-guardian consent for data processing.
- A student must be at least 16 on the **first day of the September 2027 visit** to travel to the experimental site. The Terms and Conditions explicitly say there is no flexibility on this safety rule.
- The FAQ says remote participation and data analysis by additional students can be supported through data transmission and web link-ups. The team must ask BL4S how this applies to a student who cannot travel because of the age rule; do not assume a remote arrangement is guaranteed.
- Do not place students' dates of birth or personal identity details in this repository. Check each member's submission and travel eligibility privately with the coach and family.

**Actions**
- [ ] Confirm the fifth student and adult coach.
- [ ] Privately check which team members will be 16 or older on the actual first day of the September visit.
- [ ] Ask BL4S whether a non-travelling, under-16 team member can remain an active remote contributor during preparation, data-taking and analysis, and what parental-consent/privacy steps are required.
- [ ] Do not promise every team member an onsite trip.

## 3. Scientific question and measurement boundary

Working question: compare the finite-specimen transverse scattering response of the existing network and sheet gyroid coupons, while exploring whether the two pitch settings change that response.

Keep the analysis claim narrow:
- Candidate measured endpoint: matched-empty-reference central-68% width of reconstructed angular deflection, reported separately for x and y.
- Architecture contrast is primary; pitch contrast is secondary; architecture-by-pitch interaction is exploratory.
- Detector data provide reconstructed tracks and angular deflections. They do **not** directly measure CAD topology, genus, Betti numbers, path length through the STL, or a material-chord label.
- Four coupons are not exactly solid-fraction matched. With one coupon per factorial cell, architecture, pitch, interaction and an independent solid-fraction effect cannot all be separated. Describe a finite-specimen comparison; do not claim a pure topology-only causal effect.
- The existing four-class classifier missed its predeclared Stage-B per-class gate. It is not the primary experiment or a success criterion.

Before freezing the exact wording, the team must be able to explain in its own words: the observable, how the detector reconstructs it, why an empty-holder reference is needed, and what a null result would mean.

## 4. Facility feasibility — unresolved by design

The 2027 programme uses fixed-target facilities at CERN CLEAR, DESY and ELSA. Organisers assign selected teams to the site that best matches each proposal. The team must not assume that its current 3.2 GeV / six-plane simulation setup applies unchanged to every site.

- CLEAR's 2027 electron beam range is 60–220 MeV.
- The current ELSA description includes electron beams up to 3.2 GeV.
- A complete, verified DESY configuration and the final detector arrangement must be taken from the current official BL4S beam-and-detector documentation.
- The current GyroidMCS workflows are not a complete facility-matched Geant4 multiple-scattering and detector-response simulation. Do not imply that they are.

**Actions**
- [ ] Ask BL4S which tracker configurations can provide usable incoming and outgoing track information for a target-scattering measurement.
- [ ] Obtain the relevant beam species, momentum/energy, spread, profile, divergence and stability information.
- [ ] Obtain detector plane locations, active areas, resolutions, efficiencies, trigger/readout limits and available event fields.
- [ ] Ask whether empty-holder reference runs can bracket or alternate with sample runs.
- [ ] Confirm sample-holder geometry, alignment tolerances, sample-change time, permitted target dimensions and mass.
- [ ] Re-run material-transport and detector-response predictions only after the actual candidate facility/beam/detector inputs are supplied.

## 5. Material and manufacturing — no purchase or fabrication yet

Preferred candidate family: aluminium alloy. Initial supplier enquiry may specify AlSi10Mg produced by a qualified metal additive-manufacturing route, but this is only a candidate, not a facility approval.

Before manufacture or purchase, obtain written guidance on:
- whether the exact alloy, manufacturing route, supports, heat treatment, finishing and cleaning are acceptable;
- required alloy certificate, safety documentation and contamination controls;
- maximum/minimum dimensions and mass, sample-holder compatibility and mounting constraints;
- whether the four existing STL geometries are manufacturable at 16 mm scale with open, faithful features;
- an itemised written quote for all four coupons, including setup, post-processing, inspection, taxes and delivery.

All four specimens should use the same material and manufacturing route wherever feasible. After manufacture (and only after written approval), record measured dimensions, mass, density/areal density and surface condition. Then rerun material-dependent simulation using the actual measured specimen data.

The BDT 5,000 ceiling remains an unverified budget target. Do not use PLA/FDM rate cards as a proxy for metal additive manufacturing prices.

## 6. Proposal requirements and authorship

- Mandatory: written experiment proposal, up to 1,000 words, in English. The 2027 invitation explicitly says a fully developed experimental plan is not expected; the team needs a clear, creative and feasible idea.
- Deadline: **12 March 2027, 23:59 CET (Geneva time)**.
- Video: encouraged but not mandatory; make it after the proposal is stable, as the team decided.
- Outreach proposal: optional.
- The students must create the proposal themselves. AI assistance must be disclosed; BL4S warns that undisclosed AI use or blind copy-pasting may lead to disqualification.

Use this board for fact-checking and feasibility review, not as prose to paste into the submission. The team should be able to defend every sentence.

## 7. Questions to send to BL4S / the relevant facility

1. Would four 16 × 16 × 16 mm solid AlSi10Mg gyroid coupons, manufactured off-site by a documented metal-AM process and delivered as cleaned finished parts, be acceptable in principle? What alloy, process, cleaning, certificate and safety documents would be required?
2. What are the sample-station limits for target dimensions, mass, mounting, orientation, clearance and changeover?
3. Which available detector arrangement can reconstruct tracks before and after a target, and what are its plane positions, resolution, efficiency, trigger/readout limits and data fields?
4. What beam species and energy/momentum settings, momentum spread, transverse profile and divergence could be made available for this type of measurement at each candidate site?
5. Can the team take repeated empty-holder references and alternate them with sample measurements under comparable conditions?
6. How does the site-assignment process treat a proposal whose simulation currently matches one facility better than the others? What should the team state without knowing its eventual assignment?
7. For a team member who is allowed to participate in the competition but is below 16 on the September visit date, can that student participate remotely in preparation and analysis through the supported data links? What consent and data-access arrangements apply?

## 8. Next milestone order

1. Resolve roster, coach and private age/travel planning.
2. Send the feasibility questions above; do not manufacture or purchase.
3. Freeze one primary observable and make sure every student can explain the measurement.
4. Check all facility claims against the current official beam-and-detector document.
5. Have the students write their own proposal; obtain technical critique and correct unsupported claims.
6. Produce the optional video after the proposal is stable.
7. Manufacture only after selection and written approval of the exact specimen/material/process plan.
8. Continue GyroidMCS validation after the proposal milestone; release 1.0.0 only after its documented release gates pass.

## Official references checked on 14 December 2026

- [BL4S 2027 Terms and Conditions](https://beamlineforschools.cern/terms-and-conditions/)
- [BL4S 2027 FAQs](https://beamlineforschools.cern/faqs/)
- [How to take part / deadline](https://beamlineforschools.cern/how-to-take-part)
- [BL4S 2027 Beams and Detectors document](https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf)
- [GyroidMCS 1.0.0 release gates](GYROIDMCS_1_0_0_RELEASE_GATES.md)
- [BL4S facility feasibility and blockers](BL4S_2027_FACILITY_FEASIBILITY_AND_BLOCKERS.md)


## 16 December 2026 hardening update

The consolidated [readiness hardening audit](./BL4S_2027_READINESS_HARDENING_AUDIT_2026-12-16.md) is now the current decision record. It clarifies three separate gates: a credible scientific concept, an incomplete competition entry, and an unapproved physical beam experiment. Experimental validation is not a precondition for submitting a BL4S proposal; the official invitation says a fully developed proposal is not expected.

New evidence incorporated:
- The AlSi10Mg-versus-porous-alumina Geant4 material pilot completed 50 acquisitions across five seed blocks per material model (600,000 requested primaries total). It reports a positive simulated sheet-minus-network central-68 width contrast in both projections, while pitch and interaction intervals include zero. This remains simulation-only.
- A 3.24–6 μm independent Gaussian hit-noise perturbation did not remove the simulated architecture contrast. It does not model correlated alignment, efficiency, rolling-shutter association or facility systematics.
- The four-class Stage-B validation gate remains failed; it is not the primary experiment or a success criterion.
- Nominal AlSi10Mg coupon mass is about 5.46–5.50 g each from CAD volume and assumed density. No supplier quote, physical coupon, material certificate or facility approval exists. Sampled local-thickness proxies include features below 0.3 mm and require supplier review.
- ELSA remains the closest match to the current high-energy six-plane simulation; DESY is plausible; CLEAR is not a drop-in match. Use the standard telescope/readout path and do not make additional detectors essential without facility confirmation.
- ELSA technical and BL4S eligibility emails have been sent; responses are not yet recorded in the repository.

The priority is now team eligibility, standard telescope/readout confirmation, supplier review of the exact STLs/material, and student-authored proposal work. Do not launch another expensive simulation campaign merely to make the entry appear more complete.
