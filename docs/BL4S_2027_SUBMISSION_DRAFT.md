# BL4S 2027 — Team Manifold proposal draft

**Working title:** *Can position-resolved multiple scattering distinguish finite gyroid architectures?*  
**Status:** Internal scientific draft, 12 December 2026. Not yet checked against the final official application form or word limits.

> **Drafting rule:** This proposal deliberately distinguishes what has been demonstrated in CAD, what has been simulated in Geant4, and what has been measured in a physical detector. The experiment is proposed to answer the open question; it is not presented as already successful.

## 1. Abstract

Architected porous materials can have similar overall dimensions and material fractions while differing in their internal spatial organization. We propose to investigate whether those differences leave distinguishable signatures in the spatial distribution of multiple scattering produced by GeV electrons. Our test set consists of four finite 3D-printed gyroid templates: network and sheet architectures, each at 4 mm and 8 mm pitch. A six-plane tracking telescope will measure incoming and outgoing particle trajectories with a sample placed between the upstream and downstream tracking planes. From detector hits alone, we will reconstruct track deflections and build position-resolved scattering maps. Matched empty-reference data will be used to subtract the instrumental and beam contribution. The primary objective is to quantify which pairwise differences between the four templates exceed within-run and reference variability under a fixed measurement configuration. Classification is a secondary analysis, not an assumed outcome. Preliminary simulations show that the finite geometries have different CAD chord distributions, but an independent four-class validation did not meet the predeclared per-class recall requirement. We therefore do not claim that the four samples are already distinguishable. The experiment is designed to measure the limits of identifiability, test the role of spatial information, and establish which architecture or pitch contrasts, if any, are observable with a GeV-electron tracking telescope.

## 2. Motivation

Gyroid and other triply periodic minimal-surface (TPMS) structures are used as architected materials because their geometry controls how solid material is distributed through space. Two structures can have similar external dimensions and similar total solid fractions while presenting different local arrangements of material along a particle trajectory.

Multiple Coulomb scattering (MCS) provides a way to probe the material traversed by charged particles. A tracking telescope measures particle positions before and after a sample, allowing the change in trajectory to be estimated. Rather than reducing each sample to one global scattering width, we will retain the incident position and construct spatial maps of the measured scattering response.

This is not a proposal to invent MCS tomography or to replace X-ray computed tomography. Track-based electron MCS imaging and position-resolved scattering measurements already have prior art. Our narrower question is whether a constrained, fixed-view GeV-electron measurement can identify any useful distinctions within a predefined library of finite gyroid templates, and where the method fails.

## 3. Research question and hypotheses

**Primary research question**

Under a fixed beam and tracker configuration, which distinctions among four finite, nominally material-matched gyroid templates are identifiable from position-resolved GeV-electron multiple-scattering measurements, relative to within-class and empty-reference variability?

**Primary hypothesis**

At least one architecture contrast (network versus sheet) produces a reproducible difference in the spatial distribution of hit-derived scattering observables that exceeds the variation observed in repeated runs of the same sample and in the matched empty reference.

**Secondary hypothesis**

Pitch (4 mm versus 8 mm) may produce additional distinguishable spatial structure within one or both architectures. This is exploratory and may not be resolved.

**Null / scientifically useful negative outcome**

The between-template differences are no larger than within-template, beam, detector, alignment or material-budget variability. In that case, the experiment will identify which pairs are not distinguishable under the tested conditions and provide an empirical limit on this measurement approach.

We do not assume that all four classes can be classified correctly. The existing simulation validation did not satisfy the required per-class recall gate, so four-class classification is not a claimed result.

## 4. Samples

The finite template library contains four 16 × 16 × 16 mm³ CAD geometries:

| Sample | Architecture | Pitch | CAD solid fraction |
|---|---|---:|---:|
| N4 | Network | 4 mm | 49.940% |
| N8 | Network | 8 mm | 49.942% |
| S4 | Sheet | 4 mm | 50.313% |
| S8 | Sheet | 8 mm | 50.019% |

The designs are close in CAD solid fraction, but they are not exactly equal. S4 has approximately 0.69% more solid volume than the mean of the other three. We will therefore call them **nominally material-matched CAD designs**, not mass-matched physical samples.

Before the experiment, each printed coupon will be weighed and measured. We will record the exact filament manufacturer and product, datasheet density, additives, support material, coatings, adhesives and print settings. If the measured coupon masses or dimensions differ, the differences will be reported and accounted for rather than attributed automatically to architecture.

