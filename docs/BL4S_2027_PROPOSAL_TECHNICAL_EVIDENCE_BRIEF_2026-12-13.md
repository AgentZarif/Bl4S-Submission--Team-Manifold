# BL4S 2027 gyroid experiment — proposal technical evidence brief

**Snapshot:** 13 December 2026  
**Audience:** Team Manifold students and coaches  
**Status:** technical reference and decision aid only. This is not proposal prose. Students must independently formulate and write the actual BL4S submission.

## 1. Working scientific question

**Can a position-resolved GeV-electron multiple-scattering measurement reproducibly distinguish the four supplied gyroid specimens? In particular, are network-labelled versus sheet-labelled response differences, and any 4 mm versus 8 mm pitch effect, larger than run-to-run variability and robust to measured specimen mass/areal-density differences?**

The four predefined designs are network 4 mm, network 8 mm, sheet 4 mm and sheet 8 mm. The 2×2 labels define the specimens being compared; they do not by themselves isolate a pure architecture effect because the supplied CAD solid fractions are not fully matched.

Do not frame the work as a new invention of multiple-scattering tomography, unrestricted 3D reconstruction from one view, or a demonstrated four-class classifier. The current evidence does not support those claims.

## 2. Physical measurement chain

1. Reconstruct an incoming track from the upstream telescope planes and an outgoing track from the downstream planes.
2. Calculate projected scattering deflections, for example
   `Δθx = θx,out − θx,in` and `Δθy = θy,out − θy,in`.
3. Bin tracks by their reconstructed incident position at the sample.
4. In each spatial cell, summarize the scattering-angle distribution with robust statistics.
5. Compare each sample run with matched empty-holder/reference runs.
6. Compare the resulting sample maps across independent run blocks and predefined sample pairs.

The physical basis is multiple Coulomb scattering: the angular spread depends on the material traversed, including its radiation-length fraction. A gyroid changes the spatial distribution of material encountered by incident tracks. The telescope measures track positions and directions; it does **not** directly measure CAD chord counts, genus, Betti numbers, or internal topology.

The Highland expression is a useful first-order scale estimate for multiple scattering,
`θ₀ ≈ (13.6 MeV)/(βpc) √(x/X₀) [1 + 0.038 ln(x/X₀)]`,
but the detailed electron transport and detector response must be simulated with an appropriate transport model. Do not use the expression as a substitute for Geant4 or facility confirmation.

## 3. Candidate observables and statistical unit

Candidate position-resolved observables from detector hits:

- Central-68% half-width of `Δθx` and `Δθy` in each cell.
- Robust MAD-based scale of the projected deflections.
- Median radial deflection `sqrt(Δθx² + Δθy²)`.
- Supporting covariance quantities from reconstructed track displacements and angles.

The candidate primary response is the two-component matched-reference contrast in whole-window central-68% half-widths:
- `W68_x = [Q84(Δθx) − Q16(Δθx)]/2`;
- `W68_y = [Q84(Δθy) − Q16(Δθy)]/2`;
- for each coupon run, subtract the mean of the pre- and post-block empty-reference widths to obtain `δW68_x` and `δW68_y`, using the same block reference for all four coupons.

Estimate the network-versus-sheet architecture contrast by averaging sheet-minus-network differences over both pitches, separately in x and y. Treat the 4 mm-versus-8 mm pitch contrast as secondary and the architecture-by-pitch interaction as exploratory. This is a directly measured target-versus-empty width contrast, not a deconvolved material-only variance. Position-resolved maps remain secondary because sheet-4 map repeatability is weak. The exact contrast definitions are in the [provisional measurement protocol](BL4S_2027_PROVISIONAL_EXPERIMENT_PROTOCOL_2026-12-13.md).

The archived Stage-B validation cohort provides a post-hoc secondary check of the training-selected architecture contrast: sheet-minus-network central-68 width was positive in both axes in all three validation seed groups (mean +0.03189 mrad in x and +0.03039 mrad in y). The pitch contrast remained unclear. This was not prospectively preregistered and uses only three independent Monte Carlo groups; it is not physical confirmation or a new validation of four-class classification. Students must select and predeclare the endpoint for any future independent physical data collection.

