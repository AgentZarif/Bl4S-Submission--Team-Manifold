# BL4S gyroid experiment — provisional measurement protocol and run budget

**Date:** 13 December 2026  
**Status:** internal design proposal for team/facility review; not a facility-approved configuration and not proposal prose.

## 1. Experimental question and factors

Treat the four coupons as a 2 × 2 design:

| Factor | Level 1 | Level 2 |
|---|---|---|
| Architecture | Network gyroid | Sheet gyroid |
| Nominal pitch | 4 mm | 8 mm |

The candidate primary comparison is the network-versus-sheet architecture effect. Pitch is a secondary factor. The architecture × pitch interaction is exploratory unless the physical sample set and run budget support it.

This is a study of the four actual printed coupons. If only one coupon exists per design, repeated beam runs quantify measurement repeatability, not coupon-to-coupon manufacturing variability. Do not generalize to all network or sheet gyroids.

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

The current idealized CAD solid fractions differ slightly: sheet-4 is about 0.693% above the mean of the other three. This is small but important enough that physical mass and dimensions must be measured. If actual areal densities differ, report the difference and treat it as a confound; do not call the coupons material-matched by assumption.

Confirm holder material, sample clearance, beam interception, alignment and safety approval with the assigned facility before printing or shipping the final coupons.

## 4. Provisional run sequence

A practical starting design is **five independent measurement blocks**. Each block contains:

1. Empty-holder reference run before the sample sequence.
2. One run for each of the four coupons, with sample order randomized/balanced across blocks.
3. Empty-holder reference run after the sample sequence.

This gives 5 repeated runs per coupon and 10 empty-reference runs, for 30 acquisition runs total. The two empty references bracket each block. For analysis, define that block's empty reference as the average of the pre- and post-block empty-run width estimates; this assumes drift between them is sufficiently smooth and must be checked from the two references. The four coupon runs are randomized/balanced within each block.

Before accepting a block:
- verify beam position/profile and momentum are stable;
- verify telescope alignment and track efficiency;
- record trigger rate, readout dead time and complete six-plane track rate;
- confirm no detector saturation or occupancy issue;
- log sample identity, orientation, holder position and acquisition settings.

The five-block design is provisional. If facility time or usable rate is limited, reduce it only after estimating the effect on run-level uncertainty. Do not replace independent runs with a large number of tracks from one run and call them independent replicates.

## 5. Event budget

The Stage-B Geant4 pilot requested 20,000 primary electrons per run and produced roughly 18,000 complete six-plane tracks within its analysis window. That is a simulation benchmark, **not** a demonstrated physical exposure requirement.

For planning, a provisional target of 20,000 complete accepted tracks per run can be evaluated. Under the 30-run sequence this would be 600,000 complete tracks. The actual number should be set by a precision/power study using run-level variability and the facility's sustainable rate.

The minimum beam-time calculation is:

`T_beam = N_complete_tracks / R_usable`

where `R_usable` is the measured rate of unique, complete, accepted six-plane tracks after trigger, shutter, readout and dead-time constraints. It is not the nominal beam extraction rate.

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

For sample run `g` in block `b`, define `δW68_{g,b}` as the sample width minus the block's bracketing empty-reference width. Report x and y separately; do not combine them after seeing which axis looks best.

The primary 2 × 2 architecture contrasts are:
- `A_x = [(δW_sheet4,x + δW_sheet8,x) − (δW_network4,x + δW_network8,x)] / 2`
- `A_y` defined identically for y.

Secondary pitch contrasts:
- `P_x = [(δW_network4,x + δW_sheet4,x) − (δW_network8,x + δW_sheet8,x)] / 2`
- `P_y` defined identically for y.

The architecture-by-pitch interaction is a further secondary quantity: `(sheet4 − sheet8) − (network4 − network8)`, calculated separately for x and y. Since all four sample contrasts in a block share the same empty reference, preserve their covariance when calculating the architecture and pitch contrasts.

This is a **measured target-versus-empty width contrast**, not a deconvolved sample-only variance. Widths do not generally add linearly under convolution. Do not subtract variances or widths and call the result intrinsic sample scattering without a validated detector-response model.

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

The team should set numerical success thresholds only after the development analysis and facility-rate information are available. The criteria should cover:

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

This is the simplest measurement design consistent with the present evidence: one normal-incidence view, four coupons in a 2 × 2 factor design, matched empty references, repeated run blocks, a robust global scattering-width endpoint, and spatial maps as secondary analysis.

The protocol is not ready to be called facility-feasible until the sample and telescope details above are confirmed. It is not a proposal draft.
