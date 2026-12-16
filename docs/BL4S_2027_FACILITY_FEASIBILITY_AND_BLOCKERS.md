# BL4S 2027 facility feasibility and hard blockers

**Last checked:** 15 December 2026  
**Status:** planning/eligibility audit, not a student proposal and not a facility approval.

This document is a technical decision log. It must not be copied into the
student-authored proposal as ready-made text. The team must understand the
experiment and write its own submission.

## 1. Current concept and evidence boundary

The working concept is to compare the hit-derived transverse response of
printed network and sheet TPMS coupons using a multi-plane tracker. The
GyroidMCS library has two distinct evidence paths:

- **CAD path screening:** finite STL topology, straight-ray intersections,
  material-path/chord statistics and geometry comparisons.
- **Hit-only detector analysis:** six-plane straight-line reconstruction,
  target-minus-empty covariance maps, run pairing and seed-level uncertainty.

The Geant4 benchmark now transports electrons through the STL material and
uses an idealized six-plane hit model, but it is not a facility-calibrated
detector simulation. GyroidMCS CAD path lengths and Geant4 target path
diagnostics are not measured chord counts, genus, Betti numbers or detector
features. The telescope measures positions; reconstructed incoming/outgoing
directions yield projected scattering angles. Do not claim the detector
directly measures CAD topology.

The four-class independent Stage-B check failed (10/12 overall; sheet-4
recall 1/3). The sealed final-test seed groups remain untouched, and Stage-C
fresh validation has not been run. The present evidence therefore does not
support a four-class classifier claim. The team must choose a simpler,
defensible observable or strengthen the independent validation before making
a discrimination claim.

## 2. Facility assignment means the beamline cannot be assumed

For the 2027 competition, the organizers allocate selected teams to one of
the available facilities; teams do not choose a site as part of the initial
proposal. The technical design must therefore be parameterized and must not
assume that every selected team receives the same beam energy, detector or
readout.

| Facility candidate | Published 2027 beam/detector information | Consequence for the current design | Open blocker |
|---|---|---|---|
| **ELSA, Bonn** | Electron beam 0.8–3.2 GeV. **Preferred secondary-user mode:** energy fixed at 2.9 or 3.2 GeV; extraction rate 1 Hz–100 kHz; spill duration 4–8 s (depends on the primary experiment). **Exclusive detector-test-beam mode:** energy user-selectable from 0.8–3.2 GeV; extraction rate 1 Hz–625 MHz; the broader ELSA feasibility prompt gives 3–60 s spills with a 2 s pause. These are distinct operating modes and their limits must not be combined. ANEMONE: six Mimosa26 planes, 18.4 μm pitch, few-μm tracking, 115 μs rolling-shutter readout, 2 × 1 cm² active area. An ATLAS FE-I4 time-reference plane (50 × 250 μm pixels, 25 ns timestamps, 2 × 2 cm²) and AIDA/EUDET TLU are listed. At 3.2 GeV, the prompt lists relative energy spread below 0.8%; the width convention is not specified. | **Best current fit, conditionally:** the existing 3.2 GeV/c simulation matches one of the preferred secondary-user energies, but facility confirmation is still needed for simultaneous beam profile/divergence settings, the actual momentum distribution, sustainable accepted six-plane track rate, and timing/trigger association. The 16 × 8 mm² analysis window fits within the 20 × 10 mm² telescope active area; the full 16 × 16 mm coupon footprint does not fit inside the 10 mm vertical sensor dimension. Existing simulation assumes monoenergetic primaries and idealized plane z positions/sensor material. | Confirm which operating mode BL4S would actually provide, whether the desired beam settings can coexist in that mode, actual momentum distribution, usable track rate after shutter/trigger association, time-reference-plane/TLU integration, active-area registration and sample mount/alignment. Do not assume exclusive-mode 625 MHz extraction or 3–60 s spills are available in the preferred secondary-user configuration. |
| **DESY** | Pure electron or positron beam, 1–6 GeV/c; typical momentum spread around 0.15 GeV/c. The beam is usually one particle at a time in an 80 ms cycle; the guide's example 6 GeV testbeam rates peak around 5.5–6 kHz near 2.5–3 GeV for some secondary targets and fall at higher momentum. Beam diameter is 2 cm at the experimental-area entrance and widens downstream. Experimental area about 5 × 10 m. The generic BL4S telescope description gives six silicon planes, few-μm resolution and a typical three-upstream/three-downstream arrangement, but site-specific telescope parameters still need confirmation. | Plausible high-energy alternative, but the 0.15 GeV/c momentum spread is material relative to a 3.2 GeV/c setting (about 4.7% if interpreted as a characteristic width). The current monoenergetic simulation cannot be treated as a DESY prediction. High-energy single-electron rate may limit the number of usable tracks. | Ask DESY/BL4S for the intended energy's actual momentum distribution and usable six-plane rate, telescope configuration, beam position/profile at target, trigger and sample-holder arrangement. Model momentum spread and energy-dependent scattering before claiming compatibility. |
| **CERN CLEAR** | Pure electron beam, 60–220 MeV/c. Pulses contain 1–150 bunches; a bunch may contain millions of electrons, making individual-electron studies effectively impossible in the high-charge bunch regime. The area is about 1 × 1 m; listed instruments include scintillators, lead-glass calorimeters, YAG/cameras and TimePix3. Older DWC detectors are not compatible with CLEAR. | Poor match to the present single-track, 3.2 GeV/c six-plane reconstruction. A CLEAR assignment would need a redesigned observable and a new low-energy, pulse-aware detector model; the existing material pilot cannot be rescaled by momentum alone. | Confirm which track-capable detector is actually offered for BL4S 2027 CLEAR, whether single-electron bunch operation and suitable timestamped tracking are possible, and sample station/trigger capabilities. |

