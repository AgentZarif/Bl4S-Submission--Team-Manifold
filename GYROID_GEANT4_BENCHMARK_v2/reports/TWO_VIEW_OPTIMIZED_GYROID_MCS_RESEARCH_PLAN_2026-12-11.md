# Exposure-aware MCS experiment design for finite gyroid architectures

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

## 5. CAD-only incidence-angle screening — corrected for fixed total exposure

A CAD ray-tracing scan used the provisional ELSA-like Gaussian phase space and the four actual STLs. It tested seven sample orientations: normal incidence, ±25° tilts about x and y, and two diagonal tilts. For each geometry and orientation it traced 5,000 rays on a selection seed and 5,000 rays on an independent held-out seed.

For every geometry pair and view, the screening distance combines empirical one-dimensional Wasserstein distances in total material path and chord count, each normalized by the pair's pooled standard deviation. Normal incidence was the best single view on both the selection and held-out CAD seeds among the seven tested orientations.

### Why the earlier 38.6% two-view claim is withdrawn

The initial view-combination calculation used the quadrature sum of per-view distances, sqrt(d1^2 + d2^2). That implicitly gave each view the information contribution associated with a full standalone exposure. It is not a fair comparison with a single view when both designs must use the same total number of tracks.

For a fixed total track budget split into fractions f_j across independent views, a first-order screening approximation is:

\[
D_i = \sqrt{\sum_j f_j d_{ij}^{\,2}}, \qquad \sum_j f_j=1,
\]

where i denotes a geometry pair and d_ij is that pair's per-view standardized CAD separation. This assumes independent view information and squared separation proportional to allocated track count. It is a heuristic design approximation, not a calibrated statistical power or detector-performance model.

On the held-out CAD ray seed:
- Normal incidence alone has worst-pair separation 0.8549.
- A 50/50 normal plus +25° x-tilt allocation has worst-pair separation 0.8379, about **1.98% lower**.
- A 50/50 normal plus −25° x-tilt allocation has worst-pair separation 0.8393, about **1.83% lower**.
- The +25° pair improves five of six geometry pairs, but worsens the bottleneck pair network-4 versus sheet-8.

The new linear-programming exposure allocator selected normal incidence with 100% of the tracks and assigned zero tracks to the +25° candidate view. Its held-out worst-pair score was exactly the normal-only baseline, 0.8549. Therefore the present CAD screen does **not** justify spending half the fixed track budget on an oblique view.

### Corrected conclusion

The useful result is not that two views improve discrimination. It is that an exposure-aware maximin design tool can reject an apparently attractive extra view when it harms the hardest geometry pair under a fixed budget. The current candidate acquisition design remains normal incidence within the seven-angle grid and the chosen screening metric. This is CAD-only and provisional; it does not establish that normal incidence is physically optimal once transport, detector response and nuisance variables are modelled.

Reproducibility:
- Seven-angle CAD scan: [Actions run 48790794767](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48790794767), artifact ID 16524204599.
- Original unbudgeted two-view evaluator (retained as historical code): [Actions run 48791499151](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48791499151), artifact ID 16526062234. Its 38.6% figure is **not valid for a fixed-total-exposure comparison**.
- Fixed-budget re-evaluation: [Actions run 48806835095](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48806835095), artifact ID 16534252761.
- Code: [scan_gyroid_incidence_angles.py](../analysis/scan_gyroid_incidence_angles.py), [budget.py](../../src/gyroidmcs/design/budget.py), [evaluate_budgeted_gyroid_views.py](../../scripts/evaluate_budgeted_gyroid_views.py).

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

**Candidate contribution—not yet established:** an open, reproducible software workflow that integrates finite-mesh integrity/topology audits, geometry-derived scattering-path descriptors, and fixed-total-exposure maximin allocation for track-based GeV-electron MCS experiments. The current benchmark is a negative design result: under the tested CAD score and seven-angle grid, the exposure allocator selects normal incidence only. A broader systematic literature review and independent detector-level validation are required before making a novelty claim.

## 7. What must happen before this becomes a strong competition result

