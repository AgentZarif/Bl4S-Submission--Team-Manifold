# Gyroid BL4S — Geant4 slab-transport benchmark starter

**Purpose:** run a first independent Geant4 reference benchmark for a 2.5 GeV/c electron beam crossing an 8 mm homogeneous PLA-equivalent slab, with six provisional silicon tracking planes. This is a physics-calibration stage before attempting the expensive porous gyroid mesh geometry.

**Status:** built and run locally with Geant4 11.4.3 and on GitHub Actions on 30 November 2026. Both EM Option 3 and Option 4 completed 10,000-event target/empty samples, and all four analysis unit tests passed. The full CSV and JSON outputs are available from the [successful Actions run](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46461821898); local outputs are in the ignored `results/` directory. These are slab-simulation results, not gyroid or detector-validation results.

## Why this route

Geant4 11.4.3 is the current release shown on the official Geant4 download page as of 30 November 2026. Geant4's installation guide documents a conda-forge package; conda-forge publishes a Linux-64 Geant4 11.4.3 build. A public GitHub repository can use standard GitHub-hosted Actions runners without Actions usage charges, making this a possible no-cost remote build/run route rather than installing Geant4 on a 4 GB desktop.

References:
- Geant4 11.4.3 release: https://www.geant4.org/download/11.4.3.html
- Geant4 11.4 installation methods, including conda: https://geant4.web.cern.ch/documentation/dev/ig_html/InstallationGuide/
- conda-forge Geant4 11.4.3: https://anaconda.org/conda-forge/geant4
- GitHub Actions usage: https://docs.github.com/en/actions/concepts/billing-and-usage

## What this benchmark includes

- Primary electrons at 2.5 GeV/c.
- Uniform-disk input beam with 10 mm radius and 1 mrad RMS angular divergence (provisional beam model).
- Optional homogeneous PLA slab, 16 × 16 × 8 mm.
- PLA approximated by C3H4O2 repeat-unit stoichiometry and density 1.24 g/cm³ (unverified assumption).
- Six 20 × 20 mm silicon planes, 50 μm full thickness, at z = −75, −50, −25, +25, +50, +75 mm (provisional assumptions).
- 3 μm Gaussian position smearing applied to hit coordinates extrapolated to the sensor mid-plane (assumed hit resolution; not a DESY specification).
- Event-level CSV output with event ID, plane index, smeared x/y hit positions at the sensor mid-plane, plus explicitly labelled truth-level direction/energy diagnostics.
- Configurable random seed and beam momentum on the command line.
- Two independent runs: `target` and `empty`.
- Build-time comparison of Geant4 EM Option 3 and Option 4.

The homogeneous slab is a calibration control, not a gyroid coupon. The `analysis/analyze_slab.py` script fits upstream and downstream slopes from the six smeared x/y hit positions. It deliberately ignores all `truth_*` columns and applies the same incident 16 × 16 mm target-footprint cut to target and empty samples. It extrapolates the incoming track from the three upstream planes to the target centre before making that cut. The next stage is to compare its angular distributions and energy-loss response with Highland estimates, then import one audited STL as a tessellated solid and validate geometry navigation before running gyroid events.

## Physics comparison

The workflow builds and runs two configurations:
- **EM Option 3:** Urban multiple-scattering model.
- **EM Option 4:** for electrons above 100 MeV, WentzelVI multiple scattering combined with single Coulomb scattering for large-angle events; lower-energy electrons use Goudsmit–Saunderson in this option.

At the proposed 2.5 GeV/c beam momentum the primary electron begins well above 100 MeV, although secondary electrons can populate lower-energy regimes. Geant4 documentation should be consulted for exact release-specific model/step settings.

Official references:
- EM physics process configurations: https://geant4.web.cern.ch/documentation/dev/bfad_html/ForApplicationDevelopers/TrackingAndPhysics/physicsProcess.html
- EM physics-list guide: https://geant4.web.cern.ch/documentation/dev/plg_html/PhysicsListGuide/physicslistguide.html
- Geant4 TestEm15, dedicated to studying multiple scattering: https://www.geant4.org/collaboration/working_groups/electromagnetic/examples

## Remote run using GitHub Actions

This project is maintained in the `GYROID_GEANT4_BENCHMARK/` subfolder. After pushing changes to its source, analysis, tests, configuration, or workflow, GitHub Actions automatically builds and runs the benchmark. You can also start it from **Actions → Geant4 slab benchmark → Run workflow**.

Download the `gyroid-geant4-slab-benchmark` workflow artifact. It contains `hits_target.csv`, `hits_empty.csv`, and hit-only `slab_analysis.json` summaries for both EM options.

GitHub's current documentation says standard GitHub-hosted runner usage is free for public repositories. This does not guarantee workflow success: conda package resolution, upstream availability, or build configuration can still fail. If it fails, retain the logs and diagnose rather than claiming a result.

## Local run (only on a machine with enough resources)

```bash
cd GYROID_GEANT4_BENCHMARK
micromamba create -f environment.yml -y
micromamba activate gyroid-geant4
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DGYROID_EM_OPTION=4
cmake --build build --parallel 2
./build/gyroid_g4_slab 10000 target 202611301 2.5
./build/gyroid_g4_slab 10000 empty 202611302 2.5
python analysis/analyze_slab.py --target hits_target.csv --empty hits_empty.csv --output slab_analysis.json
```

For EM Option 3, configure another build directory with `-DGYROID_EM_OPTION=3`. The command-line form is `gyroid_g4_slab [events] [target|empty] [seed] [momentum_GeV]`.

## Required checks after the first successful run

1. Confirm Geant4 and dataset versions in logs and record the build environment.
2. Check that each accepted primary yields up to six tracker-plane hits and quantify acceptance losses.
3. Reconstruct upstream/downstream slopes from the three hit planes on each side using only `x_mm` and `y_mm`. The `truth_*` columns are diagnostics and must not enter reconstruction.
4. Compare target-minus-empty angular distributions against Highland predictions, including RMS and tail quantiles.
5. Compare EM Option 3 vs Option 4 and vary tracking-plane material / step settings.
6. Only after the slab benchmark passes should the CAD gyroid mesh be introduced.

## Explicit limitations

- No gyroid STL is included in this first benchmark.
- No beam data are included; the available results are from this simulated slab benchmark only.
- Beam divergence/profile, tracker positions/thickness/resolution, PLA density/composition and slab material are assumptions.
- The CSV smearing represents a simplified readout model; it is not a detector electronics simulation.
- The truth direction/energy columns are simulator diagnostics. The reconstruction script ignores them and fits slopes from the noisy hit coordinates.
- Sensor-hit recording is simplified to a smeared mid-plane crossing; it does not model cluster formation, charge transport, digitisation, or trigger/timing.
- The current run manager is sequential; it is intentionally simple for a first reproducible benchmark.
