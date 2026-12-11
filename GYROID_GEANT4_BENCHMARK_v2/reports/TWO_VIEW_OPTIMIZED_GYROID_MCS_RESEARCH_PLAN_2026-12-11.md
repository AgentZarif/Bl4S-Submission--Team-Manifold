# Two-view, worst-case-optimized MCS fingerprints for finite gyroid architectures

**Date:** 11 December 2026  
**Evidence level:** CAD screening complete; detector-level oblique-view validation not yet performed.  
**No new Geant4 transport, Stage-C validation, STL changes, or sealed-final-test access was used in this work.**

## 1. Proposed project direction

**Working title:** *Two-view optimized multiple-scattering fingerprints for material-matched gyroid architectures*

**Research question**

> Can a deliberately selected pair of electron-beam incidence views distinguish finite, nominally material-matched gyroid architectures more reliably than a conventional single normal-incidence view, using only tracker-hit measurements?

The proposal is to develop an **MCS-view planner**. It searches for a small set of sample orientations that maximizes the worst-case separation among the four target geometries. The physical measurement would use the six-plane tracker to reconstruct per-view scattering maps from hits only.

This is not a claim that the detector directly measures genus or that multi-angle MCS tomography is new. It is a targeted experimental-design question for a finite library of TPMS/gyroid architectures.

## 2. What the actual STL audit established

The four supplied finite STL boundary meshes were audited over vertex-welding tolerances from 10^-7 to 10^-4 mm. Each mesh is one connected, closed, consistently oriented boundary 2-manifold, with zero boundary edges, non-manifold edges, orientation mismatches, or degenerate faces after welding.

| Geometry | Euler characteristic | Boundary genus |
|---|---:|---:|
| Network 4 mm | −488 | 245 |
| Network 8 mm | −52 | 27 |
| Sheet 4 mm | −978 | 490 |
| Sheet 8 mm | −106 | 54 |

These are invariants of the **finite triangulated boundary surfaces**. They are not the phase-specific volumetric Betti numbers of the solid and void, and they are not detector observables.

Full audit: [ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md](./ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md).

## 3. A geometry-level signal despite similar total material paths

A CAD-only common-ray calculation used two independent 10,000-ray beam ensembles. Average total material paths were close (about 7.63–7.72 mm), but average disconnected solid-chord counts differed:

| Geometry | Mean total path (mm) | Mean chord count |
|---|---:|---:|
| Network 4 mm | 7.6337 | 3.6797 |
| Network 8 mm | 7.7223 | 1.9996 |
| Sheet 4 mm | 7.6943 | 6.0684 |
| Sheet 8 mm | 7.6747 | 3.1061 |

The sheet-4 minus network-4 mean chord-count contrast is about +2.39, while their mean path difference is about +0.061 mm. This is a real distinction in how the same beam ensemble intersects the finite CAD solids. It does not prove that the detector can count internal material chords.

The same CAD calculation evaluated Fermi–Eyges-type geometric path moments A0 = integral ds, A1 = integral (s_exit−s)ds, and A2 = integral (s_exit−s)^2ds. The mean moments were relatively close across classes, so the simple chord-multiplicity difference—not a dramatic difference in the first two global depth moments—is the main geometric lead.

## 4. Detector-only check: topology is not yet directly observable

A separate post-processing workflow reconstructed upstream/downstream tracks from the archived 3.2 GeV/c Geant4 pilot using only the hit columns event, plane, x_mm, and y_mm. It formed target-minus-empty maps of exit-position variance, exit-position/angle covariance, and angular variance, and compared them with independent CAD maps.

The strongest absolute pooled spatial Spearman association between a detector covariance map and CAD A0, A1, A2 was:

| Geometry | Maximum absolute Spearman rho against an A-moment map |
|---|---:|
| Network 4 mm | 0.662 |
| Network 8 mm | 0.682 |
| Sheet 4 mm | 0.148 |
| Sheet 8 mm | 0.364 |

The corresponding maximum absolute correlations against CAD chord-count maps were 0.379, 0.213, 0.175, and 0.186 respectively.

