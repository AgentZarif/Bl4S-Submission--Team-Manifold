# BL4S 2027 submission checklist — official requirements

**Rechecked:** 15 December 2026  
**Official pages:**  
- https://beamlineforschools.cern/proposal-submission/  
- https://beamlineforschools.cern/registration-2027/  
- https://beamlineforschools.cern/terms-and-conditions/  
- https://beamlineforschools.cern/how-to-take-part/

## Proposal requirements

- Written experiment proposal: maximum 1,000 words. The form accepts a 10% margin up to 1,100 words, but target 1,000 or fewer.
- Recommended content: motivation to participate and topic choice; experiment idea and how the beam will be used; what students hope to take away.
- Proposal PDF is required.
- A short summary of about 50 words is requested in the submission form.
- Optional: science education/outreach proposal up to 200 words.
- Optional: one-minute video introducing the team and proposal.
- Winners are selected on the written proposal; video and outreach are optional special-prize opportunities.
- Students must create the proposal together. Coaches can help students understand feasibility, but students must understand and own the proposal.
- Do not use CERN, DESY or ELSA logos. The BL4S logo may be used.
- Deadline: **12 March 2027, 23:59 CET (Geneva time)**.

**Development level expected:** the 2027 invitation says teams are not expected to submit a fully developed experiment. A feasible, creative and clearly explained concept is the aim; completed physical samples or prior beamline validation are not listed as entry prerequisites. The written proposal is mandatory; video and outreach are optional.

## Team and age requirements

- A team must have at least five members to be invited as a winning team.
- Up to nine students and one or two adult supervisors can be invited.
- Students under 16 on the submission date may participate anonymously or with parental consent for data processing. A parental consent document is needed for a personalised participation certificate.
- Only students who are at least 16 years old at the September 2027 visit can travel to the facility. The rules state there is no flexibility on this safety requirement.
- The team should confirm the age and travel eligibility of all members before assuming that every contributor can travel.

## Facility assignment

BL4S 2027 uses CERN CLEAR, DESY and ELSA. Teams do not select the final laboratory; BL4S assigns the facility that best matches the proposal. The proposal should therefore describe the beam and detector requirements, and avoid depending on unconfirmed equipment or a particular site.

## Team review before submission

- [ ] Confirm team has at least five members.
- [ ] Confirm which members will be eligible to travel in September 2027.
- [ ] Confirm parental consent or anonymous participation for any under-16 student at submission.
- [ ] Students collectively verify and rewrite the proposal in their own words.
- [ ] Every team member can explain the measurement, controls, uncertainty and null outcome.
- [ ] Confirm exact sample material, additives and safety documentation.
- [ ] Confirm sample dimensions, masses and print method.
- [ ] Review official beam/detector documents and adapt the proposal to facility capabilities.
- [ ] Prepare a PDF and check the word count.
- [ ] Enter the approximately 50-word summary in the form.
- [ ] Back up the final PDF and submission confirmation.


## Explicit AI-use rule (critical)

The official 2027 Experiment Feasibility page now states:

- AI tools may be used as a sounding board for feasibility questions.
- AI must **not** write or generate the proposal.
- Students must verify AI answers against the published technical documents.
- The proposal must reflect the students' own understanding, original ideas and scientific reasoning.

Therefore, the previous AI-generated proposal prose and form summary in this repository have been withdrawn and replaced with warnings. **Do not submit those old texts or copy their wording.** Students must write the experiment proposal and summary themselves. AI support is limited to factual checking, feasibility Q&A, calculation checks and critique of student-authored material without rewriting it.

Official source: https://beamlineforschools.cern/experiment-feasibility/

## Team form details to check

- The form asks for a coach contact and a student fallback contact who is at least 16 years old.
- The form separately records students aged 16+ and students under 16, including whether each under-16 participant is anonymous or has parental consent.
- The form requires one student fallback contact, who must be at least 16 years old.
- All student-count and gender-count fields must sum correctly.
- The team name appears on certificates exactly as entered; confirm spelling before saving.
- Keep a saved copy of the final PDF and form confirmation.