The ELSA and CLEAR rows are candidate facility descriptions, not confirmation
that the team will be assigned there or that the proposed sample is accepted.

## 3. Eligibility and team blockers

- The 2027 team rules reviewed require at least five student members. The
  team roster and each member's eligibility must be checked before submission.
- The guide reviewed states that students under 16 on submission day need to
  participate anonymously or have parental consent for the relevant data
  processing.
- The facility visit rule reviewed requires a travelling student to have
  reached 16 by the September 2027 visit; the rule was stated as strict.
- Any team member who will still be under 16 during the September 2027 visit
  cannot travel under the age requirement reviewed. Do not place individual
  dates of birth in this public repository. An affected student should ask
  the organizers to confirm whether non-travelling team participation is
  allowed and what parental-consent requirements apply.

This is a hard logistics/eligibility issue, not something that can be fixed by
changing the scientific proposal. Do not misstate age or bypass consent
requirements.

## 4. Physical sample and detector feasibility blockers

The repository now contains a nominal AlSi10Mg Geant4 surrogate
(90.0 wt% Al, 9.7 wt% Si, 0.3 wt% Mg at 2.67 g/cm³) and an effective porous
alumina comparison model. A five-seed paired material simulation completed
successfully, but neither model is a supplier-certified material or a measured
coupon. There is no alloy batch certificate, quote, weighed coupon mass,
measured dimensions, holder design, or written facility safety approval. Do
not present nominal simulation inputs as verified sample properties.

Before claiming feasibility, obtain written answers to these questions:

1. **Beam:** What particle species and momentum/energy, momentum spread,
   transverse profile, divergence, intensity and stable operating modes will
   the team actually receive?
2. **Tracker:** What are the plane z positions, active areas, spatial
   resolutions, efficiencies, dead regions, trigger logic and data format?
   What is the maximum sustainable trigger/event rate with the relevant
   rolling-shutter/readout configuration?
