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

The material-pilot Geant4 generator launches primaries at \(z=-100\;\mathrm{mm}\). Its ELSA-Gaussian scenario samples independent transverse source coordinates with \(\sigma_{x,s}=4\;\mathrm{mm}\), \(\sigma_{y,s}=2\;\mathrm{mm}\), and independent angular slopes with RMS values \(\sigma_{\theta x}=0.5\;\mathrm{mrad}\), \(\sigma_{\theta y}=0.2\;\mathrm{mrad}\). These are simulation inputs, not measured ELSA beam parameters. The sample centre is at \(z=0\).

For independent Gaussian source position and slope, the marginal beam widths at the sample centre are therefore

\[
\sigma_x(0)=\sqrt{4^2+(100\times0.5\times10^{-3})^2}
=4.00031\;\mathrm{mm},
\qquad
\sigma_y(0)=\sqrt{2^2+(100\times0.2\times10^{-3})^2}
=2.00010\;\mathrm{mm}.
\]

The fixed-window hit-only analysis retains incoming-track intercepts satisfying \(|x_0|\leq8\;\mathrm{mm}\) and \(|y_0|\leq4\;\mathrm{mm}\). For a centred separable Gaussian, the ideal geometric containment in a rectangle with half-widths \(a,b\) is

\[
P=\operatorname{erf}\!\left(\frac{a}{\sqrt{2}\sigma_x(0)}\right)
  \operatorname{erf}\!\left(\frac{b}{\sqrt{2}\sigma_y(0)}\right).
\]

| Rectangle | X containment | Y containment | Combined ideal containment |
|---|---:|---:|---:|
| 16 × 8 mm² analysis window at \(z=0\) | 95.45% | 95.45% | **91.10%** |

The ELSA-scenario tracker planes have 20 × 10 mm² active area each. Section 7 calculates the complete six-plane geometric containment for a straight, empty-beam trajectory using the actual simulated plane positions and divergence.

**Interpretation limits:** these are analytic geometric fractions under the stated Gaussian model, not measured tracking efficiency or a complete target-run acceptance. The calculation excludes non-Gaussian beam structure, sensor inefficiency, dead regions, hit smearing, trigger/readout effects, and sample-induced scattering. The beam centroid/profile and coordinate registration at the facility remain unconfirmed.

The relevant implementation is in [PrimaryGeneratorAction.cc](../GYROID_GEANT4_BENCHMARK_v2/src/PrimaryGeneratorAction.cc), [main.cc](../GYROID_GEANT4_BENCHMARK_v2/src/main.cc), and the fixed-window definitions in [evaluate_stageB_fixed_window.py](../GYROID_GEANT4_BENCHMARK_v2/reports/evaluate_stageB_fixed_window.py). No Geant4 parameters were changed.

## 7. Beam-centroid offset sensitivity and six-plane empty-beam aperture

The centred-beam assumption is not yet confirmed by ELSA. The following scenarios quantify sensitivity to offsets of the beam centroid from the analysis-window and tracker coordinate centres. They are illustrative values, not measured facility alignment errors or tolerances.

For the analysis window, the calculation uses the propagated sample-centre widths from section 6. For the six-plane result, the empty-beam model uses source-position widths \(4\;\mathrm{mm}\) and \(2\;\mathrm{mm}\), angular RMS values \(0.5\) and \(0.2\;\mathrm{mrad}\), and the six simulated tracker planes at \(z=(-75,-50,-25,25,50,75)\;\mathrm{mm}\). The active rectangle on each ELSA-scenario plane is 20 × 10 mm² (half-widths 10 mm and 5 mm).

| Offset magnitude | Analysis: x only | Analysis: y only | Analysis: x and y | Six-plane empty beam: x only | Six-plane empty beam: y only | Six-plane empty beam: x and y |
|---:|---:|---:|---:|---:|---:|---:|
| 0 mm | 91.10% | 91.10% | 91.10% | 97.48% | 97.48% | 97.48% |
| 0.5 mm | 90.94% | 90.46% | 90.30% | 97.41% | 97.20% | 97.14% |
| 1.0 mm | 90.46% | 88.48% | 87.85% | 97.20% | 96.32% | 96.04% |
| 1.5 mm | 89.64% | 85.08% | 83.71% | 96.84% | 94.67% | 94.04% |
| 2.0 mm | 88.48% | 80.17% | 77.86% | 96.31% | 92.03% | 90.93% |

