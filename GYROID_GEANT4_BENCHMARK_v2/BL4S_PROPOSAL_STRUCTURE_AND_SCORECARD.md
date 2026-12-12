# BL4S 2027 proposal structure and scorecard

> **Superseded planning outline:** the status and open-item text below predates the completed Stage-B validation and corrected fixed-total-exposure view analysis. Use `docs/BL4S_2027_SUBMISSION_DRAFT.md` and `docs/BL4S_2027_INTEGRATED_EXECUTION_PLAN.md` as the current working documents. Stage-B failed (10/12 overall; sheet-4 recall 1/3), and the earlier unbudgeted 38.6% two-view figure is withdrawn. Do not rely on any statement below that says Stage-B is pending or proposes running it.


**Status:** planning outline, not a submission-ready proposal. Stage-A and the first ELSA-style Gaussian-beam simulation pilot are complete; independent Stage-B validation and all physical/facility confirmations remain open. The student team must write and understand the submitted text.

## Working title

**Can GeV-electron scattering maps distinguish 3D-printed gyroid architectures?**

A more technical alternate is:

**Single-view multiple-scattering discrimination of nominally material-matched TPMS gyroid coupons**

## Central question

Can position-resolved GeV-electron multiple-scattering measurements from a beam telescope distinguish a predefined set of four nominally material-matched printed gyroid templates under a constrained single-view measurement?

## Hypotheses and outcomes

**Primary hypothesis:** network and sheet architectures produce sufficiently different spatially resolved detector-observable scattering maps to permit architecture classification at fixed or balanced pitch.

**Secondary hypothesis:** 4 mm and 8 mm pitch variants can be distinguished within each architecture.

**Exploratory hypothesis:** all four classes can be classified simultaneously.

**Null/negative outcome:** the projected material-budget maps overlap within track-statistics, alignment, beam-profile and detector uncertainties, so one view cannot distinguish one or more class pairs. This would set a quantitative limit and motivate (but not assume) sparse-angle follow-up.

Do not equate a successful STL import or a difference in Geant4 truth path lengths with successful detector-level classification.

## Proposed finite library

| Class | Geometry | Pitch | CAD solid fraction |
|---|---|---:|---:|
| 1 | Network gyroid | 4 mm | 49.940% |
| 2 | Network gyroid | 8 mm | 49.942% |
| 3 | Sheet gyroid | 4 mm | 50.313% |
| 4 | Sheet gyroid | 8 mm | 50.019% |

All current coupons are 16 × 16 × 16 mm³. The CAD solid fractions are close, but not equal: sheet-4 mm is 50.3133%, about 0.69% higher in solid volume than the mean of the other three designs. Use “nominally material-matched CAD designs” rather than “mass matched” until CAD fractions are controlled and each printed coupon is weighed and its areal density measured.

## Proposal narrative — recommended order

1. **Motivation and problem.** TPMS/gyroid lattices are used in engineered porous structures; their architecture, pitch and manufacturing deviations affect local material distribution. Existing XCT and MCS methods are established. The problem here is a constrained test of whether a GeV track-telescope MCS measurement can classify a finite gyroid template library from limited views.

2. **Question and hypothesis.** State the architecture and pitch questions separately. Emphasize the finite library and the possibility that a single projection is insufficient.

8. **Why BL4S.** A GeV electron beam and upstream/downstream tracker telescope provide the track and scattering observables required for this test. The experiment specifically uses charged-particle tracking and MCS; it is not a generic materials-science print inspection.

4. **Experimental setup.** Place one printed coupon at a fixed sample position between upstream and downstream tracker planes. Use a common incident-position window and acquire empty-reference data. Candidate ELSA setup: the 20 × 10 mm² ANEMONE active area, a 16 × 8 mm² analysis window and separate 2.9/3.2 GeV/c settings. The pilot used σx=4.0 mm, σy=2.0 mm and 0.5/0.2 mrad RMS divergences, but these are scenario inputs, not operator-confirmed beam settings. Do not promise a rotator, low-rate tracking or a particular telescope layout until ELSA confirms it.

5. **Measurements and controls.** Record six-plane hits, reconstruct the incident and outgoing tracks, and form position-resolved scattering maps. Acquire an empty reference with the same nominal settings and a homogeneous PLA reference if the beam-time allocation permits. Randomize coupon order if practical. Weigh and measure coupons before interpreting architecture effects.

6. **Analysis.** Use hit-derived incident x/y and Δθx/Δθy only. Build robust spatial maps at predeclared bin widths; compare within-class reproducibility with between-class differences. Freeze templates using training seeds and evaluate on independent holdout seeds. Report confusion matrices, balanced accuracy, per-class recall and seed-level uncertainty. Geant4 truth path length is validation information, not a classifier feature.

