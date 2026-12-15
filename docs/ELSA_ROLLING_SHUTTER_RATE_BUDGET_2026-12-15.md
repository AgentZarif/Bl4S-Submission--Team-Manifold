# ELSA rolling-shutter and beam-rate feasibility note

**Date:** 15 December 2026  
**Scope:** arithmetic screening from the published ELSA 2027 feasibility prompt. This is not an ANEMONE performance model, facility confirmation, or operating recommendation.

## 1. Published values used

The ELSA 2027 feasibility prompt states:

- Electron beam momentum/energy can be selected from 0.8 to 3.2 GeV; 2.9 and 3.2 GeV are identified as favourable settings depending on the primary experiment.
- At 3.2 GeV, the listed energy spread is **less than 0.8%**. The prompt does not define this percentage as Gaussian RMS, FWHM, or another width convention.
- **Preferred secondary-user mode (the mode most relevant to the current BL4S ELSA concept):** energy fixed at 2.9 or 3.2 GeV; extraction rate 1 Hz–100 kHz; spill duration 4–8 s depending on the primary experiment.
- **Exclusive detector-test-beam mode:** energy selectable from 0.8–3.2 GeV; extraction rate 1 Hz–625 MHz. The broader ELSA feasibility prompt gives 3–60 s spills with a 2 s pause between spills. These are distinct modes; do not combine the exclusive-mode rate/spill envelope with the preferred secondary-user mode.
- The feasibility prompt advises avoiding very high rates and limiting the beam rate to 100 kHz.
- ANEMONE consists of six Mimosa26 planes with 18.4 μm pitch, few-μm tracking resolution, a 115 μs rolling shutter, and 2 × 1 cm² active area.
- An ATLAS FE-I4 time-reference plane is listed with 25 ns timestamping and 2 × 2 cm² active area. The prompt also lists AIDA/EUDET TLU availability.

Primary sources: [ELSA feasibility prompt for BL4S 2027](https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf), pp. 1–2; [BL4S 2027 Beams & Detectors guide](https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf), ELSA section (p. 12). The documents describe different operating modes; values are reported with their mode labels rather than collapsed into one envelope.

## 2. Energy-spread interpretation: do not silently convert the limit to sigma

The repository's earlier 0.0256 GeV/c Gaussian-spread run used

\[
0.008 \times 3.2\;\mathrm{GeV}/c = 0.0256\;\mathrm{GeV}/c
\]

as the requested Gaussian standard deviation. This is a valid **sensitivity-test parameter**, but the official prompt only says energy spread is below 0.8%; it does not state the statistical convention or provide the measured distribution at the experimental target. Therefore:

- Do not describe 0.0256 GeV/c RMS as the ELSA beam's measured or guaranteed RMS.
- Preserve the fixed-momentum 3.2 GeV/c case as a control.
- Label any Gaussian sigma scan as an assumed sensitivity study until the facility confirms the distribution and convention.
- For facility-matched simulation, request the momentum distribution at the target, including the width definition and whether tails/non-Gaussian structure matter.

No beam model has been changed by this note.

## 3. Rolling-shutter overlap: a transparent Poisson screening calculation

A deliberately simplified calculation illustrates why the 100 kHz beam-rate ceiling cannot be equated with a 100 kHz clean six-plane track rate.

If arrivals were a stationary Poisson process at rate \(R\), the expected number in a time interval equal to the stated shutter duration \(\tau=115\;\mu\mathrm{s}\) would be

\[
\lambda=R\tau, \qquad
P(N\geq 2)=1-e^{-\lambda}(1+\lambda).
\]

| Assumed arrival rate | Mean arrivals per 115 μs | Poisson probability of 2+ arrivals in that interval |
|---:|---:|---:|
| 1 kHz | 0.115 | 0.61% |
| 3 kHz | 0.345 | 4.74% |
| 5 kHz | 0.575 | 11.37% |
| 10 kHz | 1.150 | 31.92% |
| 100 kHz | 11.500 | 99.987% |