“X only” means \((d_x,d_y)=(d,0)\); “Y only” means \((0,d)\); “X and Y” means \((d,d)\). The analysis-window result is the probability that the incoming-track intercept at \(z=0\) lies inside the 16 × 8 mm² window. The six-plane result is the probability that an unscattered straight track lands inside the 20 × 10 mm² active rectangle on **all six** planes.

For the six-plane calculation, a straight trajectory is \(X(z)=X_s+(z+100)\theta_x\) (and analogously for \(Y\)). Since it is linear in \(z\) before any interaction, requiring all six discrete plane positions to lie inside the rectangular active area is equivalent to requiring the first and last plane positions to lie inside it. For one coordinate with source-position RMS \(\sigma_s\), slope RMS \(\sigma_\theta\), active half-width \(A\), and centroid offset \(d\), the resulting probability is

\[
\begin{aligned}
P_{\mathrm{axis}}(d)=\int_0^\infty \phi(u)\Bigg\{
&\left[
\Phi\!\left(\frac{A-d-175\sigma_\theta u}{\sigma_s}\right)
-\Phi\!\left(\frac{-A-d-25\sigma_\theta u}{\sigma_s}\right)
\right]_+\\
+&\left[
\Phi\!\left(\frac{A-d+25\sigma_\theta u}{\sigma_s}\right)
-\Phi\!\left(\frac{-A-d+175\sigma_\theta u}{\sigma_s}\right)
\right]_+
\Bigg\}\,du,
\]

where \(\phi\) and \(\Phi\) are the standard normal density and cumulative distribution functions, distances are in millimetres, and \([q]_+=\max(0,q)\) enforces zero probability whenever the two endpoint acceptance intervals do not overlap. The combined six-plane probability is \(P_x(d_x)P_y(d_y)\), because the model treats the two transverse coordinates and slopes as independent. At zero offset, the calculated axis probabilities are 98.7307% in x and 98.7364% in y, giving **97.4832%** for all six planes.

**Independent geometric cross-check:** the earlier 10,000-ray NumPy calculation in [GEOMETRY_MATERIAL_BUDGET_RESULTS_2026-12-07.md](../GYROID_GEANT4_BENCHMARK_v2/reports/GEOMETRY_MATERIAL_BUDGET_RESULTS_2026-12-07.md) accepted 9,751 unscattered rays through all six assumed planes (97.51%). It uses the same source widths, angular RMS values, plane coordinates and active-area cuts, but a separate NumPy random generator rather than Geant4's random stream. The analytic 97.4832% result differs by 0.03 percentage points, far below the approximate 0.16-percentage-point binomial standard error of the 10,000-ray estimate. This is an implementation consistency check, not independent facility validation.


A simultaneous 1 mm offset in both axes lowers the ideal analysis-window containment from 91.10% to 87.85%, and the empty-beam six-plane geometric containment from 97.48% to 96.04%. The stronger y sensitivity follows from the narrower assumed y distribution; it is not evidence of an actual y misalignment.

**Critical target-run limitation:** the six-plane integral above is for a straight, unscattered empty-beam trajectory. A specimen changes the outgoing direction, so the downstream plane-hit coordinates can move differently; the table must not be used as target-run acceptance. For target runs, use the complete-six-plane hit counts from the corresponding Geant4 event outputs as a conditional simulation result, and ultimately measured facility data. The calculation also excludes detector inefficiency, dead regions, hit smearing, readout association, and reconstruction losses.

To close the alignment blocker, request (i) the measured beam centroid and transverse profile at the sample, including stability over a spill/run; (ii) the coordinate registration and positioning tolerance between sample, beam and telescope; and (iii) confirmation that the simulation's x/y axes correspond to the facility's 20 mm and 10 mm active-area dimensions.

No Geant4 parameters, simulated events, or experimental claims were changed by this analytic correction.

**Reproduction:** from the repository root, run
`python GYROID_GEANT4_BENCHMARK_v2/analysis/calculate_elsa_beam_acceptance.py --output /tmp/elsa_beam_acceptance.json`.
The report includes the centred reference values and all three offset cases (x-only, y-only and simultaneous) for offsets 0, 0.5, 1, 1.5 and 2 mm. Run the regression suite with
`python -m unittest discover -s GYROID_GEANT4_BENCHMARK_v2/tests -p "test_elsa_beam_acceptance.py" -v`.
The calculation uses the repository's SciPy runtime dependency and does not run Geant4.
