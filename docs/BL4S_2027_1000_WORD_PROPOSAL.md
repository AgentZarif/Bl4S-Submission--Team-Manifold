# Team Manifold — BL4S 2027 experiment proposal

<text>Draft for student-team review. The proposal body is below 1,000 words, including headings; references are also included in the count for a conservative check. The team must review, understand and rewrite it together before submission.</text>

## Why we want to take part

We want to take part in Beamline for Schools because it gives students the opportunity to test a real physics question using an accelerator and tracking detectors. Our team is interested in how energetic charged particles interact with structured materials. We chose gyroid lattices because samples with similar dimensions and overall material content can arrange that material differently in three dimensions. We want to find out whether those differences can be detected through multiple Coulomb scattering, and where this method reaches its limits. The project combines particle physics, materials science and reproducible computational analysis.

## Experiment idea and use of the beam

We will study four 3D-printed gyroid samples: network and sheet architectures, each with 4 mm or 8 mm pitch. Each sample is designed to fit within a 16 mm cube. Their CAD solid fractions are close but not identical, so we will measure and report the mass and dimensions of every printed sample rather than assume that they contain exactly equal amounts of material.

A high-energy electron beam will pass through one sample at a time. Tracking detectors before and after the sample will measure particle positions. From the upstream hits we will reconstruct each incoming track; from the downstream hits we will reconstruct its outgoing track. The difference between these directions gives the particle's scattering angles in the horizontal and vertical planes. Multiple Coulomb scattering depends on the material traversed, so changes in these angles can provide information about the sample.

Our main question is: **which differences between these four finite gyroid designs can be identified from position-resolved scattering measurements, compared with the variation seen when measuring the same sample repeatedly?** We will not assume that all four samples can be classified reliably. Our current simulation evidence is not sufficient to claim robust four-class identification; the experiment is intended to test which distinctions are genuinely observable.

We will first record a reference run with no sample in the beam. We will then measure each gyroid sample using the same beam and detector settings, keeping the sample position and analysis region fixed. Where time allows, we will repeat selected runs to estimate how much the results vary. We will monitor the beam position and detector stability. If the facility permits, a homogeneous sample made from the same polymer will provide an additional reference. The exact run order and event budget will be adapted to the available beam rate and detector readout.

For every accepted track, we will use only measured detector hits to reconstruct the incoming position and the change in direction. We will group tracks by their incoming position and calculate spatial maps of the scattering response. We will compare each sample map with the empty-reference map and compare repeated runs of the same sample. This is important because one overall scattering width could hide local differences across a structured sample.

Before examining the final comparisons, we will choose the map binning, minimum number of tracks per bin and comparison method. We will keep complete runs separate when testing whether a pattern repeats; tracks from one run will not be randomly divided between training and test sets. We will report uncertainty and the number of tracks in each region. If we use a classifier as a secondary analysis, we will show the confusion matrix and recall for each sample, not only overall accuracy.

Our simulations provide a starting point, not a conclusion. Straight-ray calculations through the CAD files show that the four structures have similar average material path lengths but different numbers of separate solid intersections. Those intersections are geometric predictions: the detector does not count them directly. Analyses of simulated detector hits suggest that spatial patterns may contain useful information, but the response is not equally clear for all four samples.

The main challenges are differences in the printed samples' material content, changes in beam position, detector resolution, sample alignment and limited track statistics. We will weigh and measure the samples, use an empty reference, repeat measurements where possible, monitor detector performance and keep the analysis region fixed. The exact beam momentum, beam profile, tracking area, usable rate, sample holder and material-safety requirements must be confirmed with the assigned facility. We will adapt the sample and event plan to the facility selected by BL4S; we do not require a rotation stage for the primary measurement.

A positive result would show that at least some architecture or pitch differences produce repeatable scattering patterns. A negative result would identify which sample pairs cannot be distinguished under the available conditions. Either outcome would tell us whether position-resolved electron scattering is useful for this finite set of structured materials.

## What we hope to take away

We hope to learn how to plan, carry out and interpret a particle-beam experiment, including the practical limits imposed by detectors, alignment and statistics. We also want to improve our ability to work as a team, discuss results critically and communicate scientific uncertainty. Most importantly, we want to compare our computational predictions with real measurements and understand where the models succeed or fail. We plan to share what we learn with other students through a short presentation or demonstration at our school.

## References

1. Jansen and Schütze, “Feasibility of track-based multiple scattering tomography,” *Applied Physics Letters* 112, 144101 (2018), DOI: 10.1063/1.5005503.
2. Schütze et al., “electronCT – An Imaging Technique Using Very-high Energy Electrons,” *Frontiers in Physics* (2024), DOI: 10.3389/fphy.2024.1454854.
3. BL4S 2027 proposal guidelines: https://beamlineforschools.cern/proposal-submission/
4. BL4S 2027 beam and detector information: https://beamlineforschools.cern/useful-documents/
