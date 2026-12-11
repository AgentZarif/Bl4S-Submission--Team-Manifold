# Topology-informed scattering fingerprints: feasibility and novelty memo

**Date:** 11 December 2026  
**Scope:** Research direction only; no Geant4 transport, Stage-C validation, or classifier retraining was launched for this memo.

## Executive recommendation

The strongest potential new angle is **topology-informed multiple-scattering fingerprints of finite gyroid architectures**. The project would ask whether hit-only spatial multiple-scattering maps contain information about the connectivity of a 3D structure—not only its average material budget or local chord length.

This is a research hypothesis, not an established result and not yet a novelty claim. It is more scientifically coherent than calling the millimetre-scale PLA gyroids “superatoms.”

## Why not “superatoms”?

“Superatom” usually refers to an aggregate of atoms whose electronic states behave in some ways like those of an atom, or to related engineered quantum structures. The microscopic electronic band structure of gyroid lattices is a real research topic: Koshino and Aoki studied electrons on a gyroid surface and symmetry-related band sticking; later work has discussed topological states in gyroid acoustic crystals and microscopic gyroid systems.

Our samples are millimetre-scale polymer architectures traversed by GeV electrons. The observable is classical multiple Coulomb scattering in matter. We are not probing the electronic bands, quantum states, or topological surface states of a microscopic gyroid crystal. Using “superatom” as the headline would therefore be misleading unless the project were fundamentally redesigned around a different physical system.

## What the literature already establishes

1. **MCS-based electron imaging is established.** The 2024 electronCT paper describes imaging based on high-energy-electron multiple Coulomb scattering, including spatial scanning and track-based approaches. The project must not claim to invent MCS tomography or position-resolved scattering imaging.
2. **Gyroid topology and symmetry are established topics.** Microscopic gyroids have been studied for electronic structure and topological band features; gyroid acoustic crystals have also been used to study topological surface states.
3. **Topological descriptors of porous structures are established.** Betti numbers, Euler characteristic, and directional connectivity are used to describe connected components, loops/tunnels, cavities, and percolating pathways in 3D microstructures.
4. **What this targeted search did not establish:** a directly matching study that tests whether GeV-electron track-based MCS maps can discriminate finite, nominally material-matched gyroid architectures through topology-derived descriptors. This is only a preliminary gap signal, not proof that no such paper exists. A broader systematic literature search is required before any novelty claim or submission wording.

## Proposed scientific question

> At fixed nominal material and sample envelope, do detector-only spatial MCS maps preserve measurable information about the topology/connectivity of finite gyroid architectures, beyond what is explained by global scattering width and simple local CAD path-length descriptors?

### Structural descriptors to calculate from the supplied CAD solids and voids

- Betti numbers: \(\beta_0\) (connected components), \(\beta_1\) (independent loops/tunnels), and \(\beta_2\) (enclosed cavities), with the solid and void phases reported separately.
- Euler characteristic, reported with the convention and boundary treatment explicitly stated.
- Directional spanning/percolation indicators: whether the solid and void phases connect opposite sample faces along x, y, and z.
- Persistence across voxel resolution / segmentation threshold / boundary erosion, rather than relying on a single fragile voxelization.
- Local or windowed topology summaries, only if they can be defined without using detector truth labels.

These are CAD-side descriptors. They are not detector inputs and do not themselves prove that a beam measurement can recover topology.

### Detector-side test

Reconstruct angular changes and spatial maps from tracker hits only. Compare those maps against:
1. global hit-only scattering summaries;
2. existing local CAD path-length and void-fraction maps;
3. the new topology-derived CAD descriptors.

The central test is incremental explanatory value: do topology-derived descriptors explain reproducible detector-map structure after controlling for simple path-length/material-budget descriptors? Correlations over spatial cells must be treated as descriptive and spatially dependent, not as independent-cell significance tests.

### Required controls

- Keep topology extraction and descriptor definitions fixed before evaluating held-out detector maps.
- Test voxel resolution, connectivity convention (e.g. 6/18/26-neighbour rules), segmentation threshold, and finite-boundary treatment.
- Use spatially shifted / rotated / shuffled map controls to test whether apparent correspondence is just broad beam-profile structure.
- Keep complete seed groups held out. Do not use the sealed Stage-B final-test seeds for exploratory tuning.
- If the four current samples do not provide distinct topology values, do not force a topology claim. Add a carefully designed geometry variant only after the CAD-side analysis shows what distinction is missing and after a separate decision about new simulations.

## What current results say

The six-scenario archived-data replay completed successfully in [Actions run 48472030295](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48472030295). It reprocessed existing Geant4 hit data and regenerated CAD ray maps using the corrected 1 nm intersection-deduplication tolerance. It did not launch new transport.

The replay includes nominal, narrow-beam, and four known ±0.5 mm target-offset conditions. The planned wide-beam target condition is absent.