**Independent run blocks are the unit for uncertainty and validation.** Tracks within one run share beam, alignment, detector and simulation conditions; they are not independent experimental replicates. Use matched empty references, repeated sample runs, and run-level or seed-group-level uncertainty. Report pairwise differences and uncertainty, not only a single four-class accuracy.

A scientifically valid null result is that one or more sample pairs cannot be separated beyond run-to-run variability at the available exposure.

## 4. What the current evidence actually establishes

### Geometry and CAD

- Four finite STL meshes are available and passed the documented mesh-integrity/topology audit over the tested tolerance range.
- Straight-ray CAD calculations report similar mean material path lengths (about 7.63–7.72 mm) but different disconnected-chord statistics.
- These are properties of the supplied CAD models, not detector observables and not physical coupon measurements.
- The idealized CAD solid fractions are 0.499399 (network-4), 0.499422 (network-8), 0.503133 (sheet-4) and 0.500190 (sheet-8), under the documented model. Averaged across pitches, sheet is +0.4508% relative to network; at 4 mm the sheet/network difference is +0.7478%, while at 8 mm it is +0.1538%. The pitch difference is also asymmetric: sheet-4 is +0.5884% relative to sheet-8, while the network pitch values differ by only −0.0047%. These are CAD estimates, not measured physical masses.

This creates a material-volume confound aligned with the architecture, pitch and interaction factors. With only four design cells, the saturated 2×2 factorial has no independent design-level degrees of freedom left to separate an additional solid-fraction covariate from the factor contrasts. Repeated beam runs quantify measurement variability but do not create new independent geometries. The safest current interpretation is therefore a finite-specimen response contrast, not a causal pure-architecture effect. See the [CAD solid-fraction confound audit](../GYROID_GEANT4_BENCHMARK_v2/reports/CAD_SOLID_FRACTION_FACTOR_CONFOUND_AUDIT_2026-12-13.md).

### Geant4 Stage-B detector-only study

The Stage-B scenario used Geant4 11.4.3, EM Option 4, 3.2 GeV/c electrons, a Gaussian beam assumption, six 50 μm silicon planes at z = −75, −50, −25, +25, +50 and +75 mm, 20 × 10 mm² active area, 3 μm hit smearing, a fixed 16 × 8 mm² analysis window and 1 mm cells. It requested 40 runs × 20,000 primaries = 800,000 primaries.

The classifier was restricted to six-plane tracker hits. It did not use Geant4 truth path or target identity as features.

The new public GyroidMCS blocked-factorial API was then exercised against the actual five-seed Stage-B training bank. It reconstructed all 25 hit CSVs from `event`, `plane`, `x_mm` and `y_mm` and reproduced the balanced architecture contrast: +0.026314 mrad (x; nominal 95% t interval [+0.018556,+0.034072]) and +0.029523 mrad (y; [+0.021857,+0.037188]). Pitch and architecture-by-pitch intervals included zero. The archive has only one empty run per seed, so the same empty run was passed into both pre/post slots solely for this software reproduction; this does **not** test empty-reference drift. The independent experimental protocol still requires genuinely separate pre/post empty runs. The validation directory was deleted before this workflow; no validation or sealed final-test data were loaded. See the [public API reproduction report](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_GYROIDMCS_FACTORIAL_API_REPRODUCTION_2026-12-13.md), workflow [49082023076](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082023076).

**A training-only event-budget audit resampled the detector-hit-derived tracks within each of the five development seed groups. It estimates the finite-track sampling SD of the balanced architecture contrast at 0.00676 mrad (x) and 0.00644 mrad (y) for 10,000 accepted reconstructed complete six-plane tracks inside the fixed 16 × 8 mm² incoming-intercept window per coupon run, falling to 0.00480 and 0.00514 mrad at 18,000 tracks. This supports 10,000 as a provisional initial planning target, with 18,000 as a higher-statistics option, but does not include real beam/detector/print systematics. See the [event-budget audit](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_EVENT_BUDGET_AUDIT_2026-12-13.md).