3. **Sample station:** What are the permitted sample dimensions, mass,
   materials, holder/mounting geometry, positioning tolerances and safety
   review requirements?
4. **Run design:** Can target and empty-reference runs be alternated under
   the same beam/detector configuration? What exposure or live-time metadata
   will be recorded? How much beam time is realistically available?
5. **Data:** Which hit fields, timestamps, trigger identifiers and detector
   quality flags will be supplied? Can calibration and background data be
   taken?

Until these are answered, the simulation cannot honestly claim detector
acceptance or facility-level feasibility.

## 5. Model and analysis gates

The existing QALC/GyroidMCS package is a software research tool, not a
facility detector simulation. Before any physical discrimination claim:

- replace idealized tracker geometry and resolution with facility values;
- model the correct beam species, energy/momentum spread and transverse phase
  space (the current material pilot uses a monoenergetic 3.2 GeV/c primary);
- include the rolling-shutter and timestamp/trigger association effects if
  ELSA is assigned;
- add the material transport physics required for the proposed observable;
- include detector resolution, alignment, efficiency, dead areas and
  readout/trigger acceptance using calibration inputs, not guessed constants;
- preserve target/empty run pairing and independent seed groups;
- freeze one primary metric and its sign/units before inspecting labels;
- validate on new independent seed groups and retain the sealed final set;
- report failure cases and uncertainty, not only the best geometry or
  classifier score.

The current hit reconstruction uses ordinary least squares and has no robust
outlier rejection. The detector nuisance-model specification lists the
required future models and acceptance tests. These corrections must not be
invented without calibration inputs.

## 6. Student-authored submission boundary

The official competition guidance says the students must create their own
proposal. Therefore, repository documents generated during planning—including
the 961-word draft and master technical narrative—are internal review aids,
not submission-ready text. Students should write the final proposal in their
own words after they understand the design. External help can check physics,
math, feasibility, word count and clarity, but must not substitute for the
team's authorship.

The team must separately prepare the required short summary, video and any
outreach material, and confirm the exact portal requirements and deadline
before submission.

## 7. Decision gates and current disposition

| Gate | Current state | Required evidence to close |
|---|---|---|
| Team roster (minimum 5) | Unknown | Confirm roster and eligibility |
| Travel eligibility | Under-16 travellers are blocked under the guide reviewed; individual ages are not stored here | Written organizer confirmation for any non-travelling participation |
| Assigned facility | Unknown until organizers allocate | Official allocation |
| Beam parameter set | Incomplete | Facility beam specification |
| Tracker/readout model | Incomplete | Plane, resolution, efficiency, rate and data-format values |
| Physical coupon | Not finalized | Measured geometry/mass/material record and facility approval |
| Detector simulation | Not facility-matched | Validated transport + detector response model |
| Four-class classification | Not supported by Stage-B | New independent validation; do not reuse sealed test data |
| Student-authored proposal | Not complete | Team-written content and portal review |

**Current decision:** continue the library and facility-independent CAD/hit
analysis, but do not claim the proposed experiment is facility-ready. First
resolve the participation/visit-age question and obtain the assigned-site
technical data. If the team proceeds, keep the proposal centered on one
observable that can actually be measured with the assigned detector.

## 8. 15 December 2026: completed material and geometry-screen evidence

The nominal AlSi10Mg versus effective alumina campaign completed in
[Actions run 49468162946](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49468162946).
It ran Geant4 11.4.3 EM Option 4, 50 acquisitions (two material models, five
seed blocks, four specimens plus one empty reference), 12,000 generated
primaries per acquisition, and 101 Python regression tests. Every run yielded 10,863–10,980 reconstructed complete six-plane tracks
**after** the fixed 16 × 8 mm² incoming-intercept fiducial cut. A new
pre-window count records event IDs with hits on all six planes before that
cut; this is not a detector-efficiency measurement (events with no tracker
hits are absent from the CSV). An offline re-audit found 11,652–11,718 such
pre-window events across the 50 stored acquisitions. The five empty-reference
CSV banks are duplicated byte-for-byte across the two material-labelled
folders, so there are five unique empty-reference banks, not ten independent
ones. The detailed counts and definitions are in the material-pilot report.

