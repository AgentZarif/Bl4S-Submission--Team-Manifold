# Prior art and novelty boundary — GeV-electron scattering maps for gyroid classification

**Research review date:** 2 December 2026  
**Project:** fixed-view GeV-electron multiple-scattering classification of a finite library of 3D-printed gyroid coupons  
**Status:** targeted literature review; not a systematic review or proof of novelty

## Executive conclusion

The broad measurement principle is **not new**.

Jansen and Schütze's 2018 paper, *Feasibility of track-based multiple scattering tomography* (Applied Physics Letters 112, 144101; DOI 10.1063/1.5005503), already demonstrated a GeV-electron beam and pixel beam telescope for mapping position-resolved multiple-scattering angle distributions. It used scattering-angle variance as a local material-budget estimator and reconstructed 3D structured objects by repeating measurements at different sample rotation angles. Its methods include upstream/downstream triplet tracking, a six-plane telescope and position-resolved variance maps. Therefore this project must not claim to invent track-based MCS tomography, position-resolved scattering maps, or electron-based 3D material-budget imaging.

The potentially defensible contribution is much narrower:

> **A controlled, fixed-orientation, single-view classification test of a finite library of nominally areal-density-matched 3D-printed gyroid architecture/pitch variants using GeV-electron track-based multiple-scattering maps, with detector-only features and independent seed validation.**

This is a proposed *application-specific classification/information-content study*, not a new tomography modality. The novelty claim remains provisional until a broader, documented literature search confirms that no equivalent finite-library TPMS/gyroid classification experiment already exists.

## 1. Directly relevant prior art: GeV track-based MCS tomography

**Jansen, H. & Schütze, P. (2018). “Feasibility of track-based multiple scattering tomography.” Applied Physics Letters 112, 144101. DOI: https://doi.org/10.1063/1.5005503. Preprint: https://arxiv.org/abs/1709.01009.**

The paper proposes and studies a GeV-range electron technique in which the incoming and outgoing trajectories are measured by a pixel telescope. The effective kink angle between upstream and downstream tracks is reconstructed; local angular-distribution variance is used as an estimator of projected material budget. Their position-resolved maps are then combined over sample rotation angles to construct sinograms and perform inverse-Radon reconstruction.

Relevant details:
- A simulated 1.6 GeV/c electron beam and EUDET-type six-plane MIMOSA-26 telescope were used.
- The cited sensor intrinsic resolution was about 3.24 μm; the track resolution at the sample was reported as approximately 2.0 ± 0.1 μm for the example.
- The study investigated a structured 6 mm aluminium cube with cut-outs and holes, and also a lead sample in simulations.
- The paper reports position-resolved angular-variance images at a fixed sample angle, with examples of structured features visible in the 2D projection.
- For a full 3D reconstruction, the sample is measured at multiple rotation angles. The paper explicitly constructs the sinogram from the rotated projections.
- The authors discuss combining projected x/y kink information and note that tail/acceptance cuts can affect estimators; the mean-square kink angle was more uniform than a direct RMS estimate in some circumstances.

**Consequence for this project:** the existence of a position-resolved scattering map at one fixed orientation is also prior art. The distinction cannot be “we are the first to make a single-view map.” The question must concern whether *patterns in those maps can classify a particular controlled gyroid library* at a fixed view, when gross material quantity is deliberately made similar.

## 2. Related electron-scattering imaging: electronCT

**Schütze, P. et al. (2024). “electronCT — an imaging technique using very-high energy electrons.” Frontiers in Physics 12 (5 November 2024). DOI: https://doi.org/10.3389/fphy.2024.1454854.**

This is a related but distinct electron-scattering imaging approach. It uses a pencil beam in the 50–250 MeV range and a single downstream detection layer to measure beam-profile widening after the sample. The sample or beam is rastered for projectional images; 3D tomography requires projections at different impact angles. The paper reports measurements at 155 MeV with a mouse phantom and a Timepix3 detector.

The paper identifies relevant design constraints:
- beam size and beam widening limit spatial resolution;
- scan step size and sample/beam motion affect total measurement time;
- beam stability and profile registration matter;
- moving the sample across a fixed beam requires a positioning system; alternatively, the beam can be steered, which can require synchronizing detector position or a larger detector.

**Consequence for this project:** electronCT is prior art for MCS-based projectional imaging and multi-angle reconstruction, but it is not the same instrument concept as GeV track-based MCS with upstream/downstream tracking. Do not conflate the two methods. It reinforces that beam profile, sample registration, and scan geometry are genuine experimental nuisance variables.

## 3. Directly relevant gyroid/TPMS characterization by X-ray CT

### 3.1 Multi-length-scale CT of printed gyroids

**Johnson, T. F. et al. (2023). “Evaluating 3D-printed bioseparation structures using multi-length scale tomography.” Analytical and Bioanalytical Chemistry. DOI: https://doi.org/10.1007/s00216-023-04866-6.**

The study applies X-ray CT to 3D-printed gyroid structures and uses multiple imaging scales to compare manufactured structures to CAD, inspect features and characterize material/void morphology. It reports whole-sample voxel/pixel scales down to about 5 μm and interior imaging around 2 μm, along with smaller-scale imaging for the porous material phase.

**Consequence:** ordinary X-ray CT has already been used to inspect printed gyroid geometry and manufacturing fidelity. This project must not claim that electron MCS is inherently higher resolution, cheaper, faster, or superior to micro-CT without a controlled head-to-head benchmark and a well-defined use case.

