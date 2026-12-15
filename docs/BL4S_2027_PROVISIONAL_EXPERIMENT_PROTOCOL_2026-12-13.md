# BL4S gyroid experiment — provisional measurement protocol and run budget

**Date:** 13 December 2026  
**Status:** internal design proposal for team/facility review; not a facility-approved configuration and not proposal prose.

## 1. Experimental question and factors

Treat the four coupons as a 2 × 2 design:

| Factor | Level 1 | Level 2 |
|---|---|---|
| Architecture | Network gyroid | Sheet gyroid |
| Nominal pitch | 4 mm | 8 mm |

The candidate primary contrast is the network-labelled versus sheet-labelled specimen response; pitch is secondary and the interaction exploratory. **This is not yet an isolated causal architecture effect:** the four supplied CAD meshes have systematically different solid fractions, including a sheet/network difference and a sheet-specific pitch imbalance. Repeated beam runs do not remove this design-level confounding.

This is a study of the four actual printed coupons. If only one coupon exists per design, repeated beam runs quantify measurement repeatability, not coupon-to-coupon manufacturing variability. Do not generalize to all network or sheet gyroids. Unless the CAD and physical material budgets are rematched, interpret the factor contrasts as differences among these four specified specimens, not pure topology effects.

## 2. Beam and detector baseline

**Preferred baseline:** normal-incidence electron beam near 3.2 GeV/c with a six-plane silicon telescope, three planes upstream and three downstream.

- ELSA is the closest match to the existing simulation because its published 0.8–3.2 GeV beam and six-plane ANEMONE details align with the pilot model.
- DESY is also plausible: the main BL4S 2027 guide lists 1–6 GeV/c electrons/positrons and beam-telescope availability.
- CLEAR is not a drop-in alternative; it requires a new lower-energy and detector-specific design.
- Facility assignment is made by BL4S organisers. The team must not assume it can choose the site.

Use the actual facility-provided plane positions and calibration. The current simulated z positions, 3 μm hit smearing, Gaussian beam profile and 3.2 GeV/c setting are assumptions, not confirmed hardware specifications.

Use the facility's standard trigger/readout path and a single telescope. No magnet is required. Do not make sample rotation or multiple incidence angles essential to the experiment.

## 3. Sample preparation and pre-beam checks

For each physical coupon, record:

- measured mass and external dimensions;
- filament manufacturer, polymer grade, density and safety data;
- print orientation, infill/wall settings, nozzle/layer parameters and post-processing;
- supports, adhesives, coatings and any other material;
- sample ID, STL hash and print-batch provenance.

The current idealized CAD solid fractions are 0.499399 (network-4), 0.499422 (network-8), 0.503133 (sheet-4) and 0.500190 (sheet-8). Averaged over pitch, the sheet designs have +0.4508% solid fraction relative to network; at 4 mm the difference is +0.7478%, while at 8 mm it is +0.1538%. Within the sheet family, 4 mm is +0.5884% relative to 8 mm; the network pitch difference is negligible by comparison. The full factorial confound is documented in the [CAD solid-fraction audit](../GYROID_GEANT4_BENCHMARK_v2/reports/CAD_SOLID_FRACTION_FACTOR_CONFOUND_AUDIT_2026-12-13.md).

These are CAD estimates, not physical masses. Weigh and measure every printed coupon. If actual areal densities differ, report the difference and treat it as a confound. **Do not call the specimens mass-matched or attribute the network/sheet contrast purely to architecture without a control.** With one four-cell design set, the solid-fraction covariate cannot be separated statistically from all three 2×2 factorial effects.

Confirm holder material, sample clearance, beam interception, alignment and safety approval with the assigned facility before printing or shipping the final coupons.

## 4. Provisional run sequence

A practical starting design is **five independent measurement blocks**. Each block contains:

1. Empty-holder reference run before the sample sequence.
2. One run for each of the four coupons, with sample order randomized/balanced across blocks.
3. Empty-holder reference run after the sample sequence.

This gives 5 repeated runs per coupon and 10 empty-reference runs, for 30 acquisition runs total. The two empty references bracket each block. For analysis, define that block's empty reference as the average of the pre- and post-block empty-run width estimates; this assumes drift between them is sufficiently smooth and must be checked from the two references. Generate the specimen order before acquisition with the checked-in script `scripts/generate_bl4s_balanced_run_schedule.py`. Its seeded cyclic Latin-square schedule places every specimen once in each acquisition position during each complete four-block cycle; archive the generated JSON and its SHA-256. Do not change the order after viewing sample responses. Record actual timestamps and any operational deviations. The empty pre/post runs do not establish that all within-block drift is linear, so this order balancing is a control for acquisition-position effects, not a drift correction. See `docs/BL4S_2027_ANALYSIS_PREREGISTRATION_DRAFT_2026-12-13.md` for the internal decision rules.