## 5. Experimental concept and apparatus

One coupon at a time will be placed at a fixed sample position between the upstream and downstream tracker planes. The telescope will record particle hits on all available planes. Upstream hits will define the incident track; downstream hits will define the outgoing track. Their angular difference will provide the principal scattering observables.

The candidate beam configuration is a GeV electron beam within the facility's published momentum range and a six-plane tracking telescope. The current proposal uses a normal-incidence sample arrangement as its baseline. A rotation stage is not required for the primary measurement and will not be assumed to exist.

The sample footprint is 16 mm square. The final usable analysis window will be selected from the confirmed active area and measured beam profile. Existing feasibility work considered a centred 14 × 14 mm² window within a nominal 20 mm circular beam envelope; this remains a design choice to verify against the actual beam and telescope configuration.

**Facility-dependent quantities that must be confirmed before final submission:** beam momentum and momentum spread; beam profile and divergence at the sample; active area, plane positions, material and resolution of the tracker; stable usable track rate; trigger and DAQ limitations; sample holder and clearance; and alignment procedure. Simulation values for these quantities are not presented as facility specifications.

## 6. Measurement sequence and controls

The planned sequence is:

1. Record an empty-reference run with the sample holder in place and the same nominal beam and detector settings.
2. Record each of the four gyroid coupons using the same sample position, analysis window and tracker configuration.
3. Repeat selected runs to estimate within-sample repeatability and detect drift.
4. If beam time permits, record a homogeneous reference made from the same approved polymer batch. This is a control for gross material-budget response, not a substitute for measuring each gyroid coupon's mass.
5. Randomize or rotate the coupon run order where practical to reduce confounding by slow beam or detector drift.
6. Monitor track quality, plane efficiency, occupancy, beam position and run stability throughout.

A run will be flagged before analysis if it fails predeclared track-quality or detector-stability requirements. The criteria will be set using facility information and empty-reference data, not selected after looking at which sample class performs best.

## 7. Observables and analysis

The primary analysis will use only detector-hit information. For each event, the analysis will use the plane identifier and measured hit coordinates to reconstruct upstream and downstream straight tracks. It will calculate the incident position and the two projected angular changes, Δθx and Δθy.

The main outputs will be spatial maps of robust scattering summaries in fixed incident-position bins, with matched empty-reference maps used to estimate the sample-associated change. Map binning, minimum occupancy, outlier treatment and the primary map-comparison metric will be specified before evaluating held-out runs.

The analysis will:
- report per-cell occupancy and uncertainty;
- retain missing or under-populated cells as missing, not as zero;
- compare repeated runs of the same coupon to estimate within-class variability;
- compare each sample map with the matched empty reference;
- report pairwise template differences and their uncertainty;
- use grouped validation by complete run or independent simulation seed, never by randomly splitting tracks from the same run;
- provide confusion matrices, balanced accuracy and per-class recall only as secondary summaries if a classifier is used.

CAD path lengths, CAD chord counts, Geant4 target-path truth and generated particle angles will not be classifier inputs. They may be used separately to interpret or validate the physical model, but the detector-domain result must be derived from hits alone.

## 8. Preliminary evidence and what it does not show

The supplied STL meshes have passed a finite-boundary integrity audit over the documented coordinate-welding tolerance sweep. CAD ray studies show that mean total material path lengths are close across the four templates (approximately 7.63–7.72 mm), while mean disconnected chord counts differ more strongly. These chord counts are geometric intersections through the ideal CAD solids; a tracking telescope does not count internal chords directly.

An exploratory hit-only analysis of archived Geant4 detector hits found spatial associations between some detector covariance maps and CAD path-moment maps. The strength varied substantially by geometry and was weak for the sheet-4 sample. The spatial cells are dependent, and the reported correlations are descriptive rather than significance tests or evidence of causal topology measurement.

Most importantly, the independent Stage-B four-class validation achieved 10 correct assignments out of 12 held-out maps, but sheet-4 recall was only 1/3, below the predeclared per-class requirement. The validation gate therefore failed. The untouched final-test seed groups remain sealed. This result is why the proposed physical experiment is framed as a measurement of pairwise identifiability and uncertainty rather than a promise of four-class classification.

The fixed-total-exposure CAD view-selection analysis currently favours normal incidence among the seven tested orientations. An earlier apparent two-view gain was withdrawn because it did not compare equal total track budgets. No claim of an equal-budget two-view improvement is made.