The public GyroidMCS blocked-factorial API was also run against the three historical Stage-B validation seed groups. It reproduced the separate fixed-contrast review to rounding: architecture x +0.031888 mrad (95% nominal t interval [+0.015400,+0.048377]) and y +0.030386 mrad ([+0.022212,+0.038561]); pitch intervals included zero. All 15 hit CSVs were hashed. The training directory was deleted before execution and no final-test data were read. This is post-hoc software reproduction of an already-used cohort; one archived empty run was duplicated into the API's pre/post slots and cannot estimate drift. See the [validation factorial API reproduction](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_VALIDATION_ARCHITECTURE_PITCH_REVIEW_2026-12-13.md), workflow [49082739032](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49082739032).

The Stage-B validation gate failed:** 10/12 overall, but sheet-4 mm recall was 1/3. Both sheet-4 errors were assigned to network-8 mm. The ten-seed final-test phase was not run and must remain sealed.

The new five-seed training-only audit found that the frozen seven-feature template method identifies sheet-4 mm in only 1/5 leave-one-seed-group-out folds. The public API's mean pair-level cross-seed spatial-map correlation across seven features was -0.017 for sheet-4, compared with 0.527 for network-4 and 0.607 for network-8. All five maps per geometry had complete 128/128 cell coverage. This indicates poor repeatability of the current sheet-4 map representation in the development bank; it does not establish the physical cause or prove that the printed sample is intrinsically indistinguishable.

A separate training-only factor-effects audit found a potentially useful, but still exploratory, signal in whole-window target-minus-empty scattering widths. Grouped leave-one-seed-out checks classified network versus sheet architecture in 20/20 run records using the two central-68% projected-width features; pitch classification within network was 4/10 and within sheet was 5/10. The paired sheet-minus-network central-68 width difference was positive in both projections for all five seed groups (mean +0.0263 mrad in x and +0.0295 mrad in y). The feature sets were selected after inspecting the development bank, so these results are hypothesis-generating only—not independent validation. The corresponding [training factor-effects audit](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_FACTOR_EFFECTS_AUDIT_2026-12-13.md) records the method and limitations.

A separate, fixed, no-refit factor contrast was then evaluated on the three archived Stage-B validation seed groups. The matched-reference central-68 sheet-minus-network contrast remained positive in all three groups and both axes: x mean +0.03189 mrad (nominal t interval [0.01540, 0.04838]); y mean +0.03039 mrad (nominal t interval [0.02221, 0.03856]). The pitch contrast intervals included zero. This is a post-hoc secondary review of the already-used Stage-B validation cohort—not prospective preregistration, new physical validation, or a successful four-class result. See [Stage-B validation architecture/pitch review](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_VALIDATION_ARCHITECTURE_PITCH_REVIEW_2026-12-13.md) and workflow [49078211887](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078211887).

A separate **Geant4 truth-path mechanism diagnostic** on the same five training seed groups found that mean target path lengths are similar across designs (about 7.99–8.08 mm), but the distributions differ: zero-material-path fractions were 7.61% and 9.25% for network-4 and network-8, versus 0.45% and 0.81% for sheet-4 and sheet-8. The sheet designs also had higher median hit-reconstructed radial deflection (about 0.721 mrad versus 0.677 mrad for network designs). This suggests a possible mechanism: the sheet architecture yields a more consistently nonzero material path in the simulation, changing the ensemble scattering response even when mean path is similar. The event-level correlation between path truth and reconstructed radial deflection is weak (0.09–0.19), so this is not a deterministic or causal explanation. **target_path_mm is Geant4 truth, not a detector observable**, and was not used by any classifier. See [training truth-path mechanism diagnostic](../GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_TRUTH_PATH_MECHANISM_2026-12-13.md), reproduced in CI workflow [49078602470](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078602470).

