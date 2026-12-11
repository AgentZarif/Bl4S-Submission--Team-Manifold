# GyroidMCS real-STL ray-tracing integration check

**Date:** 11 December 2026  
**Workflow:** [GyroidMCS package CI, run 48809444788](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48809444788)  
**Artifact:** gyroidmcs-benchmark-ray-probes, ID 16535326291

## Purpose

This check exercises the optional GyroidMCS VTK ray tracer on all four actual finite gyroid STL files. It complements the synthetic-cube integration test and the binary-STL boundary-topology reproduction.

It is a software/geometry integration test only. It does not model a beam distribution, multiple scattering, energy loss, detector response or Geant4 transport.

## Configuration

- 24 deterministic off-axis vertical ray probes per mesh;
- probe positions generated uniformly over x,y in [-6.5, 6.5] mm with seed 20261211;
- STL rigidly transformed in memory to centre z=0, with no source-file modification;
- line segment from z=-8.001 mm to +8.001 mm;
- VTK static-cell locator tolerance 1e-9 mm;
- crossing de-duplication tolerance 1e-6 mm (1 nm);
- odd unique intersection counts fail the check; they are not discarded or converted to zero path.

## Results

| Geometry | Probes | Mean path (mm) | Mean chords/ray | Path range (mm) | Odd-intersection failures |
|---|---:|---:|---:|---:|---:|
| Network 4 mm | 24 | 9.2305 | 3.1667 | 0–16.0000 | 0 |
| Network 8 mm | 24 | 9.6508 | 2.0417 | 0–16.0000 | 0 |
| Sheet 4 mm | 24 | 7.2978 | 6.5000 | 2.5621–10.5165 | 0 |
| Sheet 8 mm | 24 | 7.9171 | 3.2083 | 0–10.7478 | 0 |

All outputs were finite. The reported source STL SHA-256 values match the earlier topology audit:

- network-4: 8f7a0f3a7c79f30bfcad31d593b6e7f5c7e4620d8f3566345fcaa8941dcd1d54
- network-8: 4b14ea362886658aabba4b0799bdbf7a4bcf0848bf987b8e99b63bd730baf9d5
- sheet-4: 08fd9a206b9c5d22e53ed0b2678f86a0c00d4aff272a68887500418c40605718
- sheet-8: 84c89aa72a55c2110cf83cdf9bb86aef2a546b9229f6495e61b5b45cf593acb6

## Interpretation limits

These 24 probes are deterministic integration fixtures, not a representative sample from the nominal ELSA-like beam distribution. The mean paths and chord counts above must not be compared with the earlier 20,000-ray beam-distribution study as though they were the same ensemble.

The test demonstrates that:
1. the optional VTK backend loads each actual benchmark mesh;
2. the in-memory centring transform works without modifying the STL;
3. the public ray API returns paired material chords and finite path lengths for the chosen probe positions;
4. strict odd-intersection handling is compatible with these generic off-axis probe rays at the stated 1 nm de-duplication tolerance.

It does not prove that every possible ray through the mesh is numerically unambiguous. Symmetry-axis rays can pass through triangulation seams and may still correctly raise an odd-intersection diagnostic. Nor does the test prove detector observability, classifier success or physical beam compatibility.

## Reproducibility

- Script: scripts/verify_gyroidmcs_benchmark_ray_tracing.py
- Library code: src/gyroidmcs/geometry/rays.py
- CI workflow: .github/workflows/gyroidmcs-package-ci.yml
- JSON artifact: gyroidmcs-benchmark-ray-probes, ID 16535326291
