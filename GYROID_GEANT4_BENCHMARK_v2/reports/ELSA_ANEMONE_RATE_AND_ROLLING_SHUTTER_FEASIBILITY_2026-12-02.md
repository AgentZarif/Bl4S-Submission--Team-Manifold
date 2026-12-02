# ELSA ANEMONE rate and rolling-shutter feasibility question

**Date:** 2 December 2026  
**Status:** unresolved facility/DAQ question; the calculations below are a first-order timing sanity check, not a validated detector dead-time model.

## Officially documented numbers

The ELSA 2027 feasibility prompt describes the ANEMONE telescope as:
- six Mimosa26 planes;
- 18.4 μm pixel pitch and a few-micrometre tracking resolution;
- 115 μs rolling-shutter readout;
- 2 × 1 cm² active area.

The same document says the extraction rate can vary from 1 Hz to 625 MHz but recommends avoiding very high rates and limiting the beam to 100 kHz. It does **not** state that 100 kHz is a safe or validated track-reconstruction rate for ANEMONE.

Source: https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf

## Poisson occupancy sanity check

If beam arrivals were a stationary Poisson process at rate R and a 115 μs readout interval acted like a single event-integration window, the expected number of arrivals in one interval would be:

[
\mu=R\times115\,\mu\mathrm{s}
]

The probability of two or more arrivals in that interval would be:

[
P(N\ge2)=1-e^{-\mu}(1+\mu).
]

| Assumed beam rate | Mean arrivals per 115 μs | P(two or more) per interval |
|---:|---:|---:|
| 100 Hz | 0.0115 | 0.00656% |
| 1 kHz | 0.115 | 0.613% |
| 10 kHz | 1.15 | 31.9% |
| 100 kHz | 11.5 | 99.987% |

This is a **deliberately simple warning calculation**. Mimosa26 rolling shutter does not necessarily behave as a single global event gate: row-by-row integration, TLU/trigger logic, particle position, track matching across planes, and DAQ firmware can all change the actual overlap/ambiguity rate. The table must not be interpreted as the true telescope efficiency or as proof that 100 kHz cannot be used.

## Why it matters for this experiment

The proposed experiment needs six associated hits per electron to reconstruct upstream and downstream tracks. Multiple electrons arriving within overlapping sensor integration/readout windows may create:
- more than one hit candidate in a plane;
- ambiguous association of hits across the six planes;
- ghost tracks or wrong upstream/downstream pairings;
- occupancy-dependent tracking inefficiency and spatially nonuniform acceptance.

Those effects could bias the per-cell scattering maps and mimic or erase class differences.

## Questions for ELSA/ANEMONE operators

Before choosing ELSA, obtain explicit answers to:

1. Is the stated 115 μs rolling-shutter value the full-frame readout period, the effective sensitive integration time per row, or the minimum frame spacing?
2. What beam particle rate is recommended for **six-plane track reconstruction**, not merely beamline operation?
3. What trigger and timestamp information are available from the Mimosa26 telescope and AIDA/EUDET TLU? Can hits from one electron be associated unambiguously across six planes?
4. Can the delivered beam rate be reduced to a few hundred Hz or approximately 1 kHz for low-occupancy tracking while retaining sufficient statistics over BL4S beam time?
5. Can the scintillator rate counter provide a calibrated live rate and spill structure during data taking?
6. Are the six planes operated in a mode that can reconstruct multiple tracks in one rolling-shutter frame, and what is the demonstrated efficiency/purity versus rate?

## Recommended simulation and acquisition plan

- Keep the primary ELSA Geant4 scenario at 2.9 and 3.2 GeV, with the candidate Gaussian beam profile, but treat the 100 kHz document limit as a beamline ceiling—not the assumed tracker rate.
- Ask the telescope operators for a tracking-safe rate and DAQ timing model.
- If the response is approximately Poisson-window limited, an initial low-occupancy study at 100 Hz and 1 kHz is reasonable to discuss, but do not present either as approved until confirmed.
- Simulate or analytically inject multi-track occupancy only after the real timing/association model is known. Independent Geant4 single-electron histories do not model telescope pile-up.
- During Stage B, report track reconstruction efficiency, fake/ambiguous track fraction, per-cell occupancy and map stability versus the agreed beam rate.
- If ELSA needs rates higher than the telescope can track cleanly, DESY or a different readout arrangement must be reconsidered rather than assuming an offline classifier can repair ghost tracks.

## Decision

**ELSA readout-rate feasibility is not passed.** The 115 μs readout and 100 kHz beamline ceiling create a potentially serious multi-track association issue. The simple calculation demonstrates why this must be raised with the facility; it does not establish the true telescope pile-up behavior. Obtain the operator's validated track-rate limit and DAQ timing explanation before calling the ELSA scenario experimentally feasible.