The Stage-B run was marked failed after its analysis JSON had been written because a console-summary step used the wrong dictionary path. The recovered artifact has been audited post hoc; its original in-campaign manifest was not produced. Future campaigns must write manifests and hashes during the campaign, before evaluation.

### View selection

The earlier reported 38.6% two-view improvement was withdrawn because the comparison did not hold total exposure fixed. The corrected equal-total-exposure CAD screen selected normal incidence alone among the seven tested views. No detector-level oblique-view gain has been demonstrated. Keep the primary proposal simple: normal incidence, unless a facility-approved rotation plan is independently validated.

## 5. Literature boundary and defensible novelty scope

The general use of GeV-electron multiple scattering and tracking telescopes for material imaging is established prior art. Jansen and Schütze (2018) demonstrated track-based multiple-scattering tomography with a six-plane pixel telescope and multiple angular projections. Schütze et al. (2024) describe electronCT using very-high-energy electrons and projection/tomographic imaging. X-ray CT and micro-CT have also been used to characterize additively manufactured TPMS and gyroid structures.

Therefore do not claim:
- invention of electron multiple-scattering tomography;
- first use of position-resolved MCS maps;
- that XCT cannot inspect gyroid internals;
- higher resolution or accuracy than XCT;
- full 3D reconstruction from one projection;
- validated four-class identification.

The preliminary novelty scope is narrower: a constrained-view measurement study testing whether architecture produces a reproducible scattering-width effect, and whether pitch adds a resolvable effect, under realistic beam-time and run-to-run constraints. This is a candidate distinction, not proof of a first-ever result.

Key references:
1. H. Jansen and P. Schütze, “Feasibility of track-based multiple scattering tomography,” Applied Physics Letters 112, 144101 (2018), DOI: 10.1063/1.5005503; arXiv:1709.01009.
2. P. Schütze et al., “electronCT — An Imaging Technique Using Very-high Energy Electrons,” arXiv:2409.20091 (2024).
3. S. Evsevleev et al., “X-ray Computed Tomography Procedures to Quantitatively Characterize the Morphological Features of Triply Periodic Minimal Surface Structures,” Materials 14(11), 3002 (2021), DOI: 10.3390/ma14113002.
4. S. Seehanam, S. Chanchareon and P. Promoppatum, “Assessing the effect of manufacturing defects and non-Newtonian blood model on flow behaviors of additively manufactured Gyroid TPMS structures,” Heliyon 9(5), e15711 (2023), DOI: 10.1016/j.heliyon.2023.e15711.

## 6. Facility fit and non-transferable assumptions

### ELSA — closest match to the current model

The official 2027 guide lists a 0.8–3.2 GeV electron beam and the six-plane ANEMONE telescope (six Mimosa26 planes, 18.4 μm pitch, few-μm tracking resolution, 2 × 1 cm² active area). The 3.2 GeV/c six-plane simulation is therefore closest to ELSA.

Open constraints: 115 μs rolling shutter, unique usable six-plane track rate, trigger association, beam profile/divergence at the sample, exact plane positions, 16 × 16 × 16 mm³ coupon mounting versus 20 × 10 mm² telescope active area, material approval and sample-holder clearance.

### DESY — also a high-energy telescope candidate

The main 2027 Beams & Detectors guide lists 1–6 GeV/c electron or positron beams and confirms beam-telescope availability. It describes silicon pixel planes with few-μm tracking resolution and a typical six-plane arrangement. DESY is a plausible alternative, but the exact telescope configuration, beam profile, event rate and readout constraints for this experiment must be confirmed. The separate simplified DESY feasibility-prompt link has rendered a work-in-progress image; use the main official Beams & Detectors guide for the general published parameters.

### CLEAR — requires a redesign

CLEAR provides 60–220 MeV/c electrons. Its listed detector set includes TimePix3, scintillators, lead-glass calorimeters and YAG/cameras, not the ELSA ANEMONE telescope. The present six-plane GeV analysis cannot be transferred unchanged. A CLEAR assignment would require a new measurement concept and new low-energy transport/validation.

