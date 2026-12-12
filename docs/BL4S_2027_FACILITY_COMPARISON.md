# BL4S 2027 facility comparison for the gyroid MCS concept

**Audit date:** 12 December 2026  
**Purpose:** technical feasibility screening only. This is not a proposal and does not select the eventual host facility.

## Current conclusion

**ELSA is the closest match to the existing GyroidMCS/Geant4 scenario**, because the published 2027 guide lists a 0.8–3.2 GeV electron beam and a six-plane silicon beam telescope. The existing benchmark's principal pilot setting is 3.2 GeV/c with six tracker planes.

However, ELSA is not yet confirmed as the assigned facility, and several important constraints remain unresolved—especially the 115 μs rolling-shutter readout, unique usable six-plane track rate, sample footprint/holder, beam phase space and material safety.

CLEAR cannot run the current simulation unchanged: its published beam range is 60–220 MeV/c and its listed detector set is different. A CLEAR assignment would require a new measurement design and independent physics/transport study.

The DESY-specific feasibility link on the current BL4S page returned a work-in-progress image when checked on 12 December 2026. Do not make DESY-specific claims until a readable current guide is obtained.

## Comparison against the current design

| Item | ELSA | CLEAR (CERN) | Current GyroidMCS design relevance |
|---|---|---|---|
| Particle | Pure electron beam | Pure electron beam | Both provide electrons |
| Momentum/energy | 0.8–3.2 GeV; energy changes take 1–3 hours | 60–220 MeV/c | Existing principal simulation at 3.2 GeV/c fits ELSA only |
| Tracker | ANEMONE: six Mimosa26 silicon planes | No six-plane ANEMONE listed; listed devices include TimePix3, scintillators, lead-glass calorimeters and YAG/CCD/CMOS screens | Existing hit reconstruction assumes six tracking planes |
| Spatial information | 18.4 μm pixel pitch; few-μm tracking resolution | TimePix3 256×256 pixels, 55 μm pitch; different detector response | ELSA is closer to current hit-plane model |
| Active area | 2 × 1 cm² (20 × 10 mm²) | Experimental area 1 × 1 m; detector specifics differ | Current 16 × 8 mm² analysis window fits the ANEMONE active area; full 16 × 16 mm² sample face does not fit wholly within 20 × 10 mm² |
| Readout | 115 μs rolling shutter; AIDA/EUDET TLU options | DAQ up to 2,000 events/s; listed repetition rate 0.8–10 Hz | Rate/occupancy must be calculated and confirmed; beam extraction limit is not the same as unique usable tracks |
| Rate guidance | Continuously variable; facility advises avoiding very high rates and limiting beam to 100 kHz | 0.8–10 Hz repetition; 1–150 microbunches in a train | Must account for trigger matching, shutter, spills and dead time |
| Other constraints | Less than 10 days; no experimental magnet; complex combined detector setups discouraged | Less than 10 days; 12 h/day; 2–3 weekday area accesses/day; experiments should provide student-visible feedback where possible | Build an uncomplicated single-telescope measurement and fit within the allocated days |
| Material | Radioactive/flammable targets strongly discouraged | Radioactive/flammable targets strongly discouraged | Exact polymer SDS/TDS and written safety decision required |

## ELSA-specific technical implications

1. The 3.2 GeV/c setting is available in the published range, but its availability depends on the primary experiment running at the time. Changing energy takes 1–3 hours.
2. The six-plane ANEMONE telescope is the closest match to the six-hit-plane track reconstruction used in the benchmark.
3. The 115 μs rolling shutter is a major data-taking constraint. It is not enough to quote the nominal extraction rate. The team needs the actual usable, uniquely associated six-plane track rate, the trigger/readout association procedure, and the impact of spills and detector occupancy.
4. ANEMONE has 20 × 10 mm² active area. The 16 × 8 mm² candidate analysis window lies inside that area; the full 16 × 16 mm² coupon face is larger than the tracker active area in y. The beam spot/window and sample alignment must be discussed with ELSA.
5. The facility guide describes an adjustable beam cross-section operating natively from sub-centimetre to millimetre scale. The exact beam profile and divergence at the sample must still be confirmed.
6. ELSA discourages complex simultaneous telescope + camera + TPC combinations. The primary concept should use the telescope and its normal trigger/readout path only unless facility staff approve something more complex.
7. No experimental magnet is available. The proposed measurement does not require one.

## CLEAR-specific implications

1. CLEAR's published electron momentum range is 60–220 MeV/c, far below the 2.9–3.2 GeV/c ELSA-like simulation settings.
2. CLEAR lists scintillators, lead-glass calorimeters, neutron dose meters, YAG screens/cameras and TimePix3/Katherine readout. It does not list the six-plane ANEMONE telescope.
3. The current six-plane hit reconstruction and GeV MCS results therefore cannot be transferred directly to CLEAR.
4. A CLEAR assignment would need a new detector-observable plan, lower-energy MCS calculations, a suitable tracking arrangement using confirmed equipment, new Geant4 configuration and new validation.
5. CLEAR's guide states a 1 × 1 m experimental area, up to 10 days of beam time, 12 hours/day, 0.8–10 Hz repetition and DAQ up to 2,000 events/s. The guide strongly discourages flammable targets.

## DESY status

The current feasibility landing page lists a DESY document, but the linked resource returned a work-in-progress image during this audit. Its detailed beam, tracking and readout parameters are therefore **not verified here**. Obtain the current document from BL4S/DESY before any DESY-specific proposal claim or comparison.

## Questions to send to BL4S/ELSA

- Is the 3.2 GeV electron setting likely to be available during BL4S beam time, and can the team expect a stable energy throughout the sample runs?
- What beam profile, divergence and energy spread should be assumed at the sample position?
- What is the actual sustainable rate of unique six-plane ANEMONE tracks, considering the 115 μs rolling shutter, trigger association, spill structure and DAQ dead time?
- Can the team use a 16 × 16 × 16 mm³ sample while restricting the measured/analysed region to 16 × 8 mm²? What sample holder and clearance are available?
- What sample translation/alignment method and repeatability can the team expect?
- What are the permitted materials and the safety documentation required for the exact proposed polymer, additives, supports, adhesives and coatings?
- What data formats and analysis software are available to students during beam time?

## Official sources

- ELSA feasibility PDF: https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf
- CLEAR feasibility PDF: https://beamlineforschools.cern/wp-content/uploads/2026/12/Feasibility_Prompt_CLEAR-CERN.pdf
- BL4S feasibility guide landing page: https://beamlineforschools.cern/experiment-feasibility/
- BL4S useful documents: https://beamlineforschools.cern/useful-documents/
- BL4S facility-assignment guidance: https://beamlineforschools.cern/registration-2027/

Published parameter summaries are not a substitute for written confirmation from the facility about the exact beam-time configuration.
