# Physics note: interpreting CAD path-length maps against GeV-electron scattering

**Date:** 8 December 2026  
**Purpose:** Define what the geometry-only path descriptors mean, and prevent an unjustified analytic scattering proxy from entering the analysis.

## 1. The Geant4 model actually used

The benchmark builds \`G4EmStandardPhysics_option4\` (EM Option 4), with the compile-time selection recorded in Geant4 run metadata.

The Geant4 11.4 Physics List Guide states that EM Option 4 treats electrons and positrons with:
- Goudsmit–Saunderson multiple scattering from 0 to 100 MeV;
- Wentzel VI multiple scattering from 100 MeV to 100 TeV;
- a complementary single-Coulomb-scattering model for large-angle events.

At the project's 3.2 GeV/c momentum, the primary electrons are far above the 100 MeV transition. Therefore the high-energy model in these simulations is Wentzel VI plus the large-angle single-scattering process, not the low-energy Urban branch.

Source: [Geant4 11.4 Physics List Guide — EM Opt4](https://geant4.web.cern.ch/documentation/dev/plg_html/PhysicsListGuide/electromagnetic/Opt4.html).

## 2. Why a naive Highland-angle proxy is not being added

The Particle Data Group presents the Highland–Lynch–Dahl expression as an approximate projected angular width for a single scatterer and explains how to determine the effective thickness of a combined material/layer system. It explicitly cautions that the individual layer widths should not simply be added in quadrature; the combined thickness/radiation length should be found and the expression applied once.

Source: [PDG Review of Particle Physics 2022 — Passage of Particles Through Matter, §34, equation 34.16 and surrounding discussion](https://pdg.lbl.gov/2022/reviews/rpp2022-rev-passage-particles-matter.pdf#page=16).

The Geant4 Physics Reference Manual's Urban-model discussion gives an electron/positron-specific modification to the Highland–Lynch–Dahl width. But this is described in the Urban MSC model section, and does not establish that the same scalar expression is the correct predictive law for the 3.2 GeV Option-4 Wentzel VI setup.

Source: [Geant4 Physics Reference Manual 11.2 — Multiple Scattering, electron/positron Urban-model parameterisation](https://geant4.web.cern.ch/documentation/pipelines/master/prm_html/PhysicsReferenceManual/electromagnetic/elastic_scattering/msc.html).

Accordingly, this project will not convert each CAD ray path into a purported Geant4 scattering angle by inserting it into a generic Highland formula and correlating that constructed value with the detector map. Such a quantity would create a false impression of an independently validated transport model.

## 3. What the geometry-only path descriptors do measure

For each fixed incident ray through a given STL, the geometry analysis calculates the total length of the straight ray that lies inside the solid PLA region. It retains trajectories with zero solid intersection.

Across all rays entering a spatial cell, the analysis now reports:
- mean total solid path length;
- zero-path fraction;
- mean and median conditional on a nonzero path;
- q90 and q95 total path length;
- standard deviation of total path length.

These are latent CAD geometry descriptors. They quantify how solid and void are distributed across the incident ensemble. They are not detector observables, do not account for scattering-induced path curvature, and are not used as classifier inputs.

Because all four samples use the same nominal wall material in the current simulation, the path lengths also determine a first-order geometric material-thickness scale. The conversion to \(t/X_0\) is still conditional on the provisional material model and is not a measured coupon property.

## 4. Why the distribution can matter even when the mean is similar

The detector response is a mixture over incident trajectories. Even if two samples have the same mean path length, they can differ in:
- the fraction of trajectories that encounter no solid;
- the distribution of nonzero chord lengths;
- the upper-tail fraction of long chords;
- the spatial locations where longer or shorter chords occur.

A detector cell aggregates many trajectories, so its angular-width statistic need not be a simple linear function of the cell's mean CAD path length. The correlation is an empirical question for the Geant4 hit maps, not something to assume from a one-line approximation.

For this reason, the post-hoc explanatory comparison includes several CAD path-distribution descriptors. The expanded descriptor analysis is explicitly exploratory, performed after the initial mean-path comparison identified a weak sheet-4 correspondence. It must not be described as pre-registered or as classifier tuning.

## 5. The correct evidence hierarchy

1. **CAD ray tracing:** establishes geometric chord-length distributions for a specified beam phase space and target registration.
2. **Geant4 hit maps:** establish how the chosen transport model maps that geometry into simulated tracker observables under the specified EM Option 4 configuration.
3. **Independent validation:** establishes whether a detector-only classifier generalises to new simulation seed groups.
4. **Physical beam and samples:** establish whether the effect survives actual material composition, manufactured geometry, detector performance and facility conditions.

Success at an earlier stage does not imply success at a later one. In particular, a strong spatial correlation between CAD path and simulated scattering width is not classifier accuracy and is not a physical experimental result.

## 6. Current decision

Keep CAD path descriptors outside the classifier. Use them to interpret the detector maps and to formulate testable hypotheses about the four fixed geometries. Use Geant4 Option 4 hit observables for transport conclusions. Do not introduce a generic Highland-derived per-ray scattering proxy unless a specific derivation for the actual high-energy Wentzel VI model and its material/path assumptions is established and validated independently.
