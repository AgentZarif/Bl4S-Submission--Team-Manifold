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

## 8. Mode-aware rolling-shutter and trigger association

The 115.2 μs MIMOSA26 rolling-shutter period corresponds to a nominal frame cadence of about 8,680.6 frames/s. **That is not an unconditional trigger-rate ceiling.** The trigger/readout operating mode changes how multiple trigger IDs are associated with tracks recorded in a rolling-shutter frame.

The published EUDET-type literature distinguishes two relevant cases:

- **Legacy EUDET-TLU/global-busy mode:** the 2019 EUDAQ2 paper reports a maximum rate of about 4 kHz for tracks with high time resolution in the conventional global-busy configuration. A slow connected device can hold the trigger busy while readout completes.
- **AIDA-TLU/trigger-ID mode:** the same paper describes per-device busy handling and trigger-ID synchronization, allowing multiple triggers to be associated with potential multiple tracks inside MIMOSA26 frames. It reports up to 115 kHz in that generic EUDET-type setup, limited by trigger-ID readout.

There is also **ELSA-specific 2025 evidence**. A BTTB13 workshop contribution reports AIDA-TLU trigger-rate studies up to 90 kHz at the ELSA accelerator. A University of Bonn DPG abstract describes ANEMONE with an added time-reference plane, AIDA-TLU synchronization and tests up to 100 kHz. The BL4S 2027 ELSA prompt separately lists an ATLAS FE-I4 time-reference plane with 25 ns timestamping and availability of either AIDA-TLU or the older EUDET-TLU. These sources support the existence of a high-rate AIDA/time-reference route at ELSA, but they do **not** guarantee the same firmware, event builder, time-reference plane, or accepted complete-six-plane track rate for a future BL4S run.

### Poisson occupancy screen

The EUDAQ2 paper adds an important detail to the simple 115.2 μs frame-cadence picture. The MIMOSA26 rolling shutter and external trigger are not synchronized. The telescope FPGA reads trigger-based **double sensor frames**, and because the next frame also has to be read out, the telescope busy interval can range from 115.2 to 230.4 μs depending on the shutter phase. A telescope event can therefore integrate all particle hits in this double-frame interval, increasing potential track multiplicity.

For a homogeneous Poisson trigger stream with rate \(R\), the expected number of trigger times in a window \(T\) is

\[
\mu(R,T)=RT,\qquad
P(N\geq2\mid R,T)=1-e^{-\mu}(1+\mu).
\]

We report both ends of the literature busy-time range: \(T_{\min}=115.2\;\mu\mathrm{s}\) and the conservative \(T_{\max}=230.4\;\mu\mathrm{s}\). The 230.4 μs case is an upper-window occupancy bound, not the duration of every event. For the actual configuration, shutter phase and trigger timestamps determine the relevant interval.

The last column gives the Poisson probability that the next trigger arrives within one nominal 25 ns time-reference tick after a trigger,

\[
P(\Delta t<25\;\mathrm{ns})=1-e^{-R(25\;\mathrm{ns})}.
\]

| Mode / rate reference | Rate (Hz) | Mean triggers, 115.2 μs | \(P(N\geq2)\), 115.2 μs | Mean triggers, 230.4 μs max | \(P(N\geq2)\), 230.4 μs max | Next trigger <25 ns |
|---|---:|---:|---:|---:|---:|---:|
| Legacy EUDET high-time-resolution reference | 4,000 | 0.4608 | 7.86% | 0.9216 | 23.54% | 0.0100% |
| MIMOSA26 frame-cadence equivalent | 8,680.6 | 1.0000 | 26.42% | 2.0000 | 59.40% | 0.0217% |
| ELSA AIDA-TLU 2025 trigger study | 90,000 | 10.3680 | 99.9643% | 20.7360 | 99.9999979% | 0.2247% |
| ANEMONE/AIDA-TLU 2025 test reference | 100,000 | 11.5200 | 99.9876% | 23.0400 | 99.9999998% | 0.2497% |
| Generic EUDAQ2 AIDA-mode reference | 115,000 | 13.2480 | 99.9975% | 26.4960 | 99.99999999% | 0.2871% |

The large multi-trigger occupancy at 90–115 kHz explains why the operating mode and event builder matter. It does **not** imply that AIDA mode fails: AIDA provides individual busy handling, while trigger IDs/time-reference information can be used to associate multiple triggers with potential tracks in the MIMOSA26 double frame. Conversely, an ELSA test at 90–100 kHz does not prove that 90–100 kHz of unique, complete six-plane tracks will be available for this BL4S configuration.

The legacy EUDET-TLU/global-busy system is a different case. The paper reports about 4 kHz as the maximum for tracks with high time resolution in that mode, because a slow device can hold the trigger busy. AIDA-TLU mode can allow a faster device such as FE-I4 to receive several triggers while MIMOSA26 is still reading out. Do not apply the AIDA occupancy interpretation to an EUDET-TLU run, or assume the historical generic 115 kHz result is the current ELSA BL4S throughput.

The calculation is reproducible with

