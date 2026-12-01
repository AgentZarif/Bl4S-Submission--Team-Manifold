# Literature and novelty scope — BL4S gyroid electron-scattering study

**Date:** 1 December 2026  
**Status:** targeted literature screen; not a systematic review

## Executive conclusion

The general method of reconstructing spatial material-budget information from GeV-electron multiple-Coulomb-scattering (MCS) maps is **not new**. Jansen and Schütze demonstrated track-based multiple-scattering tomography (TBMST), using a six-plane MIMOSA26 telescope, position-resolved kink-angle distributions, and sample rotation to form a sinogram and reconstruct a 3D material-budget distribution.

Likewise, X-ray computed tomography has already been used to characterize additively manufactured TPMS and gyroid structures. Therefore this proposal must not claim:
- invention of electron multiple-scattering tomography;
- first use of position-resolved MCS maps;
- that gyroids cannot be characterized by X-ray CT;
- superiority in resolution or accuracy over XCT;
- full 3D reconstruction from one projection.

The potentially distinctive question is narrower:

**Can a constrained single- or sparse-view GeV-electron MCS measurement distinguish a finite, predefined library of nominally material-matched 3D-printed TPMS/gyroid templates—specifically network versus sheet architectures and 4 mm versus 8 mm pitches—using only detector-observable quantities?**

The search found no direct paper matching this exact finite-library, single/sparse-view classification task for printed gyroid TPMS. This is a preliminary search result, not proof of novelty and not a “first-ever” claim.

## 1. Closest prior art: track-based multiple-scattering tomography

**H. Jansen and P. Schütze, “Feasibility of track-based multiple scattering tomography,” Applied Physics Letters 112, 144101 (2018), DOI: 10.1063/1.5005503; preprint arXiv:1709.01009.**

The paper establishes nearly all of the general physical and instrumental foundation:
- GeV-electron tracks reconstructed with a pixel beam telescope before and after the sample.
- A position-resolved variance of the projected kink-angle distributions used as an estimator of the projected material budget.
- Six MIMOSA26 sensor planes and an approximately 1.6 GeV/c electron scenario.
- A structured 6 mm aluminium sample with holes/features, imaged at fixed orientations.
- Multiple sample rotations; 180 angular projections were combined into a sinogram and filtered-back-projected to obtain a 3D material-budget reconstruction.
- The study reports 280 million simulated electrons for its high-statistics demonstration and approximately 50 μm edge resolution at the selected voxel size.

This prior work is highly relevant. It means our six-plane GeV-electron/MCS detector concept and position-binned variance maps are established techniques. Our proposed work must focus on the new *measurement objective and constraints*, not the detector physics method.

## 2. Prior art: XCT characterization of TPMS/gyroid

### Evsevleev et al. (2021)

**“X-ray Computed Tomography Procedures to Quantitatively Characterize the Morphological Features of Triply Periodic Minimal Surface Structures,” Materials 14(11), 3002 (2021), DOI: 10.3390/ma14113002.**

The study uses X-ray computed tomography to characterize additively manufactured sheet-based TPMS, including wall-thickness distributions, orientation effects, defects and surface morphology. The reported effective voxel size is 15.3 μm. Therefore XCT is an established way to inspect internal TPMS morphology; it must not be described as incapable of resolving gyroids.

### Seehanam, Chanchareon and Promoppatum (2023)

**“Assessing the effect of manufacturing defects and non-Newtonian blood model on flow behaviors of additively manufactured Gyroid TPMS structures,” Heliyon 9(5), e15711 (2023), DOI: 10.1016/j.heliyon.2023.e15711.**

Four additively manufactured gyroid samples were characterized by micro-CT and digital microscopy. The study reports a 20 μm CT voxel setting and compares as-built structures with their CAD models. This is another direct precedent for using micro-CT to characterize gyroid geometry and manufacturing deviations.

## 3. What may be distinctive in our experiment

The candidate contribution is a **finite-template discriminability test under constrained beamline resources**, rather than a new tomography algorithm.

The fixed library contains:
1. Network gyroid, 4 mm pitch.
2. Network gyroid, 8 mm pitch.
3. Sheet gyroid, 4 mm pitch.
4. Sheet gyroid, 8 mm pitch.

The intended experiment differs from full TBMST by asking whether a finite set of known template classes can be distinguished with one or a small number of angular views, at a realistic beamline track budget, without attempting unrestricted 3D reconstruction.

The scientific output should be one of:
- a measured/simulated confusion matrix and uncertainty showing the finite classes are distinguishable under the proposed constraints;
- evidence that only some distinctions (for example network vs sheet) are identifiable while pitch is not;
- a negative but useful limit showing that one view is insufficient and quantifying how many additional views/statistics are needed.

All are valid scientific outcomes; success must not be assumed in advance.

## 4. What current results say

The first 1,000-primary-per-class Option 4 simulation gave 2,479 accepted tracks in the beam-contained 14 × 14 mm window. Eight standard per-track classifiers using only incident x/y and reconstructed Δθx/Δθy achieved 24.5–27.2% accuracy against a 25% four-class chance baseline.

This does not test the full spatial-template hypothesis because:
- there is only one independent random seed per class;
- approximately 600 accepted tracks/class are spread across 784 half-millimetre map cells;
- random-event cross-validation does not test generalization to a new beam/Monte Carlo realization;
- a simple per-track classifier is not the same as a multi-cell map-template likelihood.