## 9. Statistics and uncertainty

Independent runs, rather than individual tracks or spatial cells, will be the primary units for assessing reproducibility. The analysis will distinguish:
- statistical variation from finite track counts;
- run-to-run variation;
- beam position and profile changes;
- detector alignment and resolution;
- nonuniform acceptance and plane inefficiency;
- sample positioning and orientation;
- coupon mass, dimensions and material composition.

The primary report will include pairwise effect sizes with uncertainty and the within-sample repeatability reference. Any classifier will be evaluated on independent grouped runs with a frozen analysis pipeline. Per-class recall and the hardest pairwise confusions will be shown; aggregate accuracy alone will not be used to hide a poorly measured class.

The required number of tracks and beam time will be finalized only after the usable facility rate and DAQ constraints are confirmed. Current event-count calculations are simulation-based planning estimates and do not include all operational overheads.

## 10. Risks and mitigation

| Risk | Mitigation |
|---|---|
| Some template pairs produce indistinguishable maps | Treat pairwise non-identifiability as a valid result; report limits rather than force a classifier |
| Coupon masses or solid fractions differ | Weigh and measure every coupon; use same filament batch; report material-budget differences |
| Beam or detector drift mimics spatial differences | Empty-reference runs, repeated samples, run-order randomization and stability monitoring |
| Alignment errors alter map registration | Fixed holder/reference procedure; quantify alignment uncertainty; do not claim untested tolerance |
| Insufficient track rate | Set map resolution and event budget after facility rate confirmation; prioritize a smaller number of well-populated measurements |
| Polymer material is not approved | Submit exact SDS/TDS and full material list for written approval before fabrication/beam time |
| Rotation or sample holder unavailable | Primary plan uses normal incidence only; no rotation-dependent requirement |

## 11. Why BL4S

The central measurement requires a beam of energetic charged particles and a tracking telescope that measures trajectories on both sides of a sample. A GeV electron beam provides a controlled probe, while the upstream/downstream tracker measurements provide the hit-level information needed to construct spatial scattering maps. BL4S offers the combination of beam, tracking instrumentation and experimental environment needed to test this specific particle-physics measurement.

## 12. Expected outcomes

The experiment will produce a reproducible set of hit-derived spatial scattering maps for four finite gyroid templates and a matched empty reference. It will quantify which architecture and pitch contrasts are observable under the tested beam and tracker conditions, with uncertainty and within-sample repeatability.

A positive outcome would identify one or more reproducible template distinctions and establish a measured baseline for further studies. A negative outcome would show that the differences are too small or too confounded to identify with the available single-view measurement. Both outcomes answer the research question.

## 13. Reproducibility

The analysis will be performed with GyroidMCS, an open-source Python toolkit being developed alongside the experiment. The software separates CAD geometry calculations from detector-hit reconstruction and records input hashes, configuration and evidence layer. Synthetic examples and analysis code will be shared where licensing permits. Detector data and geometry files will be shared only where facility and asset permissions allow.

## 14. References

1. Jansen, H. and Schütze, M. “Feasibility of track-based multiple scattering tomography.” *Applied Physics Letters* 112, 144101 (2018). DOI: 10.1063/1.5005503.
2. Schütze et al. “electronCT – An Imaging Technique Using Very-high Energy Electrons.” *Frontiers in Physics* (2024). DOI: 10.3389/fphy.2024.1454854.
3. Zhao et al. “Raw-Hit Muon Tomography: A Measurement-Domain Formulation for Cosmic-Ray Muon Imaging.” arXiv:2606.20180 (2026). Included as related measurement-domain work, not as direct evidence for electron performance.
4. “Sub-Unit-Cell Logic Governs Transport in TPMS Architectures.” *Advanced Science* (2026). DOI: 10.1002/advs.202523188.

## 15. Items the team must complete before submission

- Check the official BL4S application form, current deadline, question wording and word limits; reformat this draft to the required fields.
- Obtain facility answers on beam, tracker, rate, DAQ, sample holder and alignment.
- Obtain written approval for the exact proposed polymer and all associated materials.
- Weigh and measure each physical coupon and record print settings.
- Confirm the beam-time request and event budget from the actual usable rate.
- Review every scientific claim and calculation as a team; each student must be able to explain the method and limitations.
- Replace this internal draft with the final student-authored application text after team review.
