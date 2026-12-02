# BL4S 2027 proposal structure and scorecard

**Status:** planning outline, not a submission-ready proposal. Final claims depend on the Stage-A spatial-map pilot and facility confirmations. The student team must write and understand the submitted text.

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

All current coupons are 16 × 16 × 16 mm³. Their CAD material volumes are close, but not identical, to an 8 mm homogeneous PLA reference. Use “nominally material-matched CAD designs” until the actual printed samples are weighed and their areal densities measured.

## Proposal narrative — recommended order

1. **Motivation and problem.** TPMS/gyroid lattices are used in engineered porous structures; their architecture, pitch and manufacturing deviations affect local material distribution. Existing XCT and MCS methods are established. The problem here is a constrained test of whether a GeV track-telescope MCS measurement can classify a finite gyroid template library from limited views.

2. **Question and hypothesis.** State the architecture and pitch questions separately. Emphasize the finite library and the possibility that a single projection is insufficient.

3. **Why BL4S.** A GeV electron beam and upstream/downstream tracker telescope provide the track and scattering observables required for this test. The experiment specifically uses charged-particle tracking and MCS; it is not a generic materials-science print inspection.

4. **Experimental setup.** Place one printed coupon at a fixed sample position between upstream and downstream tracker planes. Use a common incident-position window and acquire empty-reference data. Do not promise a rotator unless the facility confirms one. Use 2.5 GeV/c only as a proposed starting setting within the listed DESY range, pending confirmation.

5. **Measurements and controls.** Record six-plane hits, reconstruct the incident and outgoing tracks, and form position-resolved scattering maps. Acquire an empty reference with the same nominal settings and a homogeneous PLA reference if the beam-time allocation permits. Randomize coupon order if practical. Weigh and measure coupons before interpreting architecture effects.

6. **Analysis.** Use hit-derived incident x/y and Δθx/Δθy only. Build robust spatial maps at predeclared bin widths; compare within-class reproducibility with between-class differences. Freeze templates using training seeds and evaluate on independent holdout seeds. Report confusion matrices, balanced accuracy, per-class recall and seed-level uncertainty. Geant4 truth path length is validation information, not a classifier feature.

7. **Risk and contingency.** The single-view projection may not uniquely encode 3D connectivity. If maps overlap, report which class pairs are not identifiable; sparse-angle follow-up is a later contingency only if holder/rotation feasibility is confirmed.

## Evidence already available

- Geant4 11.4.3 built for EM Options 3 and 4.
- All four STL meshes imported; Geant4 structure-defect bitmask 0 and tracker overlap checks OK.
- The corrected primary material-path diagnostic passed the revised independent geometry/path consistency gate (six cases). The original strict eventwise q95 gate failure is preserved as a warning.
- A detector-only per-track classifier on one seed/class achieved near four-class chance (about 24.5–27.2% vs 25% chance).
- A three-seed Stage-A spatial-map pilot is running to estimate map occupancy and seed-to-seed reproducibility.
- Literature review confirms track-based MCS tomography and electronCT are established prior art; XCT including few-projection TPMS registration is also established.

## Open items before proposal claims are frozen

1. Stage-A output: per-cell occupancy, within-class versus between-class seed map correlations, and map-scale sensitivity.
2. If Stage A suggests a repeatable signal, a larger independent-seed campaign and a frozen detector-only classifier with untouched holdout seeds.
3. Confirm DESY sample-plane beam profile/divergence, telescope planes/material, active area, spatial resolution, trigger/readout and usable rate.
4. Confirm sample holder, coupon dimensions/clearance, alignment procedure and any polymer material restrictions.
5. Obtain PLA product composition/density information and measure coupon mass and areal density.
6. Targeted prior-art review and careful wording of what is and is not novel.

## Five-category judge scorecard

This is a planning audit, not an official prediction or numerical score.

| BL4S criterion | What a strong final proposal needs | Current status |
|---|---|---|
| Feasibility | Fit within beam/telescope envelope; explicit rate, sample holder, alignment and coupon-material plan; realistic run sequence | Geometry fit is plausible; rate, holder and some telescope details still need facility confirmation |
| Scientific method | Controls, measurable observables, predeclared maps/classifier, independent holdout, uncertainty and null outcome | Geant4 pipeline is operating; Stage-A and independent-seed classifier remain open |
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