Under this simplified model, the rate corresponding to a 1%, 5%, or 10% probability of two or more arrivals in a 115 μs interval is approximately 1.29, 3.09, or 4.62 kHz, respectively.

**Critical limitation:** this is not a measured ANEMONE pile-up probability and must not be used as a beam-rate prescription. The six planes have rolling readout, not necessarily one global 115 μs event gate; spatially separated tracks, pixel occupancy, sensor timing, trigger logic, spill structure, and the time-reference plane all affect whether multiple arrivals can be separated. The calculation is only an order-of-magnitude warning against assuming that the beam-rate ceiling equals the usable track rate.

The time-reference plane's 25 ns timestamping may help associate events, but the public prompt does not document the full coincidence/association logic between it and all six Mimosa26 planes. Do not assume it removes ambiguity without facility confirmation.

## 4. Questions that close this blocker

Request written answers from ELSA/BL4S to the following:

1. What is the measured momentum distribution at 3.2 GeV at the target, and is the quoted <0.8% width RMS, FWHM, or another definition?
2. What is the sustainable beam rate for **unique, correctly associated six-plane tracks**, not merely the extraction rate?
3. How are the six Mimosa26 rolling-shutter planes associated with the ATLAS FE-I4 time-reference plane and AIDA/EUDET TLU?
4. What occupancy, multi-track ambiguity, dead-time and efficiency limits apply at the proposed beam intensity?
5. Can target and empty-reference runs be taken at the same beam/readout settings, with per-run live time, trigger counts, and track-quality metadata?

Until these answers are available, the existing ELSA-style Geant4 results remain conditional simulations. The code's 12,000 generated primaries per run and the measured number of reconstructed simulation tracks are not a prediction of facility acquisition time.

## 5. Disposition

- Keep the existing 3.2 GeV/c fixed-momentum run as a control scenario.
- Keep the previously run 0.0256 GeV/c Gaussian sigma case labelled as a sensitivity test, not as an ELSA beam specification.
- Do not set an operating-rate target from this Poisson calculation.
- Do not claim 100 kHz clean six-plane tracking.
- Update the facility model only after the facility supplies the momentum distribution, readout association, and sustainable accepted-track rate.


## 6. Gaussian beam containment in the tracker and analysis window

The current ELSA-style simulation uses a centered, separable Gaussian transverse beam with
\[
\sigma_x=4\;\mathrm{mm},\qquad \sigma_y=2\;\mathrm{mm}.
\]
The ANEMONE active area is 20 × 10 mm² (half-widths 10 mm and 5 mm). The hit-analysis window is 16 × 8 mm² (half-widths 8 mm and 4 mm).

For independent centered Gaussian coordinates, the ideal geometric containment in a rectangle with half-widths \(a,b\) is
\[
P=\operatorname{erf}\!\left(\frac{a}{\sqrt{2}\sigma_x}\right)
  \operatorname{erf}\!\left(\frac{b}{\sqrt{2}\sigma_y}\right).
\]

| Rectangle | X containment | Y containment | Combined ideal containment |
|---|---:|---:|---:|
| 16 × 8 mm² analysis window | 95.45% | 95.45% | **91.11%** |
| 20 × 10 mm² telescope active area | 98.76% | 98.76% | **97.53%** |

Thus, under the stated idealized centered-Gaussian assumptions, about 8.89% of incident tracks lie outside the analysis window, while about 2.47% lie outside the full telescope active area. The analysis window intentionally excludes an additional fraction of tracks near the sensor edges.

**Interpretation limits:** this is an analytic geometric acceptance estimate, not a measured tracking efficiency or a complete detector acceptance. It assumes a centered, separable Gaussian with the simulation's nominal widths; it excludes alignment offsets, divergence, target-induced scattering before/within the sample, sensor inefficiency, dead regions, rolling-shutter association and reconstruction losses. The facility must confirm the beam centroid/profile at the sample and the telescope registration before this estimate is used to predict accepted data volume.