BL4S organisers allocate winning teams to the facility that best matches their proposal. Do not claim that the team can choose ELSA or DESY.

## 7. Physical samples and controls still required

Before calling the samples material-matched:

- Obtain the actual four printed coupons.
- Decide whether the scientific aim is a finite-specimen comparison using the supplied designs or a causal architecture test requiring mass-matched CAD designs. The existing four solid fractions are not fully matched; see the CAD confound audit.
- Measure mass and external dimensions for each coupon.
- Record filament manufacturer/type, SDS/TDS, additives, support material, adhesives/coatings and print settings.
- Record print orientation and any post-processing.
- Document the sample holder and the actual illuminated/analysed region.
- Estimate the uncertainty in areal density and explain how residual mass differences enter the analysis.

Recommended controls to discuss with the facility:
- empty holder / empty beam reference before and after sample groups;
- repeated runs per sample;
- interleaved or randomized sample order to expose beam drift;
- alignment and beam-position monitoring;
- track efficiency, trigger rate, dead time and data-quality checks.

Do not propose multiple angles or sample rotation as a requirement until the relevant facility confirms a suitable rotation and alignment method. The current evidence supports normal incidence as the simplest baseline.

## 8. Critical facility questions

The team should send the facility/BL4S contact a short, technically specific enquiry covering:

1. Which assigned-site telescope configuration is available, including exact plane positions, active area, resolution, efficiency and readout?
2. What is the sustainable rate of unique complete tracks after trigger, shutter and DAQ constraints?
3. What beam momentum, momentum spread, transverse profile and divergence should be assumed at the sample?
4. Can the actual coupon be mounted while measuring the proposed central region?
5. What sample holder, alignment method, translation precision and clearance are available?
6. Is the exact polymer formulation, including all additives and support materials, acceptable?
7. Which data formats and analysis tools will be available to students during beam time?

## 9. BL4S submission requirements and authorship

- Written experiment proposal: up to 1,000 words. The form accepts a 10% margin (up to 1,100), but the team should target the stated 1,000-word limit.
- The written proposal must cover motivation to participate and choose the topic, the experiment idea and how the beam will be used, and what the team hopes to take away. The official guidelines do not prescribe a word allocation among these elements.
- The submission form requests a separate short summary of about 50 words.
- Optional: a science-education/outreach activity (up to 200 words), describing something the team has already organised or plans to organise in its community, and a one-minute video. The written proposal alone is judged for the beam-time invitation.
- Evaluation criteria: feasibility, scientific method, experiment motivation, motivation to participate, and creativity.
- A team needs at least five students and an adult coach to be eligible to win the beam-time invitation; the organisers assign the facility.
- BL4S permits transparent AI use for brainstorming and feasibility checking, but explicitly says not to use AI to write or generate the proposal. The current FAQ says AI use must be clearly indicated in the submission. Students must understand and author the submission themselves.

Official sources:
- Proposal guidelines: https://beamlineforschools.cern/proposal-submission/
- 2027 submission form: https://beamlineforschools.cern/registration-2027/
- Experiment feasibility guides: https://beamlineforschools.cern/experiment-feasibility/
- 2027 Beams & Detectors: https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf
- FAQs: https://beamlineforschools.cern/faqs/

## 10. Internal decision gate before the students draft

The team should be able to answer, in their own words:

- What physical quantity does the telescope measure?
- Why should gyroid architecture affect the measured scattering distribution?
- Which pairwise distinction is the most important scientific target?
- What is the predeclared primary observable?
- What constitutes a successful measurement, and what would a meaningful null result be?
- How many complete tracks are needed, based on run-level precision rather than a guessed beam rate?
- Which facility configuration is actually compatible?
- What physical sample and material facts remain unverified?

This brief is a technical evidence pack. It is not a draft, template, or substitute for the students' own proposal.
