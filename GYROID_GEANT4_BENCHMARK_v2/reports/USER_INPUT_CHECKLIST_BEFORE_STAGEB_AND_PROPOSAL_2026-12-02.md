# Team-supplied inputs needed before Stage-B and a defensible BL4S proposal

**Date:** 2 December 2026  
**Purpose:** separate the computational work already implemented from facts that must come from the sample supplier, the team, or ELSA/BL4S operators.

## A. Stage-B simulation: what the team must decide

The manually dispatched Stage-B workflow is ready. It uses the current model assumptions:
- 3.2 GeV/c primary energy;
- Gaussian beam σx = 4.0 mm, σy = 2.0 mm;
- angular divergences 0.5 and 0.2 mrad RMS;
- 20 × 10 mm² active tracker;
- six provisional 50 μm silicon planes at z = −75, −50, −25, +25, +50, +75 mm;
- 3 μm hit-coordinate smearing;
- C3H4O2 PLA repeat-unit approximation at 1.24 g/cm³.

These are **simulation assumptions**, not ELSA-confirmed settings or physical sample measurements.

### How to run it

1. Open the repository's GitHub **Actions** tab.
2. Select **Stage-B ELSA independent gyroid validation**.
3. Choose phase **fit_validation** and start the workflow. Leave the other inputs at their defaults.
4. The workflow runs five training seed groups and three validation seed groups: 40 Geant4 runs and 800,000 primaries total. Its artifact is named `stageb-fit-validation`.
5. Inspect `validation_analysis.json` in that artifact. Check the overall and balanced accuracy, each class's recall, especially sheet-4 mm, the score margins, the valid-cell counts and the target-only sensitivity result. Also compare the position-independent global-summary baseline with the spatial-map classifier on those same held-out seed groups. Do not open the final-test phase just because the job completed successfully.
6. Only after the validation result and protocol are reviewed, return to the same workflow and choose **final_test**. Enter the successful fit/validation Actions run ID in `fit_validation_run_id`, and set `confirm_final_test` to true. The workflow verifies the training artifact hashes, source/evaluator freeze, material model and run metadata before generating the ten untouched test seed groups.
7. Do not change the evaluator, window, bins, features, threshold or CADs after opening final-test data. A changed method requires a new untouched test bank.

Approximate compute from the completed 300,000-primary ELSA pilot (50.4 minutes):
- fit/validation: 800,000 primaries, approximately 134 minutes;
- final test: 1,000,000 primaries, approximately 168 minutes.

These are linear planning estimates, not guaranteed runtimes. The two phases are separate because each job has a 300-minute limit. No Stage-B phase has been dispatched by this repository update.

## B. Exact physical sample information needed from the team

Before making a real-target proposal claim, provide:
1. The exact filament manufacturer and product name, polymer formulation if known, colour/pigment, product link, current Safety Data Sheet (SDS) and technical datasheet.
2. A list of everything that will be present on the final coupon: support residues, pigments, coatings, adhesives, labels, cleaning agents, holder materials and any post-processing residues.
3. For each of the four final coupons: measured mass, external dimensions, actual pitch/wall thickness if available, and photographs or a fabrication report identifying how each was produced.
4. If printed coupons are not yet available, state that explicitly. CAD solid fraction is not a substitute for as-built mass or density.

The current STL solid fractions are 49.9399%, 49.9422%, 50.3133% and 50.0190%. Sheet-4 mm is about 0.69% higher in solid volume than the mean of the other three. Until the CADs are regenerated to a common fraction or the actual samples are weighed and accounted for, describe them as **nominally material-matched** and do not claim equal areal density.

## C. Questions for ELSA/BL4S operators

Ask the BL4S/ELSA contact for written answers, or for referral to the operator who can answer:

### Beam
1. Can the secondary beam be provided near 3.2 GeV/c for this experiment? What momentum spread/energy spread should be simulated?
2. What transverse beam profiles are actually achievable at the sample position? Can ELSA provide approximately σx = 4 mm and σy = 2 mm, and what do the x/y axes refer to?
3. What are the measured or typical angular divergences in both axes at the sample? Are the pilot values 0.5/0.2 mrad plausible?
4. Can the beam be run at a controlled rate around 100 Hz–1 kHz while preserving the required beam profile?

### ANEMONE tracker, trigger and rate
5. What are the actual z positions and material budget of all six planes? What spatial resolution, hit efficiency, alignment stability and track-selection efficiency should be modelled?
6. What exactly does the published 115 μs rolling-shutter figure represent: frame period, pixel/row integration time, or another timing quantity?
7. What clean six-plane track rate has actually been demonstrated? How are Mimosa26 hits associated across planes and matched to the TLU/trigger? Can multiple electrons in a readout interval be separated, or is a low-rate mode required?
8. What spill/pause structure and trigger rate are practical for the telescope, not merely for the accelerator beamline?

### Target holder and material safety
9. Can a 16 × 16 × 16 mm³ fixed target be mounted safely in the available footprint? What holder, clearance, alignment and translation provisions are available?
10. Is the exact PLA product described in the attached SDS/TDS acceptable under ELSA safety rules? Do not infer approval from a generic statement about PLA. Request written acceptance of the exact coupon, mass, additives and all holder/adhesive/coating materials.
11. If PLA is not acceptable, what non-flammable material or sample form is permitted, and can the facility advise on a ceramic alternative?

## D. Stage-B scope limitation

The Stage-B classifier assumes a nominally centred target at (0,0) mm and uses a fixed-origin map grid with no spatial registration. It is a nominal simulation test, not an alignment-tolerance study. The earlier reduced-order sensitivity check showed that horizontal displacement can reduce classification performance. A separate Stage-C campaign must test genuinely translated STL targets and any registration method before the proposal claims tolerance to sample-position errors. ELSA must also confirm what sample-positioning accuracy its holder can achieve.

## E. What is not needed yet

The team does **not** need to:
- manually run Geant4 locally;
- download a local physics engine or model;
- merge PR #1 (it is already merged);
- edit the Stage-B evaluator or its seed lists;
- run the final-test phase before reviewing the validation result.

The final proposal should be written and understood by the student team. Simulation accuracy is not evidence of operator approval, print quality, or actual detector performance.
