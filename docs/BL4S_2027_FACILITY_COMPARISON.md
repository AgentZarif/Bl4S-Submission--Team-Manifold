# BL4S 2027 facility comparison for the gyroid MCS concept

**Audit date:** 13 December 2026  
**Purpose:** technical feasibility screening only. This is not a proposal and does not select the eventual host facility.

## Current conclusion

**ELSA remains the closest match to the current simulation, but DESY is also a credible high-energy telescope candidate.** Both provide GeV electron beams and beam telescopes. The current simulation is specifically an ELSA-style 3.2 GeV/c Gaussian-beam scenario with six planes and a 20 × 10 mm² active area; ELSA's published ANEMONE details therefore match it more closely. DESY's 2027 beam-and-detector guide also confirms an available beam telescope and a 1–6 GeV/c electron/positron beam, but the exact telescope configuration, beam profile and usable rate for this experiment still require confirmation.

**CLEAR is a different experimental regime.** Its 60–220 MeV/c electron beam and listed TimePix3/YAG/scintillator detector set do not support simply reusing the current six-plane GeV simulation. A CLEAR assignment would require a redesigned detector-observable plan and new low-energy transport/feasibility work.

The separate simplified DESY feasibility-prompt link currently renders a work-in-progress image, but this does not mean DESY information is absent: the main official 2027 Beams & Detectors document contains DESY beam properties and confirms beam-telescope availability.

## Comparison against the current design

| Item | DESY | ELSA (Bonn) | CLEAR (CERN) | Consequence |
|---|---|---|---|---|
| Particle and momentum | Electrons or positrons, 1–6 GeV/c | Pure electrons, 0.8–3.2 GeV | Pure electrons, 60–220 MeV/c | Existing 3.2 GeV/c simulation is compatible in momentum scale with DESY/ELSA, not CLEAR |
| Beam delivery | Usually one particle at a time; continuous within an 80 ms cycle | Continuously extracted; rate can be adjusted | Bunch trains; 0.8–10 Hz repetition | Exposure planning must use usable recorded tracks, not nominal beam extraction alone |
| Telescope | Beam telescope available; the 2027 guide describes silicon pixel planes, few-μm resolution, 2 × 2 cm² plane area and a typical six-plane arrangement | ANEMONE: six Mimosa26 planes, 18.4 μm pitch, few-μm tracking resolution | No six-plane telescope listed; TimePix3, scintillators, lead-glass calorimeters and YAG/CCD/CMOS screens are listed | DESY/ELSA support the current upstream/downstream tracking concept; CLEAR needs a different approach |
| Beam spot / area | Round beam, 2 cm diameter on entry to the experimental area; expands with distance | Adjustable beam cross-section, naturally sub-centimetre to millimetre scale | Compact 1 × 1 m experimental area | Beam profile and sample position must be confirmed for the assigned site |
| Readout / rate | Example rates at GeV energies are a few kHz and depend on momentum/secondary target; telescope/readout configuration must be confirmed | 115 μs rolling shutter; facility advises limiting beam to 100 kHz | DAQ up to 2,000 events/s; 0.8–10 Hz repetition | Unique, usable six-plane track rate is the key quantity; do not equate extraction rate with analysed tracks |
| Experimental area | About 5 × 10 m | Dedicated beamline footprint; sample/holder clearance to confirm | About 1 × 1 m | Setup must be compact and facility-compatible |
| Other constraints | Fixed installations include a large dipole magnet | No experimental magnet; complex telescope + camera + TPC combinations discouraged | Up to 10 days, 12 h/day; 2–3 weekday access periods/day | Primary plan should use one telescope and no magnet or complex detector combination |
| Material | Exact sample safety approval required | Radioactive/flammable materials strongly discouraged | Radioactive/flammable materials strongly discouraged | Exact polymer SDS/TDS and all additives/supports/coatings must be reviewed |

## ELSA-specific implications