Selected locked 16 × 6 mm diagnostic results (three seed groups; exploratory leave-one-seed-group-out template diagnostic):

| Scenario | Target-minus-empty | Balanced accuracy | Sheet-4 recall |
|---|---:|---:|---:|
| Nominal | 10/12 | 0.833 | 1/3 |
| Narrow beam | 9/12 | 0.750 | 0/3 |
| x offset −0.5 mm | 10/12 | 0.833 | 1/3 |
| x offset +0.5 mm | 8/12 | 0.667 | 0/3 |
| y offset −0.5 mm | 8/12 | 0.667 | 0/3 |
| y offset +0.5 mm | 11/12 | 0.917 | 3/3 |

The large variation across known offsets is a warning against claiming robust four-class classification. The same replay finds strong detector/CAD mean-path correlations for network-4 and network-8, weak or unresolved correlations for sheet-4, and intermediate correlations for sheet-8. For example, in the nominal condition, mean-path Pearson r values for the median-radial-scattering map are approximately 0.919 (network-4), 0.931 (network-8), −0.137 (sheet-4), and 0.526 (sheet-8). These are spatial descriptive associations, not classifier scores or causal effects.

The current Stage-B independent gate remains failed at 10/12 overall with sheet-4 recall 1/3. Stage-C fresh validation has not been launched. The sealed final-test seeds remain untouched.

## Decision and next steps

**Recommendation: pursue a small, transport-free CAD topology audit first.** It should determine whether the four exact finite STL samples have stable, meaningfully different solid/void topology descriptors. If they do, write a pre-analysis protocol for comparing those descriptors with the already archived detector maps. If they do not, abandon this angle rather than decorate the project with topology terminology.

No STL changes, classifier changes, new Geant4 simulations, or Stage-C validation are authorized by this memo.

## Selected literature checked

- Koshino, M. & Aoki, H., “Electronic structure of an electron on the gyroid surface: A helical labyrinth,” *Physical Review B* 71, 073405 (2005), https://doi.org/10.1103/PhysRevB.71.073405.
- “Topological Surface States in a Gyroid Acoustic Crystal,” *Advanced Science* (2023), https://pmc.ncbi.nlm.nih.gov/articles/PMC9951337/.
- “electronCT – an imaging technique using very-high energy electrons,” *Frontiers in Physics* (2024), https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2024.1454854/full.
- “Computational Intelligence in Stochastic Reconstruction of Porous Microstructures for Image-Based Poro/Micro-Mechanical Modeling” (2025/2026 review), https://pmc.ncbi.nlm.nih.gov/articles/PMC12884968/.
- ANU EPINET, “The Gyroid,” https://epinet.anu.edu.au/page/epinet2_mathematics_g_surface.



## Update — 11 December 2026: topology audit completed; research direction refined

The actual finite-STL boundary audit is complete. Its measured boundary genera are network-4 245, network-8 27, sheet-4 490, and sheet-8 54, stable across the tested vertex-welding tolerance sweep. Full results are in [ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md](./ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md).

The follow-on common-ray CAD analysis found very different chord multiplicities despite similar integrated path lengths. However, the archived detector-only covariance maps showed weak chord-count correspondence, particularly for the sheet geometries. This does not support claiming that the current detector setup directly reads out topology.

The better software direction identified by subsequent work is **fixed-total-exposure, worst-case experiment design for hit-based GeV-electron MCS studies**. A corrected CAD-only replay found that the current worst-pair objective allocates all tracks to normal incidence and zero to the +25° x-axis tilt. An equal 50/50 split reduced the held-out worst-pair score by about 1.98%. The former 38.6% unbudgeted score is superseded and must not be presented as an equal-budget gain. Full evidence and corrected methodology are in [TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md](./TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md).

This update supersedes the earlier recommendation in this memo to make the CAD topology audit the immediate next step. The audit is complete; the new two-view proposal remains CAD-stage only. No Geant4 transport or Stage-C validation was launched.


## Fixed-exposure correction (11 December 2026)

The earlier two-view discussion in this memo quoted a 38.6% increase based on the unbudgeted quadrature sum of per-view distances. That comparison implicitly gave every view a full standalone exposure and was not fair at equal total tracks.

The GyroidMCS fixed-budget allocator now uses an exposure fraction for each view and maximizes the worst geometry-pair score on training seeds, then evaluates the frozen allocation on a disjoint held-out seed. For the current seven-view CAD scan and two-view candidate sets, the optimizer assigns all tracks to normal incidence and zero to the +25 degree view. A 50/50 normal/+25 degree split lowers the held-out worst-pair metric by about 1.98%. Therefore the present evidence does not support adding the oblique view under this objective.

This negative result is retained as part of the research record. It prevents an unbudgeted simulation comparison from being misrepresented as a more efficient experiment.