These are exploratory associations over approximately 121–124 spatial cells, pooled equally over only three detector seed groups. Cells are spatially dependent, so these coefficients are descriptive—not independent-cell significance tests, causal evidence, or classification performance. In particular, the sheet-4 response remains poorly explained by the simple CAD moments, and the detector data do **not** currently support a claim that chord multiplicity or genus is directly measured.

Reproducible hit-only analysis: [compare_hit_only_axial_covariance.py](../postprocessing/compare_hit_only_axial_covariance.py). Workflow: [hit-only-axial-covariance.yml](../../.github/workflows/hit-only-axial-covariance.yml).

## 5. CAD-only incidence-angle and two-view result

A new CAD ray-tracing scan used the same nominal ELSA-like Gaussian phase space and the four actual STLs. It tested seven sample orientations: normal incidence, ±25° tilts about x and y, and two diagonal tilts. For each geometry and orientation it traced 5,000 rays on a selection seed and 5,000 rays on an independent held-out seed, using the same generated phase-space ensemble across the four geometries at each view.

For every geometry pair, a screening distance combines the empirical one-dimensional Wasserstein distances in total material path and chord count, each normalized by the pair's pooled standard deviation. The single-view objective is the minimum of the six pairwise combined distances.

**Single-view result:** normal incidence was best on the training seed and remained best among the seven individual views on the held-out seed. Thus a single oblique view was not a better robust choice in this coarse grid.

**Two-view result:** evaluating all view pairs on the training seed selected:
- normal incidence: (0°, 0°);
- a sample tilt of +25° about the x-axis: (25°, 0°).

That view pair was frozen and evaluated on the held-out CAD ray seed:

| Held-out score | Normal view only | Selected two-view pair |
|---|---:|---:|
| Minimum pairwise distance | 0.8549 | 1.1850 |
| Mean pairwise distance | 1.1763 | 1.7685 |

The held-out worst-pair distance increased by **38.6%**. All six geometry-pair distances increased, by factors of approximately 1.39–1.56. The hardest pair remains network-4 versus sheet-8.

This is the strongest new design result so far, but the score is a **heuristic CAD separability metric**. It is not classifier accuracy, ROC-AUC, detector resolution, or evidence that physical MCS measurements improve by 38.6%. The angle grid is small and the held-out evaluation uses one independent CAD seed only.

Reproducibility:
- Single-angle CAD scan: [Actions run 48790794767](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48790794767), artifact ID 16524204599.
- Held-out two-view selection: [Actions run 48791499151](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48791499151), artifact ID 16526062234.
- Code: [scan_gyroid_incidence_angles.py](../analysis/scan_gyroid_incidence_angles.py), [evaluate_gyroid_view_combinations.py](../analysis/evaluate_gyroid_view_combinations.py).

## 6. Novelty boundary and literature already checked

The project must not claim to invent:
- track-based GeV-electron multiple-scattering tomography;
- position-resolved scattering maps;
- multiple-angle tomography;
- Fermi–Eyges covariance or raw-hit covariance analysis;
- generic topology–transport relationships in TPMS materials.