However, the near-chance result is a genuine warning. It rules out claiming that the current single-track features already identify the gyroids.

## 5. Recommended experimental design decision

Proceed in stages:

**Stage A — single-view spatial-map pilot.** Use at least three independent seeds per class, 10,000 generated primaries per geometry per seed at 2.5 GeV/c, and matched empty controls. Build detector-only maps with robust statistics; record seed-to-seed map variance and between-class separability.

**Stage B — power-informed single-view test.** Increase event counts only if Stage A shows reproducible spatial patterns. Freeze binning, nuisance treatment and map estimators before a held-out seed test.

**Stage C — sparse-angle fallback.** If single-view maps remain near chance, simulate a small number of sample rotations (for example 0°, 45°, 90°, 135°) and test whether sparse-angle template classification improves. This is an extension of known MCS tomography, not a claim to invent it. The experiment must verify that a holder/rotation stage and alignment procedure are feasible at the selected beamline before adopting this as the main proposal.

The 2018 TBMST paper required 180 angular projections for its 3D reconstruction. A four-angle study would be a deliberately limited *finite-template classification* problem, not full tomography. Its performance has to be established in simulation first.

## 6. Claims permitted in a proposal

Defensible:
- “We investigate whether position-resolved GeV-electron scattering data can identify a predefined set of printed gyroid architectures under a limited-view beamline measurement.”
- “We adapt established track-based MCS measurement concepts to a TPMS template-discrimination question.”
- “Our goal is to quantify which architecture/pitch distinctions can be recovered, and under what event-count and alignment constraints.”

Not defensible:
- “We invent electron scattering tomography.”
- “We perform new 3D tomography from one projection.”
- “X-ray CT cannot image gyroid internals.”
- “MCS achieves higher resolution than CT.”
- “Our simulated classes are already distinguishable.” The current classifier pilot is near chance.

## References

1. Jansen, H. & Schütze, P. (2018), Applied Physics Letters 112, 144101. DOI: https://doi.org/10.1063/1.5005503 ; arXiv: https://arxiv.org/abs/1709.01009
2. Evsevleev, S. et al. (2021), Materials 14(11), 3002. DOI: https://doi.org/10.3390/ma14113002
3. Seehanam, S., Chanchareon, W. & Promoppatum, P. (2023), Heliyon 9(5), e15711. DOI: https://doi.org/10.1016/j.heliyon.2023.e15711


## 7. Additional prior art found in the December 2026 update

### ElectronCT — relativistic-electron MCS imaging (2024)

**P. Schütze et al., “electronCT — An Imaging Technique Using Very-high Energy Electrons,” arXiv:2409.20091 (2024).**

This work describes projectional 2D imaging based on multiple Coulomb scattering of very-high-energy electrons (50–250 MeV), with a single detection layer used to determine the beam profile after the sample. It reports experimental measurements at 155 MeV at DESY's ARES linac using a mouse phantom and Timepix3 detectors, and presents both projectional and tomographic reconstructions.

This is another reason not to say that our work is the first electron-MCS imaging method. The distinction we can investigate is the **GeV track-telescope regime with upstream/downstream tracking**, plus a finite predefined TPMS classification task. electronCT uses a different energy range and detection architecture; it does not by itself answer whether our particular four gyroid classes can be separated using a DESY-style track telescope.

### Few-projection XCT of printed TPMS (published June 2026)

**A. Alsheghri, A. Malaekah, A. Alhendawi, M. Tauheed, J. El Bsat, H. Valchanov, V. Brailovski and F. Guibault, “Elastic Registration for Non-Destructive Testing of Additively Manufactured TPMS Lattice Structures,” Journal of Nondestructive Evaluation 45(2), article 52 (published June 2026), DOI: 10.1007/s10921-026-01342-w.**

The abstract describes an elastic-registration framework intended to reduce TPMS CT inspection from hours of scanning to approximately 100–200 seconds by using a few CT projections and deforming a prior CAD model. Its case studies include gyroid-based TPMS architectures.

This makes “few-view reconstruction/classification of gyroids” too broad to claim as novel across imaging modalities. Our question must remain modality- and measurement-specific: whether GeV track-based MCS observables, collected with a limited number of sample orientations, can distinguish a fixed printed-gyroid library under beamline track-count and alignment constraints. We cannot claim that sparse-view TPMS inspection itself is new.

### Revised novelty statement

A suitably cautious statement is:

> “We test whether detector-level track-based multiple-scattering maps from a GeV electron beam can distinguish a predefined set of nominally material-matched 3D-printed gyroid TPMS templates under a single- or limited-view measurement protocol. The work adapts established MCS imaging and track-telescope techniques to a constrained finite-template discrimination problem; it does not propose a new general tomography method.”

The current detector-only single-track pilot is near the four-class chance baseline. The spatial-map and multi-seed test must demonstrate reproducible above-chance performance before the proposal can claim that the chosen measurement protocol is effective.

## Additional references

4. Schütze, P. et al. (2024), “electronCT — An Imaging Technique Using Very-high Energy Electrons,” arXiv:2409.20091. https://arxiv.org/abs/2409.20091
5. Alsheghri, A. et al. (2026), “Elastic Registration for Non-Destructive Testing of Additively Manufactured TPMS Lattice Structures,” Journal of Nondestructive Evaluation 45(2), 52, published June 2026. https://doi.org/10.1007/s10921-026-01342-w
