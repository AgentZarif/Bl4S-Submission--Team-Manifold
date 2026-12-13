# Stage-B training truth-path mechanism diagnostic

**Date:** 13 December 2026  
**Evidence layer:** Geant4 truth diagnostic, alongside hit-reconstructed observables  
**Cohort:** five Stage-B training seed groups only  
**Status:** explanatory simulation analysis; truth fields are not detector observables and are not classifier features.

## Key finding

The four geometries have similar **mean** Geant4 target path lengths in the fixed 16 × 8 mm² analysis window, but their path-length distributions differ substantially. In particular, network designs have more simulated tracks that cross no target material, while sheet designs have almost no zero-path tracks.

| Geometry | Mean path (mm) | Median path (mm) | 16th percentile (mm) | 84th percentile (mm) | Zero-path fraction |
|---|---:|---:|---:|---:|---:|
| Network 4 mm | 7.998 | 8.000 | 4.444 | 11.371 | 7.61% |
| Network 8 mm | 7.987 | 8.000 | 4.509 | 11.458 | 9.25% |
| Sheet 4 mm | 8.077 | 8.491 | 6.400 | 9.615 | 0.45% |
| Sheet 8 mm | 8.021 | 8.254 | 6.401 | 9.676 | 0.81% |

Values are averages across the five training seed groups. Each group contains about 18,000 complete six-plane tracks inside the fixed analysis window.

The result is not a simple mean-thickness effect: the mean path lengths are close, but the distributions differ. Network designs have a much larger low-path/zero-path component and a broader 16th-to-84th percentile range. Sheet designs produce a much more consistently nonzero path through the sample in this simulation.

## Connection to detector-hit-derived scattering

The same accepted hit tracks were reconstructed using only the six tracker-plane hit coordinates. Their median radial deflection was:

| Geometry | Median radial deflection from reconstructed hits (mrad) |
|---|---:|
| Network 4 mm | 0.6786 |
| Network 8 mm | 0.6768 |
| Sheet 4 mm | 0.7213 |
| Sheet 8 mm | 0.7209 |

The sheet designs therefore also have a higher median radial deflection in the training simulations. However, the within-class Pearson correlation between an event's Geant4 path length and its reconstructed radial deflection is weak (about 0.09–0.19 by geometry). This is an important limitation: the path-truth diagnostic is not a deterministic event-by-event explanation for the measured-like angular response.

A plausible mechanism to test is that architecture changes the distribution of material occupancy across incident positions and paths, which changes the ensemble of scattering responses even when the mean path is similar. The present analysis supports this as a physical hypothesis, not as a demonstrated causal decomposition.

## Evidence boundary

- `target_path_mm` is written by Geant4 and is a **simulation truth field**. A real beam telescope does not directly measure it.
- It was read only by this separate mechanism diagnostic. It was never an input to the Stage-B classifier, the repeatability API, or the architecture/pitch factor classifier.
- The hit-derived radial deflection uses only reconstructed six-plane x/y positions.
- The report does not show that a physical telescope can separate the four coupons, that the printed samples have matched areal density, or that topology/genus is directly measured.
- These values are conditional on the idealized Geant4 material, beam, detector, geometry and alignment model. The five Monte Carlo seed groups are a small development set.

The result helps explain why a network-versus-sheet scattering-width hypothesis is physically worth testing, but it does not remove the failed Stage-B four-class gate or replace physical sample measurements.

## Reproduction and provenance

The exact training-only script is `diagnose_stageB_training_truth_path.py`. It:
- reads the five training seed groups only;
- requires all six tracker-plane hits and applies the same reconstructed incident-position window;
- reads `target_path_mm` at downstream plane 5 only for the truth-path diagnostic;
- separately reconstructs radial deflection from the six x/y hit coordinates;
- hashes all 20 target hit CSV files;
- does not load Stage-B validation or sealed final-test data.

CI reproduction:
- Workflow [49078602470](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078602470).
- Exact code commit: `9685fa0af9dfdd0493728753feebfc83a9259bca`.
- Output artifact: [16661432044 — stageb-training-diagnostics-reproduction](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49078602470).

This is a simulation-mechanism diagnostic, not proposal prose.