Before accepting a block:
- verify beam position/profile and momentum are stable;
- verify telescope alignment and track efficiency;
- record trigger rate, readout dead time and complete six-plane track rate;
- confirm no detector saturation or occupancy issue;
- log sample identity, orientation, holder position and acquisition settings.

The five-block design is provisional. If facility time or usable rate is limited, reduce it only after estimating the effect on run-level uncertainty. Do not replace independent runs with a large number of tracks from one run and call them independent replicates.

## 5. Event budget

The Stage-B Geant4 pilot requested 20,000 primary electrons per run and produced 18,125–18,272 complete six-plane tracks in the fixed 16 × 8 mm² window in the five training seed groups. This is a simulation benchmark, **not** a facility rate.

A new training-only track-resampling analysis tested 1,000–18,000 accepted reconstructed complete six-plane tracks inside the fixed 16 × 8 mm² incoming-intercept window per coupon run. At 10,000 tracks, the bootstrap sampling SD of the balanced network-versus-sheet architecture contrast was 0.00676 mrad in x and 0.00644 mrad in y; at 18,000 tracks it was 0.00480 and 0.00514 mrad. The mean training contrast was about +0.0263 mrad (x) and +0.0295 mrad (y). These numbers estimate finite-track sampling noise only, conditional on the Geant4 model; they exclude actual beam/detector systematics, print variability and physical material differences. The five training seeds are a small development sample, and the architecture feature was selected exploratorily.

**Provisional planning target:** 10,000 accepted reconstructed complete six-plane tracks inside the fixed 16 × 8 mm² incoming-intercept fiducial window per acquisition run, with 18,000 as a higher-statistics option if time permits. For the 30-run, five-block sequence, these correspond to 300,000 or 540,000 accepted tracks total (including empty references). This is a starting point for facility discussion, not a validated power requirement or physical beam-time commitment. See the [reproducible Stage-B event-budget audit](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_EVENT_BUDGET_AUDIT_2026-12-13.md).

The minimum beam-time calculation is:

`T_beam = N_complete_tracks / R_usable`

where `R_usable` is the measured rate of unique, complete six-plane tracks that also pass the fixed 16 × 8 mm² incoming-intercept fiducial, after trigger, shutter, readout and dead-time constraints. It is not the nominal beam extraction rate.

Do not put a fixed beam-time number in the proposal until the facility confirms the usable track rate and sample-change/alignment overhead.

## 6. Reconstruction and primary analysis

For each complete event:

1. Fit an incoming track using the three upstream planes.
2. Fit an outgoing track using the three downstream planes.
3. Compute `Δθx = θx,out − θx,in` and `Δθy = θy,out − θy,in`.
4. Apply a fixed fiducial cut on the reconstructed incident intercept.
5. Apply the same analysis definition to coupon and empty-holder runs.

Candidate primary response: the two-component matched-reference central-68% width contrast.

For each run calculate:
- `W68_x = [Q84(Δθx) − Q16(Δθx)] / 2`
- `W68_y = [Q84(Δθy) − Q16(Δθy)] / 2`

For sample run `g` in block `b`, define the block empty-reference width as `W_empty,b = (W_empty,pre + W_empty,post)/2`, then `δW68_{g,b} = W68_{g,b} − W_empty,b`. Use the same block reference for all four coupon runs. Record timestamps and compare the two empty widths to flag drift; do not introduce an unplanned correction after seeing the sample labels. Report x and y separately; do not combine them after seeing which axis looks best.

The primary 2 × 2 architecture contrasts are:
- `A_x = [(δW_sheet4,x + δW_sheet8,x) − (δW_network4,x + δW_network8,x)] / 2`
- `A_y` defined identically for y.

Secondary pitch contrasts:
- `P_x = [(δW_network4,x + δW_sheet4,x) − (δW_network8,x + δW_sheet8,x)] / 2`
- `P_y` defined identically for y.

The architecture-by-pitch interaction is a further secondary quantity: `(sheet4 − sheet8) − (network4 − network8)`, calculated separately for x and y. Because the same block empty reference is subtracted from all four coupons, it cancels algebraically from the balanced architecture and pitch contrasts; this is why the event-budget bootstrap can resample the four coupon runs without re-sampling the common empty term. Preserve covariance among the four sample-run measurements when calculating contrasts.