1. **Improve the CAD design model.** Keep normal incidence as the current baseline because the fixed-budget optimizer allocates all exposure there. Expand independent CAD ray seeds, test additional angles and beam/acceptance conditions, and freeze any new design only when the fixed-budget held-out worst-pair score improves.
2. **Run a detector-level forward test only when justified.** Only after explicit authorization, simulate the normal-only baseline and any additional view that receives a nonzero allocation under a predeclared fixed-budget design. Use matched empty controls and independent seeds, and record the same material, momentum, tracker and beam metadata. This is not started by this report.
3. **Use hit-only observables.** Reconstruct each view from tracker hits alone. Compare the fixed-budget design with a normal-only baseline using a predeclared score, including sheet-4 recall and the network-4/sheet-8 bottleneck pair. Never feed CAD path, chord count, truth angles, or target path columns into the detector classifier.
4. **Test nuisance robustness.** Include sample registration/alignment, beam width/divergence, hit resolution, acceptance, and view-angle uncertainty. Estimate performance at equal total track budgets so two views are not given twice as many particles without accounting for acquisition cost.
5. **Use a genuinely untouched validation.** Preserve the sealed Stage-B final-test seeds; any new fresh validation must be authorized and pre-registered. Stage-B remains failed at 10/12 overall with sheet-4 recall 1/3.
6. **Check the actual experiment.** A physical two-orientation setup, sample mounting, printability/material acceptance, and facility beam conditions need confirmation. The current material and ELSA-like beam are provisional simulations, not measured facility conditions.

## 8. Decision

**Advance GyroidMCS as an exposure-aware scientific experimental-design toolkit, not as a claim that two-view acquisition has already improved this experiment.** The current seven-angle CAD screen favours normal incidence under the tested maximin fixed-budget objective. The next decisive research task is to improve the per-view physics/measurement model and see whether a different beam/acceptance/geometry design yields a held-out gain that survives fixed exposure, transport and realistic nuisance conditions.

No new Geant4 transport or Stage-C validation has been initiated here. Stage-B remains failed, with 10/12 overall and sheet-4 recall 1/3.

This is more defensible than calling the polymer samples “superatoms”: the latter would incorrectly imply an electronic quantum regime that this GeV-electron, millimetre-scale scattering experiment does not probe.

## 9. Additional novelty check: view selection itself is prior art

A further search found that optimal projection/view selection is already established in X-ray CT:
- *IntelliScan: Improving the quality of x-ray computed tomography surface data through intelligent selection of projection angles* (2022) simulates candidate orientations and selects views using a task-specific quality metric.
- *Active View Selection with Perturbed Gaussian Ensemble for Tomographic Reconstruction* (2026) studies active view selection for sparse-view X-ray CT.
- Track-based GeV-electron MCS tomography already uses projections at varying sample rotation angles; an associated dataset contains 180 scanned angles.

Therefore neither multi-angle acquisition nor optimal view selection is claimed as a new general method. The current, more defensible software contribution is a reusable, auditable implementation of fixed-budget acquisition design for this MCS setting, with evidence layers and train/held-out separation.

The fixed-budget CAD reanalysis found no present advantage for the extra view: an equal 50/50 normal/+25° split reduced the held-out worst-pair CAD score by about 1.98%, and the optimizer assigned zero exposure to the oblique view. This is a negative design finding, not a failure of the software. It tells the experimenter not to spend additional tracks or mounting time on a view that does not improve the hardest class pair under the current model.

A future detector-domain experiment may still find a benefit if realistic transport, view-dependent acceptance, or a different explicitly declared task objective changes the information balance. Such a test must use the same total event budget and independent held-out seed groups. A systematic prior-art search for MCS-specific fixed-budget design and fixed-library geometry identification remains necessary.

The software-plus-research contribution is a **candidate application-specific contribution**, not a confirmed first. If prior art already combines the relevant MCS regime, fixed-library classification and fixed-budget design, this novelty claim must be dropped or refined.

## 10. Fixed-exposure re-evaluation and scientific correction

The original unbudgeted quadrature combination was superseded by an allocation-aware linear programme in GyroidMCS. The programme maximizes the worst geometry-pair score over view fractions, using only training-seed data, then evaluates those frozen fractions on a disjoint held-out seed.

For the present angle scan, the optimizer assigns all exposure to normal incidence and zero to the +25° x-tilt. This demonstrates that extra views are not automatically beneficial under an equal total track budget. The +25° split helps most pairs but harms the limiting network-4/sheet-8 pair enough to reduce the maximin objective.

The earlier 38.6% figure is retained only as a historical unbudgeted score and must not be presented in grant or competition material as an equal-budget improvement. The fixed-budget replay is the correct comparison for the current CAD dataset. A detector-level experiment is still required before claiming anything about physical scattering performance.

