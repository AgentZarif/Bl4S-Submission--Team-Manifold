# Geant4 benchmark — run status

As of 30 November 2026, the Geant4 11.4 C++ slab benchmark has been built and run locally and on GitHub Actions. Both EM Option 3 and Option 4 completed 10,000-event target/empty samples, and all four analysis unit tests passed. The [successful Actions run](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46461821898) contains the full CSV and JSON outputs. Local output files are under the ignored `results/` directory.

## Implemented
- Homogeneous 8 mm PLA-equivalent slab target and empty-reference geometry.
- Six provisional 50 μm silicon-equivalent planes with 3 μm Gaussian hit-position smearing.
- 2.5 GeV/c default electron beam, uniform 10 mm-radius source disk, 1 mrad RMS divergence.
- Configurable seed and momentum; separate EM Option 3/4 builds.
- Primary-only plane-crossing CSV recording; side exits are rejected.
- Truth direction and kinetic-energy columns are explicitly diagnostic.
- Python analysis reconstructs slopes from smeared x/y positions only, requires all six planes, and applies a common 16 × 16 mm target-footprint cut to target and empty samples.
- Four Python unit tests pass on synthetic fixtures.
- Analysis from the simulated samples:

| Physics option | Target tracks | Empty tracks | Excess sigma x (mrad) | Excess sigma y (mrad) | Highland reference (mrad) |
| --- | ---: | ---: | ---: | ---: | ---: |
| EM Option 3 | 7,959 | 7,966 | 1.276 | 1.413 | 0.745 |
| EM Option 4 | 7,949 | 7,962 | 1.372 | 1.620 | 0.745 |

These are reconstructed slab-simulation diagnostics, not measured beam results or validation. The difference from the Highland reference requires investigation.

## Not yet established
- No measured beam-data results are included; the available output is simulation-only.
- The slab is not a gyroid; no STL import has been implemented.
- PLA composition/density/radiation length and telescope plane dimensions, thickness, spacing, and resolution remain provisional.
- Readout smearing is not a full pixel sensor or telescope digitisation model.

## Next acceptance gates
1. Investigate the difference between the reconstructed target-minus-empty widths and the analytical Highland reference.
2. Verify six-plane track efficiency and target-footprint acceptance.
3. Vary material and step settings and demonstrate numerical stability.
4. Only then add a single audited STL via tessellated geometry and verify geometry navigation.
