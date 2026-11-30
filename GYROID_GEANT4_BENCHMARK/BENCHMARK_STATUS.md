# Geant4 benchmark starter — status

As of 30 November 2026, this directory contains a reviewable Geant4 11.4 C++ starter, a GitHub Actions workflow, and a Python reconstruction/analysis pipeline.

## Implemented
- Homogeneous 8 mm PLA-equivalent slab target and empty-reference geometry.
- Six provisional 50 μm silicon-equivalent planes with 3 μm Gaussian hit-position smearing.
- 2.5 GeV/c default electron beam, uniform 10 mm-radius source disk, 1 mrad RMS divergence.
- Configurable seed and momentum; separate EM Option 3/4 builds.
- Primary-only plane-crossing CSV recording; side exits are rejected.
- Truth direction and kinetic-energy columns are explicitly diagnostic.
- Python analysis reconstructs slopes from smeared x/y positions only, requires all six planes, and applies a common 16 × 16 mm target-footprint cut to target and empty samples.
- Four Python unit tests pass on synthetic fixtures.

## Not yet established
- The C++ project has **not** been compiled or executed with Geant4 in this environment.
- No Geant4 or beam data results exist in this package.
- The slab is not a gyroid; no STL import has been implemented.
- PLA composition/density/radiation length and telescope plane dimensions, thickness, spacing, and resolution remain provisional.
- Readout smearing is not a full pixel sensor or telescope digitisation model.

## Next acceptance gates
1. Run the public GitHub Actions workflow and retain the complete build logs.
2. Fix any compile/runtime issues before interpreting outputs.
3. Verify six-plane track efficiency and target-footprint acceptance.
4. Compare reconstructed target-minus-empty widths and tails against analytical Highland estimates.
5. Compare EM Option 3 and 4, vary material and step settings, and demonstrate numerical stability.
6. Only then add a single audited STL via tessellated geometry and verify geometry navigation.
