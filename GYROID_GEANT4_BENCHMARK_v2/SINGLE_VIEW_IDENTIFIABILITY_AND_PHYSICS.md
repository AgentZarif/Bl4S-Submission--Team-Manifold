# Single-view MCS physics and identifiability limits

**Purpose:** define exactly what a single-view electron multiple-scattering measurement can and cannot infer about the gyroid coupons.

## 1. Physical observable

For a relativistic electron traversing material, the central projected multiple-scattering width is approximately described by the Highland expression:

```text
theta_0 = (13.6 MeV / (beta c p)) * sqrt(x/X0) *
         [1 + 0.038 ln(x/X0)]
```

Here x/X0 is the material budget along the electron trajectory. For a fixed PLA material and a nearly straight incident ray at transverse coordinate (x,y), the material budget is approximately:

```text
B(x,y) = integral_along_ray ds / X0
```

Thus, the central scattering width measured in a small incident-position cell is primarily sensitive to the path-integrated radiation length along that ray. In a homogeneous material with approximately fixed momentum, this is closely related to the total PLA path length through the coupon.

This approximation does not fully describe the Molière/Rutherford tails, energy loss, detector material, or the curvature of the actual trajectory. The Geant4 simulation is used to model those effects. However, the path-integral picture is the correct starting point for the inverse problem.

## 2. What one view does not determine

A single beam direction provides a two-dimensional map of projected material budget, not a unique three-dimensional reconstruction.

Two different 3D solids can have the same or very similar path-length integral B(x,y) for a given view. If that happens, their central MCS width maps may be indistinguishable even if their 3D connectivity/topology differs.

Consequently:
- the experiment does not measure gyroid connectivity directly;
- it cannot reconstruct an arbitrary 3D TPMS from one projection;
- a high-performing classifier would identify one of a finite set of supplied CAD templates, not prove that the hidden internal structure has been reconstructed uniquely;
- a low-performing classifier may indicate that the four templates are not separable under the chosen view, track budget and detector response.

Any extra sensitivity in the tails or from energy-loss effects must be demonstrated with full Geant4 transport and independently validated; it should not be assumed to encode topology.

## 3. Why this is a finite-template experiment

The candidate classes are fixed in advance:
1. network gyroid, 4 mm pitch;
2. network gyroid, 8 mm pitch;
3. sheet gyroid, 4 mm pitch;
4. sheet gyroid, 8 mm pitch.

The analysis asks whether the detector-observable scattering map for an unknown member of this finite library can be assigned to the correct precomputed template under the same beam and detector model.

This is a much narrower inference task than unrestricted tomography. Its success depends on the projected material-budget maps being sufficiently different compared with:
- within-class seed-to-seed variation;
- finite track statistics in each map cell;
- beam-profile and divergence uncertainty;
- sample alignment;
- tracker resolution, material budget and acceptance;
- PLA density and coupon-to-coupon variation.

The classifier must use only incident x/y and reconstructed scattering observables from the telescope. Geant4 truth path length is useful for validation of the forward model but is forbidden as an experimental classifier feature.

## 4. Primary and secondary scientific hypotheses

**Primary:** at nominally matched CAD material volume, the projected detector-observable MCS map may distinguish network from sheet architecture under the specified beam direction.

**Secondary:** the map may distinguish 4 mm from 8 mm pitch within each architecture.

**Exploratory:** all four classes may be separable simultaneously.

The Stage-A pilot estimates seed reproducibility and spatial-map occupancy. It does not itself establish the hypotheses. The final test must use independent seed-level training/validation/test sets.

## 5. When another view is needed

If the four classes have similar one-view projected maps, a sample rotation can create additional projections and add information about the 3D material distribution. This is consistent with established track-based MCS tomography and electronCT methods, not a new principle.

However, any sparse-angle extension is conditional on actual sample-holder/rotation feasibility at the BL4S station. A few angular views do not automatically constitute a complete or unique 3D reconstruction; the number and placement of projections, regularization, noise and template priors all matter.

## 6. Proposal-safe description

A defensible formulation is:

> “We test whether a GeV-electron track telescope can distinguish a predefined library of nominally material-matched gyroid TPMS coupons from their position-resolved multiple-scattering maps. The measurement provides a projected material-budget signature, and we will quantify which architecture/pitch distinctions are identifiable under a limited-view track budget.”

Avoid:
- “we image the full gyroid topology from one view”;
- “we reconstruct a unique 3D internal structure from one projection”;
- “we introduce electron multiple-scattering tomography”;
- “a network and sheet gyroid must give different scattering maps.”

The last statement is a hypothesis to test, not a mathematical guarantee.