Under the monoenergetic ELSA-style scenario, the sheet-minus-network
target-minus-empty W68 contrast was positive in both projections for both
nominal material models. The corrected five-block Student-t intervals for the
pitch and architecture×pitch contrasts include zero. The paired difference
between the two nominal material models is −0.01870 mrad in x
(95% interval [−0.03639, −0.00100]) and +0.00706 mrad in y
([−0.01787, +0.03199]). The narrow x-axis material-model difference is not
robust to the 3.24–6 μm hit-resolution stress tests, where its interval overlaps
zero. These are conditional simulation results, not physical or facility
validation. Full methods, corrected intervals, artifact digest and limitations
are in
[ALSi10Mg_MATERIAL_PILOT_RESULTS_2026-12-15.md](../GYROID_GEANT4_BENCHMARK_v2/reports/ALSi10Mg_MATERIAL_PILOT_RESULTS_2026-12-15.md)
and the
[tracker angular-resolution audit](../GYROID_GEANT4_BENCHMARK_v2/reports/TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md).

**MIMOSA26 resolution cross-check:** the EUDET-type telescope performance
study reports a mean MIMOSA26 intrinsic single-point resolution of
\(3.24\pm0.09\) μm, while its \(1.83\pm0.03\) μm track-pointing value
applies to a separate 5 GeV, 20 mm-spacing configuration. The paper identifies
ANEMONE as an EUDET-type replica. This makes 3.24 μm a defensible literature
reference for a per-plane noise scenario, not a confirmed ANEMONE calibration.
The ELSA prompt still requires facility confirmation of the actual sensor
threshold, point residuals, alignment and plane geometry. See the
[tracker angular-resolution audit](../GYROID_GEANT4_BENCHMARK_v2/reports/TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md)
and the
[EUDET telescope performance paper](https://doi.org/10.1140/epjti/s40485-016-0033-2).

The corrected machine-readable statistics and 3.24/4/5/6 μm
resolution sensitivity outputs were regenerated from the pinned raw-hit
artifact in [Actions run 49728358196](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49728358196)
(output artifact 16966293255). The separate analytic EUDET-type plane-spacing
screen and regression tests passed in
[Actions run 49728358209](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49728358209).
The post-merge workflow [49729757185](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49729757185)
now uploads the generated 12-case JSON as artifact 16967392958
(archive SHA-256 `08ff06fe1ef54ef71be8bce2ecd92c08980a364b56cee931a69f385246083372`).
Neither workflow changes the ELSA facility assumptions or runs new Geant4
transport.

The material-pilot workflow is now manual-only; do not re-trigger the
50-run campaign for ordinary code or documentation changes.

The corrected local-normal-thickness screen is in
[LOCAL_NORMAL_THICKNESS_AUDIT_2026-12-15.md](../GYROID_GEANT4_BENCHMARK_v2/reports/LOCAL_NORMAL_THICKNESS_AUDIT_2026-12-15.md).
It samples 5,000 triangle centroids per STL. The smallest sampled local
thicknesses are 0.115–0.202 mm, and 1.0–2.1% of valid samples fall below
0.3 mm. This is a supplier-review warning, not a process-specific pass/fail
result or proof of global minimum wall thickness.

**Tracker material-budget model gap:** the current Geant4 model includes six 50 μm silicon planes only (0.00320 \\(X_0\\) combined), with no Kapton or telescope support/jig material. A published EUDET-type MIMOSA26 reference uses 54 μm silicon plus 25 μm Kapton on each side and gives complete telescope budgets of 0.0048 \\(X_0\\) at 20 mm plane spacing and 0.0070 \\(X_0\\) at 150 mm. These are literature reference geometries, not confirmed ANEMONE values. The Jansen paper also separates the telescope plane budget \(\varepsilon_{M26}\) from the DUT/user-device budget \(\varepsilon_{DUT}\), which includes the DUT and associated material such as PCBs and cooling boxes. Thus these telescope totals exclude the gyroid specimen and holder; budget those separately from the actual sample/mount design. The material-budget comparison and missing-component caveats are in the [tracker angular-resolution audit](../GYROID_GEANT4_BENCHMARK_v2/reports/TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md), section 9. Request the actual plane-by-plane silicon, foil, support, cooling and board material map before facility-matched transport; do not replace it with one equivalent slab.

## 9. Beamline decision and parameter gaps

The current best-fit site is **ELSA**, because the existing model's 3.2 GeV/c
beam, Gaussian transverse profile, divergence inputs and six-plane telescope
are within the published ELSA operating envelope. However, the simulation
does not include the published <0.8% relative energy spread at 3.2 GeV or the
115 μs rolling-shutter/trigger association. Those must be incorporated or
shown negligible with a facility-supported configuration before final claims.

DESY remains a possible high-energy alternative, but its typical 0.15 GeV/c
momentum spread is a substantially larger fraction of 3.2 GeV/c. Its typical
single-electron beam rate also falls toward the high-energy end. It is not
valid to label the present monoenergetic pilot a DESY simulation.

CLEAR is presently a poor match to single-track MCS: the guide describes
multi-electron bunches and does not list the six-plane telescope used by the
current model. A CLEAR assignment would require a substantially different
track-capable setup and a new simulation/observable plan.

The 2027 Beams & Detectors guide is:
https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf
ELSA feasibility prompt:
https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf
CLEAR feasibility prompt:
https://beamlineforschools.cern/wp-content/uploads/2026/12/Feasibility_Prompt_CLEAR-CERN.pdf



**Updated readout-mode evidence (16 December 2026):** the nominal 8,680.6 MIMOSA26 frames/s is not an unconditional trigger/track ceiling. The 2019 EUDAQ2 paper distinguishes legacy EUDET-TLU/global-busy operation (about 4 kHz for high-time-resolution tracks) from AIDA-TLU/trigger-ID operation (generic result up to 115 kHz). ELSA-specific 2025 abstracts report AIDA-TLU trigger tests at 90 kHz and ANEMONE tests up to 100 kHz with a time-reference plane. These are trigger/system tests, not guarantees of usable complete six-plane BL4S tracks. Require confirmation of AIDA vs EUDET mode, firmware/software/event builder, time-reference plane participation, timestamp association, and measured complete-six-plane track rate in the actual spill. The EUDAQ2 paper also states that trigger and shutter are uncorrelated, the telescope reads double sensor frames, and telescope busy time ranges from 115.2 to 230.4 μs depending on shutter phase. The Poisson screen now reports both occupancy bounds; its 230.4 μs value is the conservative maximum window, not every event's duration. The Poisson occupancy calculator and mode distinction are in [ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md](ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md), section 8. The questions, commissioning-data requirements and rate acceptance definitions are consolidated in [ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md](ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md). The executable screen is `GYROID_GEANT4_BENCHMARK_v2/analysis/calculate_elsa_readout_mode_sensitivity.py`, with regression tests in `GYROID_GEANT4_BENCHMARK_v2/tests/test_elsa_readout_mode_sensitivity.py`.

## 10. 15 December 2026: ELSA momentum-width and rolling-shutter rate audit

A separate arithmetic note was added at
[ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md](ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md).

Two interpretations are now explicitly constrained:

- The ELSA 2027 feasibility prompt quotes an energy spread **below 0.8% at 3.2 GeV**, but does not define the width as Gaussian RMS or FWHM. The earlier 0.0256 GeV/c Gaussian standard-deviation run is therefore a sensitivity-test scenario, not a verified ELSA beam distribution.
- The ELSA documents distinguish operating modes: the preferred secondary-user mode uses 4–8 s spills, while the broader 3–60 s spill range with a 2 s pause belongs to the general/exclusive test-beam envelope. Do not mix these values.
- The prompt's 100 kHz rate is a recommended upper limit on beam extraction, not a validated clean six-plane track rate. ANEMONE's six Mimosa26 planes have a 115 μs rolling shutter, and the role/association logic of the 25 ns ATLAS FE-I4 time-reference plane is not specified in the public prompt.

The new note calculates an illustrative Poisson probability of two or more arrivals during 115 μs (at 100 kHz, 99.987% under that simplified model). This is **not** a measured sensor pile-up probability or a recommended operating rate: rolling readout, spatial track separation, trigger association, spill structure and timing-plane use must be modelled with ELSA. No rate or momentum-spread assumption has been changed in the simulation.

**Required before facility matching:** obtain the measured momentum distribution and width convention at the target, plus the sustainable rate of correctly associated complete six-plane tracks and the telescope/time-reference/TLU association details.


## 11. ELSA beam-aperture and six-plane acceptance correction (15 December 2026)

The earlier 91.11% analysis-window / 97.53% single-rectangle screen has been superseded after checking the actual material-pilot beam-generator settings. Primaries start at z = −100 mm with source-position widths σₓ = 4 mm and σᵧ = 2 mm, plus angular RMS values 0.5 mrad (x) and 0.2 mrad (y). Propagating these independent inputs to the sample centre gives σₓ(0) = 4.00031 mm and σᵧ(0) = 2.00010 mm. The ideal centred 16 × 8 mm² incoming-track analysis-window containment is **91.10%**.

For a straight, unscattered empty beam, requiring a particle to pass through the active 20 × 10 mm² rectangle on **all six** simulated tracker planes gives **97.48%** geometric containment. This is distinct from a one-plane aperture fraction. A simultaneous illustrative 1 mm centroid offset in both axes changes the analysis-window and six-plane empty-beam estimates to 87.85% and 96.04%, respectively. These offsets are scenarios, not measured alignment tolerances.

A separate 10,000-ray NumPy geometric screen using the same model reported 9,751 six-plane accepted rays (97.51%), consistent with the analytic result within Monte Carlo sampling uncertainty. Neither result is a detector-efficiency measurement or a target-run acceptance estimate: sample scattering changes the downstream trajectories, and sensor efficiency, dead regions, smearing, readout association and reconstruction losses are not represented. Use the target-specific complete-six-plane Geant4 event counts as conditional simulation results; facility beam profile/centroid, telescope registration and readout remain unconfirmed.

The assumptions, derivation and offset table are in [ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md](ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md), sections 6–7. No Geant4 inputs or outputs changed.

## 12. MIMOSA26 telescope-spacing model sensitivity (16 December 2026)

The Geant4 baseline assumes 25 mm adjacent-plane spacing within each
three-plane arm and a 50 mm gap between the innermost planes. An analytic
readout-only sensitivity calculation varying intra-arm spacing from 20 to
150 mm, while holding that 50 mm gap fixed, shows the independent point-error
contribution to the upstream/downstream slope-difference RMS falls from
0.162 mrad to 0.0216 mrad at a 3.24 μm point-resolution reference. This is
not total track resolution: plane material scattering, DUT distance, pointing
covariance and alignment are excluded. The EUDET-type telescope paper reports
a generic 20–150 mm mechanical spacing range, but that does not confirm the
currently installed ANEMONE layout. It also reports a larger total telescope
material budget at wider spacing, so the readout-only trend cannot select an
optimal configuration. Ask ELSA for the six actual z coordinates, gap to the
DUT/sample, sensor material stack and measured pointing covariance before
facility-matching the model.

The formula, assumptions and spacing table are in the
[tracker angular-resolution audit](../GYROID_GEANT4_BENCHMARK_v2/reports/TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md),
section 6. No Geant4 parameters or results changed.

**Canonical tracker/material-budget outputs (16 December 2026):** the post-merge MIMOSA26 material-budget workflow [49731917952](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917952) passed and published artifact 16968536907 (archive SHA-256 `62e6e8353a74968555fbdcc0be995d345d15f4383dd51c6d2ca9e1c1145714c4`; contained JSON SHA-256 `34109a738366bfcd553a0c4a3efb022bfb37aa6741cba3573aed7aa04e4d9983`). The post-merge corrected material-pilot outputs are artifact 16968024868 from [run 49731917944](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917944), archive SHA-256 `1724d65cdfc38aa5d68cb8fd111f451bb5a32905911366fed7bab3c10698cbbb`. These remain literature-based/readout-only models, not confirmed ANEMONE settings or physical measurements.

**Canonical readout occupancy output (16 December 2026):** post-merge workflow [49735196077](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49735196077) passed the seven readout-mode tests and uploaded artifact 16969069849 (archive SHA-256 `75e80edc98750ec563d620463fbe6774a7bb195f3f94cd48d3421d60c5314396`; contained JSON SHA-256 `4d5f07a5490410d6595c4b49702b7541c6bde2f17ac482905f5299f4aefb178c`). The output keeps legacy EUDET-TLU/global-busy and AIDA trigger-ID evidence separate; it does not state a guaranteed BL4S usable track rate.

**Canonical double-frame occupancy output (16 December 2026):** the post-merge readout-mode workflow [49737433953](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49737433953) passed eight tests and uploaded artifact 16971330757 (archive SHA-256 `b729b771a9bc87b1c233792fe1c780619ec15c49493c1a9e8800147470c564ae`; contained JSON SHA-256 `ae22818d119333e4e4774097d1882d6078bebbf2c13c7f2c2e0f34c63d76032c`). It reports both 115.2 μs and 230.4 μs busy-window occupancy bounds; the latter is a conservative maximum window, not the duration of every event.
## 13. Normalized ELSA commissioning-data audit tool (16 December 2026)

The repository now includes a standard-library audit tool at
`GYROID_GEANT4_BENCHMARK_v2/analysis/audit_elsa_commissioning_data.py`.
It validates three normalized CSV exports: trigger IDs/timestamps,
time-reference hit IDs/trigger IDs/timestamps, and reconstructed tracks
(track ID, trigger ID, contributing plane count, association state and
incoming-intercept coordinates). Its report includes input SHA-256 hashes,
duplicate/orphan/missing-reference diagnostics, ambiguous and incomplete
tracks, complete associated six-plane counts, and the analysis-usable count
inside the inclusive 16 × 8 mm² intercept window. An optional
`--acquisition-seconds` denominator yields rates per wall-clock DAQ
acquisition second, including internal busy periods.

The schema, command and limitations are documented in
[ELSA_COMMISSIONING_DATA_AUDITOR_SCHEMA_2026-12-16.md](ELSA_COMMISSIONING_DATA_AUDITOR_SCHEMA_2026-12-16.md).
The tool does not parse raw ANEMONE/AIDA-TLU/EUDAQ2 files, independently
validate upstream synchronization or perform track reconstruction.

Main-branch workflow
[49750229443](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49750229443)
passed eleven regression tests and the synthetic CLI smoke test. Artifact
16975078977 is synthetic only (archive SHA-256
`784132a1755b4350616dcd22804151a6bc3a3bcb4bd2bcec1dec0a7c3026f98c`;
contained JSON SHA-256
`2e18e61d655262a9420b27a3ccb021489609b3acb0bbeb7fdcb5288029b277ab`).
No actual ELSA commissioning export has been audited. Use the
[DAQ configuration checklist](ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md)
to request the actual assigned hardware/software configuration and empty-beam
commissioning records before using this tool on facility data.