## 2027 facility feasibility snapshot

This is a technical comparison, not a facility assignment. BL4S selects the host facility that best matches the proposal.

| Facility | Published guide snapshot | Implication for current MCS design |
|---|---|---|
| ELSA | 0.8–3.2 GeV electron beam; six Mimosa26 ANEMONE planes; few-µm tracking; 2 × 1 cm² active area; 115 µs rolling shutter; guidance to avoid very high rates and limit beam rate to 100 kHz | Closest fit to the existing 3.2 GeV, six-plane simulation. The 115 µs shutter, coincidence/track rate, beam phase space, footprint and material approval are unresolved. |
| CLEAR (CERN) | 60–220 MeV/c electron beam; 0.8–10 Hz repetition; listed detectors include scintillators, lead-glass calorimeters, YAG screens/cameras and TimePix3; DAQ up to 2,000 events/s | The existing 3.2 GeV/ANEMONE simulation cannot be transferred unchanged. A lower-energy, different-detector experiment would need separate physics and simulation validation. |
| DESY | The main 2027 Beams & Detectors PDF describes pure electron or positron beams from 1–6 GeV/c, a typical six-plane telescope arrangement, few-µm tracking, and a 2 cm diameter beam at the experimental-area entrance. It usually provides one particle at a time; the momentum spread is typically around 0.15 GeV/c. | The current 3.2 GeV six-plane model is plausible in scale, but this does not confirm the exact BL4S telescope, plane positions, active area, event rate or sample station. |

Primary sources:
- Main 2027 Beams & Detectors guide: https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf
- ELSA feasibility guide: https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf
- CLEAR feasibility guide: https://beamlineforschools.cern/wp-content/uploads/2026/12/Feasibility_Prompt_CLEAR-CERN.pdf
- Facility guide landing page: https://beamlineforschools.cern/experiment-feasibility/
- Useful documents: https://beamlineforschools.cern/useful-documents/

## Facility-specific questions still outstanding

Ask BL4S/ELSA (and DESY if its current guide becomes available) to confirm usable six-plane tracks per second, rolling-shutter/trigger matching, sample footprint/holder clearance, exact tracker plane geometry and material, beam profile/divergence at the sample, sample alignment procedure, polymer safety approval, and realistic beam-time allocation. The listed 100 kHz is not an assurance that 100 kHz of unique usable six-plane tracks can be reconstructed.

## 15 December portal and facility audit updates

- The submission form has a required fallback student contact who is at least 16 years old; the form separates students aged 16+ from under-16 students and requires either anonymous participation or parental consent for data processing. A personalised certificate for an under-16 member requires the consent document.
- The form asks for the team name, one or two adult coaches, the age-group counts, school/country information, proposal word count, a category, an approximately 50-word summary, a PDF upload, optional outreach/video fields, and the team's total preparation time.
- The main Beams & Detectors PDF includes DESY beam and telescope information. Do not retain the old claim that DESY specifications are unavailable. DESY's 1–6 GeV/c range and typical six-plane tracking make it a plausible high-energy option, but exact BL4S readout/rate/geometry must still be confirmed.
- ELSA is still the closest match to the current ELSA-style Geant4 scenario, but 115 μs rolling shutter plus trigger association means the clean six-plane track rate needs written confirmation. The beamline's 100 kHz maximum recommendation is not a guarantee of that usable track rate.
- CLEAR's official feasibility prompt has a 1 × 1 m area, 60–220 MeV/c electrons, up to 2,000 DAQ events/s and no six-plane telescope in its listed detector set. The current GeV/six-plane simulation cannot be transferred to CLEAR unchanged.
- The official 2027 Experiment Feasibility page says AI must not write or generate the proposal. The FAQ allows transparent AI assistance for ideas and feasibility checks and warns against blind copy-paste. Use the stricter rule: students write all application prose themselves, disclose AI use if applicable, and verify technical claims against the official documents.
- The nominal AlSi10Mg Geant4 surrogate and the local-normal thickness audit are internal digital work only. Neither establishes a chosen material, manufacturing method, safety acceptance, or physical sample performance.