1. The 3.2 GeV/c setting is at the upper end of the published 0.8–3.2 GeV range. Energy changes take 1–3 hours and availability depends on the primary experiment running at the time.
2. ANEMONE's six Mimosa26 planes are the closest match to the simulation's six-plane telescope model.
3. Its 115 μs rolling shutter is a major data-taking constraint. The team needs the actual usable, uniquely associated six-plane track rate, trigger/readout association procedure and impact of spill structure and detector occupancy.
4. ANEMONE's active area is 20 × 10 mm². The candidate 16 × 8 mm² analysis window fits; the full 16 × 16 mm² coupon face is larger in y. Sample alignment, the actual illuminated region and the sample holder must be agreed with ELSA.
5. The beam cross-section is adjustable, but the exact profile and divergence at the sample must be confirmed.
6. Use the telescope and its normal trigger/readout path unless facility staff approve anything more complex.

## DESY-specific implications

1. DESY's 1–6 GeV/c electron/positron range includes the 3.2 GeV/c simulation momentum.
2. The official 2027 guide confirms a beam telescope is available. Its general telescope section describes silicon pixel planes, few-μm tracking resolution and a typical six-plane arrangement with three planes before and three after the sample.
3. The guide states a 2 cm beam diameter on entry to the experimental area, with further spreading downstream. The simulation's Gaussian beam parameters must not be presented as confirmed DESY parameters.
4. DESY generally delivers one particle at a time. Its plotted example rates at GeV momenta are of order a few kHz and depend on secondary target and momentum; a realistic event budget must use the selected configuration and actual telescope/readout rate.
5. Confirm the exact telescope plane positions, active area, readout/trigger, track rate, sample station, beam profile and mounting constraints before making a detailed DESY-specific design claim.

## CLEAR-specific implications

1. CLEAR's 60–220 MeV/c range is far below the current 3.2 GeV/c simulation.
2. CLEAR lists scintillators, lead-glass calorimeters, neutron dose meters, YAG screens/cameras and TimePix3/Katherine readout, not the ELSA ANEMONE telescope.
3. The current six-plane hit reconstruction and GeV MCS results cannot be transferred directly.
4. A CLEAR assignment would need a new detector-observable plan, lower-energy MCS calculations, suitable tracking using confirmed equipment, a new Geant4 configuration and new validation.
5. The CLEAR feasibility prompt specifies a 1 × 1 m experimental area, up to 10 days of beam time, 12 hours/day, 0.8–10 Hz repetition and DAQ up to 2,000 events/s. It strongly discourages flammable targets.

## Questions to send to BL4S / facility contacts

- Which of DESY or ELSA can provide the closest practical six-plane tracking configuration for this measurement?
- For the assigned site, what are the exact tracker plane positions, active area, resolution, efficiency, readout and trigger configuration?
- What is the sustainable rate of unique, complete six-plane tracks after all readout and dead-time constraints?
- What beam profile, divergence and momentum spread should be assumed at the sample position?
- Can a 16 × 16 × 16 mm³ coupon be mounted while analysing the central 16 × 8 mm² window? What holder and clearance are available?
- What sample translation/alignment method and repeatability can the team expect?
- What are the permitted materials and safety documents required for the exact polymer, additives, supports, adhesives and coatings?
- What data formats and analysis software will be available to students during beam time?

## Official sources

- 2027 Beams & Detectors guide: https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf
- ELSA feasibility PDF: https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf
- CLEAR feasibility PDF: https://beamlineforschools.cern/wp-content/uploads/2026/12/Feasibility_Prompt_CLEAR-CERN.pdf
- Feasibility guide landing page: https://beamlineforschools.cern/experiment-feasibility/
- BL4S useful documents: https://beamlineforschools.cern/useful-documents/
- BL4S 2027 proposal submission: https://beamlineforschools.cern/registration-2027/

Published parameter summaries are not a substitute for written confirmation from the facility about the exact beam-time configuration.