7. **Risk and contingency.** The single-view projection may not uniquely encode 3D connectivity. If maps overlap, report which class pairs are not identifiable; sparse-angle follow-up is a later contingency only if holder/rotation feasibility is confirmed.

## Evidence already available

- Geant4 11.4.3 built for EM Options 3 and 4.
- All four STL meshes imported; Geant4 structure-defect bitmask 0 and tracker overlap checks OK.
- The corrected primary material-path diagnostic passed the revised independent geometry/path consistency gate (six cases). The original strict eventwise q95 gate failure is preserved as a warning.
- A detector-only per-track classifier achieved near four-class chance in the initial pilot.
- The Stage-A three-seed spatial-map diagnostic produced 11/12 exploratory leave-one-seed-out assignments at 1 mm; sheet-4 mm was confused once.
- The ELSA Gaussian-beam pilot gave 10/12 at 2.9 GeV/c (sheet-4 recall 1/3) and 12/12 at 3.2 GeV/c over only three seed groups per energy. The sheet-4 margins at 3.2 GeV/c remain modest.
- A position-independent global-summary control gave 7/12 at 3.2 GeV/c, compared with 12/12 for position-resolved maps. This is exploratory support for spatial-pattern information, not final validation.
- Three repeated ELSA campaigns with identical seeds produced byte-identical raw hit CSVs; this demonstrates same-seed computational reproducibility, not independent-seed generalization.
- Literature review confirms track-based MCS tomography and electronCT are established prior art; XCT including few-projection TPMS registration is also established.

## Open items before proposal claims are frozen

1. Run the manually gated Stage-B fit/validation campaign using five training and three validation seed groups at 3.2 GeV/c; review class-specific recall, global-summary comparison and score margins before deciding whether to open the final test.
2. Stage B is a nominal centred-target, fixed-origin test only. If it passes, conduct a separate Stage-C translated-STL/registration robustness campaign before claiming tolerance to sample-position errors.
3. Only after the classifier, evaluator hash, analysis window, feature set and thresholds are frozen, run the ten untouched final-test seed groups. Do not use the Stage-B final test for tuning.
4. Obtain ELSA operator confirmation of beam profile/axis conventions, divergences, energy spread, six-plane tracking rate, the meaning of the 115 μs rolling shutter, TLU/DAQ association and detector material/response.
5. Confirm sample holder, footprint/clearance, alignment/translation procedure and whether the desired low-rate beam is available.
6. Obtain the exact PLA filament SDS and technical datasheet, list all additives/support/coatings/adhesives/cleaners and obtain written safety approval; PLA is not automatically accepted.
7. Weigh and measure the four printed coupons. Either correct the CAD solid fractions to a common target or explicitly account for the current ~0.69% sheet-4 excess in material-budget analysis.
8. Keep novelty limited to a finite-library fixed-view classification study; MCS tomography, position-resolved maps and CT-based TPMS characterization are established prior art.

## Five-category judge scorecard

This is a planning audit, not an official prediction or numerical score.

| BL4S criterion | What a strong final proposal needs | Current status |
|---|---|---|
| Feasibility | Fit within beam/telescope envelope; explicit rate, sample holder, alignment and coupon-material plan; realistic run sequence | Geometry fit is plausible; rate, holder and some telescope details still need facility confirmation |
| Scientific method | Controls, measurable observables, predeclared maps/classifier, independent holdout, uncertainty and null outcome | Geant4 pipeline is operating; Stage-A and ELSA classifier pilots are complete; independent-seed Stage-B validation remains pending, with Stage-C position robustness and facility confirmations still open |
| Scientific motivation | Explain why local material-budget signatures of finite TPMS templates matter; accurately state prior art | Prior art is now mapped; need a sharper use-case without claiming XCT cannot do it |
| Motivation for BL4S | Beam telescope and GeV MCS are indispensable to the proposed measurement | Strong conceptual fit, but detector/beamline details need confirmation |
| Creativity | A precise finite-template, limited-view TPMS discrimination question with a defensible new application | Potentially distinctive; must be supported by Stage-A separability, not novelty language alone |

## Proposal-safe language

Prefer:
- “We test whether…”
- “We quantify which architecture/pitch distinctions are identifiable…”
- “We adapt established track-based MCS measurements to a finite TPMS template-discrimination question…”

Avoid:
- “We invent MCS tomography.”
- “We reconstruct the full 3D gyroid from one view.”
- “X-ray CT cannot image these structures.”
- “The four classes are already distinguishable.”
- “The samples are mass-matched” before physical mass/areal-density measurements.