\`python GYROID_GEANT4_BENCHMARK_v2/analysis/calculate_elsa_readout_mode_sensitivity.py --output /tmp/elsa_readout_mode_sensitivity.json\`

and its tests with

\`python -m unittest discover -s GYROID_GEANT4_BENCHMARK_v2/tests -p "test_elsa_readout_mode_sensitivity.py" -v\`.

This is a Poisson timing screen only. ELSA extraction may be structured or pulsed; the model does not simulate shutter phase, FPGA buffers, TLU handshake, event building, cluster matching, double-frame hit association, or track reconstruction. It also treats the named rate as an input trigger stream and does not model how busy/veto logic changes the accepted trigger process.

### Facility questions that now close the rate blocker

A complete operator-facing question list and commissioning evidence checklist is maintained in [ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md](ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md). Use that checklist when asking ELSA to confirm the assigned BL4S configuration and usable-track rate.

Request an explicit answer to all of the following for the configuration made available to BL4S:

1. Will the telescope operate in legacy EUDET-TLU/global-busy mode or AIDA-TLU/trigger-ID mode? Which EUDAQ/software and firmware versions and event-building path will be used?
2. Will the FE-I4/ITkPix time-reference plane be installed and included in the same trigger/event stream? What timestamp and synchronization granularity are delivered to the reconstructed track?
3. Is the 90–100 kHz ELSA AIDA-TLU test configuration the same setup planned for BL4S, and is it sustained during the preferred secondary-user spill?
4. What measured rate of **unique, complete six-plane tracks after event association and reconstruction** is sustainable, rather than only the beam extraction or TLU trigger rate? Please provide spill-level rate stability and any busy/dead-time fraction.
5. Can the team obtain the MIMOSA26 raw frame/trigger-ID data and time-reference hits needed to validate multi-track association in an empty-beam commissioning sample?

**Updated disposition:** do not impose 8.68 kHz as a hard track-rate limit merely because it is the MIMOSA26 frame cadence. Prefer an AIDA-TLU plus time-reference configuration if ELSA confirms it is available and the association chain is validated. Continue to treat usable complete-six-plane track rate as an open facility confirmation until measured in the actual assigned configuration.

**Sources:** Baesso et al., “EUDAQ2—A flexible data acquisition software framework for common test beams,” *JINST* 14 (2019) P10033, [doi:10.1088/1748-0221/14/10/P10033](https://doi.org/10.1088/1748-0221/14/10/P10033); Partzsch et al., BTTB13 (19 May 2025), [AIDA-2020 TLU high-rate test contribution](https://indico.cern.ch/event/1469148/contributions/6459243/); Partzsch et al., DPG Spring Meeting 2025, [ANEMONE/AIDA-TLU ELSA test abstract](https://www.dpg-verhandlungen.de/year/2025/conference/goettingen/part/t/session/55/contribution/5?lang=en); [BL4S 2027 ELSA feasibility prompt](https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf).

## 9. Canonical readout-mode occupancy output (16 December 2026)

The mode-aware calculator and seven regression tests were merged to `main` in commit `e33893551b292365cdba2451405859c114bc6282`. The post-merge workflow [49735196077](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49735196077) passed all tests, generated the five-scenario JSON and uploaded artifact **16969069849**.

- Archive SHA-256: `75e80edc98750ec563d620463fbe6774a7bb195f3f94cd48d3421d60c5314396`.
- Contained `elsa_readout_mode_sensitivity.json` SHA-256: `4d5f07a5490410d6595c4b49702b7541c6bde2f17ac482905f5299f4aefb178c`.

The output preserves the five distinct references: 4 kHz legacy EUDET-TLU/global-busy, 8,680.6 Hz frame-cadence equivalent, 90 kHz ELSA AIDA-TLU study, 100 kHz ANEMONE/AIDA-TLU test, and 115 kHz generic EUDAQ2 AIDA-mode reference. These rates are not interchangeable. The 100 kHz row gives mean occupancy 11.52 trigger times per nominal shutter period and Poisson (P(N\geq2)=0.99987568); this is not a failure probability in AIDA mode, and it does not establish the usable six-plane reconstructed-track rate.

The same post-merge commit passed [material-pilot workflow 49735196087](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49735196087) and [Stage-C workflow 49735196045](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49735196045). The Stage-C result is still a training-only replay, not independent classifier validation.

## 10. Canonical double-frame occupancy output (16 December 2026)

The double-frame busy-window extension was merged to `main` in commit `ae70b5411d99e155900ba066df8972a68f7a1228`. The post-merge workflow [49737433953](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49737433953) passed all eight readout-mode regression tests, generated the five-scenario JSON, and uploaded artifact **16971330757**.

- Archive SHA-256: `b729b771a9bc87b1c233792fe1c780619ec15c49493c1a9e8800147470c564ae`.
- Contained `elsa_readout_mode_sensitivity.json` SHA-256: `ae22818d119333e4e4774097d1882d6078bebbf2c13c7f2c2e0f34c63d76032c`.
- At 100 kHz, the JSON gives mean Poisson occupancy 11.52 trigger times in 115.2 μs and 23.04 in the 230.4 μs conservative double-frame window. The corresponding (P(N\geq2)) values are 0.9998756826 and 0.99999999763. These are occupancy screens, not event-failure probabilities or accepted-track rates.

The same main commit passed [Stage-C workflow 49737434024](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49737434024) and [material-pilot workflow 49737434028](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49737434028). Stage-C remains a training-only replay, not independent classifier validation.