Relevant prior work:
- Jansen & Schütze, *Feasibility of track-based multiple scattering tomography*, *Applied Physics Letters* 112, 144101 (2018), DOI: [10.1063/1.5005503](https://doi.org/10.1063/1.5005503). Their work used position-resolved angular-variance estimates and multiple sample rotation angles for reconstruction.
- Schütze et al., *electronCT – An Imaging Technique Using Very-high Energy Electrons* (2024), [Frontiers in Physics](https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2024.1454854/full).
- Zhao et al., *Raw-Hit Muon Tomography: A Measurement-Domain Formulation for Cosmic-Ray Muon Imaging* (2026), [arXiv:2606.20180](https://arxiv.org/abs/2606.20180), which already develops raw-hit and Fermi–Eyges covariance ideas in a different particle and imaging regime.
- *Sub-Unit-Cell Logic Governs Transport in TPMS Architectures* (2026), [Advanced Science](https://doi.org/10.1002/advs.202523188), showing that topology-related TPMS descriptors and transport relationships are already an active topic.

**Candidate novelty statement—not yet established:** a geometry-aware, minimax selection of a *minimal pair* of incidence views for distinguishing a fixed library of finite, nominally material-matched gyroid architectures, followed by a blinded detector-level test of whether the CAD-predicted view gain survives multiple scattering, detector response, and alignment/beam nuisances. A broader systematic literature review is required before presenting this as a novelty claim.

## 7. What must happen before this becomes a strong competition result

1. **Freeze the CAD design.** Keep the normal and +25° x-tilt pair fixed. Expand the independent CAD ray seed count and test nearby angles (for example, 15°, 20°, 30°) without reusing held-out results for tuning.
2. **Run a detector-level forward test.** Only after explicit authorization, simulate the normal and selected tilted configurations with matched empty controls and independent seeds. Record the same material, momentum, tracker, and beam metadata. This is not started by this report.
3. **Use hit-only observables.** Reconstruct each view from tracker hits alone. Compare single-view and two-view performance using a predeclared score, including sheet-4 recall and the network-4/sheet-8 bottleneck pair. Never feed CAD path, chord count, truth angles, or target path columns into the detector classifier.
4. **Test nuisance robustness.** Include sample registration/alignment, beam width/divergence, hit resolution, acceptance, and view-angle uncertainty. Estimate performance at equal total track budgets so two views are not given twice as many particles without accounting for acquisition cost.
5. **Use a genuinely untouched validation.** Preserve the sealed Stage-B final-test seeds; any new fresh validation must be authorized and pre-registered. Stage-B remains failed at 10/12 overall with sheet-4 recall 1/3.
6. **Check the actual experiment.** A physical two-orientation setup, sample mounting, printability/material acceptance, and facility beam conditions need confirmation. The current material and ELSA-like beam are provisional simulations, not measured facility conditions.

## 8. Decision

**Advance the two-view optimized MCS design as the leading research direction, but keep it at CAD-proof-of-concept stage.** It offers a clear scientific question and a falsifiable experimental prediction. Do not present the 38.6% CAD-distance increase as a detector performance gain. The next decisive result is a matched, hit-only Geant4 comparison of normal-only versus normal-plus-25° views, followed by an untouched-seed test. No new Geant4 transport or Stage-C validation has been initiated here.

This direction is more defensible than calling the polymer samples “superatoms”: the latter would incorrectly imply an electronic quantum regime that this GeV-electron, millimetre-scale scattering experiment does not probe.


## 9. Additional novelty check: view selection itself is prior art

A further search found that optimal projection/view selection is already established in X-ray CT:
- *IntelliScan: Improving the quality of x-ray computed tomography surface data through intelligent selection of projection angles* (2022) simulates candidate orientations and selects views using a task-specific quality metric.
- *Active View Selection with Perturbed Gaussian Ensemble for Tomographic Reconstruction* (2026) studies active view selection for sparse-view X-ray CT.
- Track-based GeV-electron MCS tomography already uses projections at varying sample rotation angles; an associated dataset contains 180 scanned angles.

Therefore neither multi-angle acquisition nor optimal view selection is claimed as a new general method. The prospective contribution must be more specific: **a detector-domain, track-based GeV-electron MCS design of a minimal view pair under a fixed total track/exposure budget, with a minimax objective over the hardest finite-gyroid class pair, and validation against beam/registration/detector nuisances using hit-only observables.**

The equal-exposure constraint is important. Two views must not receive twice the total number of electrons and then be compared unfairly with one view. The future detector test should allocate a fixed total event budget between the normal and tilted views, and compare against a normal-only baseline with the same total tracks. The view pair should be chosen on training/design data and evaluated on untouched seed groups. A broader systematic search for MCS-specific sparse-view design and fixed-library geometry classification is still necessary.

This makes the idea a credible **candidate application-specific contribution**, not a confirmed first. If prior art is found that already combines this MCS regime, fixed-library classification, and equal-budget minimax view design, this novelty claim must be dropped or refined further.