No Geant4 parameters were changed. The existing simulation's reconstructed-track counts should continue to be taken from its run outputs, not replaced by this idealized estimate.


## 7. Beam-centroid offset sensitivity (15 December 2026)

Section 6 assumes that the Gaussian beam centroid coincides exactly with the centre of each rectangular acceptance region. That alignment is not yet confirmed by ELSA. The following calculation quantifies the sensitivity to illustrative centroid offsets without treating any offset as a measured facility tolerance.

For independent Gaussian coordinates with standard deviations \(\sigma_x=4\;\mathrm{mm}\) and \(\sigma_y=2\;\mathrm{mm}\), and a rectangular region with half-widths \(a,b\), the containment for a centroid at \((x_0,y_0)\) relative to the rectangle centre is

\\[
C(a,b;x_0,y_0)=
\\left[
\\Phi\\!\\left(\\frac{a-x_0}{\\sigma_x}\\right)
-
\\Phi\\!\\left(\\frac{-a-x_0}{\\sigma_x}\\right)
\\right]
\\left[
\\Phi\\!\\left(\\frac{b-y_0}{\\sigma_y}\\right)
-
\\Phi\\!\\left(\\frac{-b-y_0}{\\sigma_y}\\right)
\\right],
\\]

where \(\\Phi\) is the standard normal cumulative distribution function. The analysis-window half-widths remain 8 mm and 4 mm; the tracker half-widths remain 10 mm and 5 mm.

| Offset magnitude | Analysis: x only | Analysis: y only | Analysis: x and y | Tracker: x only | Tracker: y only | Tracker: x and y |
|---:|---:|---:|---:|---:|---:|---:|
| 0 mm | 91.11% | 91.11% | 91.11% | 97.53% | 97.53% | 97.53% |
| 0.5 mm | 90.95% | 90.46% | 90.30% | 97.46% | 97.26% | 97.19% |
| 1.0 mm | 90.46% | 88.48% | 87.85% | 97.26% | 96.38% | 96.11% |
| 1.5 mm | 89.64% | 85.08% | 83.71% | 96.90% | 94.75% | 94.13% |
| 2.0 mm | 88.48% | 80.18% | 77.87% | 96.38% | 92.14% | 91.05% |

“X only” means \((x_0,y_0)=(d,0)\); “Y only” means \((0,d)\); “X and Y” means \((d,d)\). The table reports ideal geometric containment only. For example, a simultaneous 1 mm centroid offset in both axes changes the analysis-window estimate from 91.11% to 87.85%, while the full tracker-area estimate changes from 97.53% to 96.11%. At a 2 mm simultaneous offset, the corresponding values are 77.87% and 91.05%.

The larger effect of a given numerical offset in y follows from the narrower assumed y-beam width (2 mm rather than 4 mm); it is not evidence that the actual facility beam is misaligned in that direction.

**Interpretation limits:** all offsets in this table are illustrative scenarios, not measured ELSA alignment errors, beam-centroid bounds, or acceptance tolerances. The calculation keeps the same separable Gaussian widths and rectangular boundaries as section 6. It does not include beam-profile tails or non-Gaussian structure, divergence, sample scattering, telescope-plane misalignment, sensor inefficiency, dead regions, rolling-shutter association or track-reconstruction losses. If the actual measured beam profile differs from the assumed Gaussian, the containment must be recomputed from that profile rather than using this table.

To close the alignment blocker, request (i) the measured beam centroid and transverse profile at the sample, including stability over a spill/run; (ii) the coordinate registration and positioning tolerance between the sample, beam and telescope; and (iii) confirmation that the simulation's x/y axes correspond to the facility's 20 mm and 10 mm active-area dimensions. A track-based empty-reference profile can provide a cross-check, but it does not replace facility alignment information.

No Geant4 parameters, simulated events or experimental claims were changed by this analytic sensitivity calculation.