This is a **measured target-versus-empty width contrast**, not a deconvolved sample-only variance. Widths do not generally add linearly under convolution. Do not subtract variances or widths and call the result intrinsic sample scattering without a validated detector-response model.

The new GyroidMCS blocked-factorial API has been run against the actual Stage-B training cohort and reproduces the development-bank architecture effect (x +0.026314 mrad; y +0.029523 mrad). Because the old artifact has only one empty run per seed, that same reference was duplicated into the API's pre/post inputs only for this reproduction. It is not a pre/post stability test; the proposed beam experiment still requires independent pre- and post-block empty runs. See the [API reproduction report](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_GYROIDMCS_FACTORIAL_API_REPRODUCTION_2026-12-13.md).

The archived Stage-B Geant4 study provides a hypothesis-generating result: the central-68 sheet-minus-network architecture contrast was positive in both axes in all three archived validation seed groups (mean +0.0319 mrad in x and +0.0304 mrad in y). The secondary pitch contrast was not clear; its nominal three-seed intervals included zero. This was a post-hoc secondary analysis, not a prospectively preregistered physical measurement. The original four-class classifier gate remains failed. See the [validation-bank architecture/pitch review](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_VALIDATION_ARCHITECTURE_PITCH_REVIEW_2026-12-13.md).

Secondary experimental analysis:
- position-resolved central-68% and MAD maps;
- map repeatability across independent run blocks;
- pairwise distances between the four sample responses;
- a classifier confusion matrix only as a secondary summary, never the sole success criterion.

Use the complete measurement block as the unit for uncertainty. The 30 acquisition runs are not 30 independent factor blocks, and individual tracks are not independent experimental replicates. With one coupon per design, the results are conditional on those four specimens.

## 7. Simulation evidence and mechanism caveat

The five-seed Stage-B training bank suggests a network-versus-sheet architecture effect in the matched-reference global central-68% width contrasts. A fixed, post-hoc review of the three archived validation seed groups found the sheet-minus-network contrast positive in both axes in all three groups. This is not a prospectively preregistered physical result, and it does not change the failed four-class classifier gate.

A separate Geant4 truth diagnostic shows a likely geometric pathway: the fraction of complete in-window tracks with zero simulated material path is about 7.6–9.3% for network samples and 0.45–0.81% for sheet samples, despite similar mean path lengths. This is **simulation truth only**; the detector does not output a target path field. It must never be used as a classifier input. The experimental observable remains reconstructed track deflection and its distribution.

## 8. Success criteria and null outcome

The primary decision rule is now defined in the internal analysis preregistration: both 95% block-level Student-t intervals for the x and y architecture contrasts must exclude zero before claiming a two-axis specimen-response difference. The two axes must both be reported; selecting the stronger one after seeing data is not allowed. Pitch remains secondary and the interaction/classifier remain exploratory. The team must still confirm the practical block count and event budget from facility-rate information. The criteria should cover:

- reproducibility of each coupon's response across independent blocks;
- a network-versus-sheet effect that exceeds the run-to-run and empty-reference variability;
- whether a 4 mm-versus-8 mm pitch effect is resolved after accounting for architecture;
- stable conclusions under reasonable analysis choices and data-quality cuts.

A valid outcome is that architecture is distinguishable but pitch is not, or that neither effect exceeds systematic/run-level variability at the available exposure. Do not force a four-class classifier to produce a positive result.

## 9. Facility questions that gate the final run budget

1. Exact telescope plane positions, active area, resolution, efficiency and readout.
2. Sustainable rate of unique complete six-plane tracks.
3. Beam momentum, momentum spread, profile, divergence and stability at the sample.
4. Trigger association, shutter/readout dead time and data-quality monitoring.
5. Coupon mounting, clearance, sample exchange time and alignment repeatability.
6. Written material/safety approval for the exact printed polymer and all supports/additives.
7. Available time for calibration, empty references, sample runs and student analysis.

## 10. Current decision

This is the simplest measurement design consistent with the present evidence: one normal-incidence view, four coupons in a 2 × 2 labelled design, matched empty references, repeated run blocks, a robust global scattering-width endpoint, and spatial maps as secondary analysis. The result is a finite-specimen comparison unless the CAD and physical material budgets are rematched or independently controlled.

The protocol is not ready to be called facility-feasible until the sample and telescope details above are confirmed. It is not a proposal draft.