### 3.2 New TPMS manufacturing/quality paper (published 1 December 2026)

**Anders, D. et al. (2026). “Additive manufacturing of TPMS structures: integrating geometric modeling, fabrication and quality assessment across the digital workflow.” The International Journal of Advanced Manufacturing Technology. Published 1 December 2026. DOI: https://doi.org/10.1007/s00170-026-19632-y.**

This newly published paper connects implicit TPMS design and mesh generation with fabrication and post-build quality assessment. It studies Primitive, Diamond, Gyroid, I-WP and FK-S structures made by LPBF in AlSi10Mg, using CT with an 11 μm voxel size, metallographic sections, SEM and surface measurements. It highlights that even structures with the same nominal wall thickness can have different calculated relative densities; CT segmentation thresholds also influence defect estimates.

**Consequence:** this is especially relevant to our coupon-control design. It underlines that nominal CAD similarity or equal nominal wall thickness does not guarantee matched as-built material fraction. Our four PLA coupons must be described as **nominally** material matched until measured. Their masses and actual areal densities must be checked if fabricated.

## 4. What is and is not a defensible novelty claim

| Claim | Status | Reason |
|---|---|---|
| “We invent GeV-electron MCS tomography.” | **Not defensible** | TBMST was published in 2018. |
| “We are first to produce position-resolved scattering maps.” | **Not defensible** | Position-resolved angular variance maps are central to TBMST. |
| “A single fixed-view map is a full 3D reconstruction.” | **Not defensible** | One view supplies a projection; the cited TBMST/electronCT work uses varying angles for 3D tomography. |
| “We outperform X-ray CT.” | **Not defensible** | No matched head-to-head comparison; X-ray CT is already used for printed gyroids/TPMS. |
| “We test fixed-view detector-only classification of four near-density-matched gyroid architecture/pitch classes.” | **Potentially defensible, still to be checked** | This is narrower and appears different from the core aims of the directly reviewed works, but an exhaustive novelty review has not been completed. |
| “The Stage-A pilot proves classification works.” | **Not defensible** | Only three seeds; 11/12 exploratory template assignments at 1 mm, with sheet-4 mm confused as network-8 mm once. |
| “The project studies how much architecture information is present in a single-view MCS map, including failure/degeneracy boundaries.” | **Best current framing** | It is testable, honest about the limitations of one projection, and consistent with the measured/validated analysis plan. |

## 5. The scientific question should be narrowed

The strongest current wording is:

> **How much information about gyroid architecture and unit-cell pitch is retained in a single-view, position-resolved GeV-electron multiple-scattering map when the candidate printed structures are designed to have similar material quantity?**

This is more scientifically precise than “Can we image the inside of a gyroid?” The experiment is not reconstructing an arbitrary 3D object. It is asking whether the 2D projected scattering response carries enough repeatable information to distinguish a specified finite class library.

The four classes are:
1. network gyroid, 4 mm pitch;
2. network gyroid, 8 mm pitch;
3. sheet gyroid, 4 mm pitch;
4. sheet gyroid, 8 mm pitch.

The Stage-A result suggests a candidate signal at 1 mm binning, but the main confusion is sheet-4 mm versus network-8 mm. It is scientifically valuable if Stage B shows that certain class pairs are fundamentally confusable in one projection. A well-supported negative or restricted result is better than claiming a general 3D-imaging breakthrough.

## 6. What must be checked next

1. **Broader systematic search:** search Scopus/Web of Science/Google Scholar, arXiv, DESY PUBDB, and conference proceedings for electron MCS or track-based scattering classification of TPMS/gyroid/lattice/porous structures. The present search is targeted, not exhaustive.
2. **Check 2018 TBMST data and paper details:** determine exactly how single-angle structured-object projections are formed and compare their observables/resolution/statistics with our proposed class maps.
3. **Check printed gyroid CT literature:** map what micro-CT already resolves at our 4–8 mm pitch and expected wall thickness. This will set a realistic complementary use case rather than claiming replacement.
4. **Stage-B independent validation:** use new seed groups only, freeze maps, template metric, 1 mm scale, registration method and test thresholds before opening the final test set.
5. **As-built density control:** if selected, weigh all coupons, measure thickness/dimensions and calculate areal density; do not rely on nominal CAD volume fraction.
6. **Experimental constraints:** verify DESY beam telescope geometry, material budget, beam spot/divergence, sample holder and positioning/rotation feasibility before writing the final protocol.

## References

1. Jansen, H. & Schütze, P. (2018), *Applied Physics Letters* 112, 144101. DOI 10.1063/1.5005503. https://arxiv.org/abs/1709.01009
2. Schütze, P. et al. (2024), *Frontiers in Physics* 12, 1454854. DOI 10.3389/fphy.2024.1454854. https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2024.1454854/full
3. Johnson, T. F. et al. (2023), *Analytical and Bioanalytical Chemistry*. DOI 10.1007/s00216-023-04866-6. https://link.springer.com/article/10.1007/s00216-023-04866-6
4. Anders, D. et al. (2026), *The International Journal of Advanced Manufacturing Technology*, published 1 December 2026. DOI 10.1007/s00170-026-19632-y. https://link.springer.com/article/10.1007/s00170-026-19632-y
