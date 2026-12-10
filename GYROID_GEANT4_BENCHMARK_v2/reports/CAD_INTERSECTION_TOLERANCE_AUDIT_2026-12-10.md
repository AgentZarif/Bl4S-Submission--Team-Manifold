# CAD surface-intersection tolerance audit

**Date:** 10 December 2026  
**Source robustness run:** [47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450)  
**Diagnostic run:** [48053699498](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48053699498)  
**Diagnostic artifact:** `sheet4-odd-ray-diagnostic`, artifact ID `16164761700`

## Finding

The failed narrow-beam CAD path analysis was caused by the old point-merging threshold, not by a Geant4 transport failure. In one sheet-4 ray, VTK returned two distinct surface intersections separated by **2.86102294921875 × 10⁻⁶ mm (2.86 nm)**. The old deduplication tolerance was 1 × 10⁻⁵ mm (10 nm), so it merged the pair, reducing the count from 18 to 17 and triggering the odd-intersection guard.

The two faces have opposite normal projections along the ray (approximately −0.57735 and +0.57735). That is consistent with an entry/exit pair around a very thin geometric interval, not two same-direction duplicate hits. The ray pair is retained at the revised 1 × 10⁻⁶ mm (1 nm) tolerance.

## Exact failing ray

The independent CAD ensemble used:
- Gaussian beam σx = 2.5 mm, σy = 1.5 mm;
- RMS divergences 0.25 and 0.10 mrad;
- seed 202612850;
- 20,000 generated rays;
- ray index 4798;
- entrance coordinate x = −1.5061260612 mm, y = −1.2061279445 mm;
- slopes tx = 0.1915448 mrad, ty = 0.1945472 mrad.

The two intersections were at:
- z = −7.9000015259 mm;
- z = −7.8999986649 mm.

Their z-separation is the 2.86 nm interval above. At 10 nm these become one unique point (17 total); at 1 nm, 0.1 nm and 0.01 nm they remain separate (18 total).

## Full-sample four-mesh tolerance scan

All four supplied STL geometries were tested against the same 20,000-ray sample. Results:

| Geometry | 10 nm: odd rays | 1 nm: odd rays | 0.1 nm: odd rays | 0.01 nm: odd rays |
|---|---:|---:|---:|---:|
| Network 4 mm | 0 | 0 | 0 | 0 |
| Network 8 mm | 0 | 0 | 0 | 0 |
| Sheet 4 mm | 1 | 0 | 0 | 0 |
| Sheet 8 mm | 0 | 0 | 0 | 0 |

At 10 nm, the sheet-4 analysis collapsed exactly one raw crossing pair; at 1 nm and below it collapsed none in this sample. All four geometries had 20,000 valid path values at 1 nm and below.

At 1 nm, the sheet-4 mean path was 8.07110283 mm and q95 was 10.53630377 mm. With 10 nm the anomalous ray was rejected, leaving 19,999 valid rays; the mean over those valid rays was 8.07111313 mm and q95 was 10.53635816 mm. The difference in aggregate values is tiny, but the important correction is that all generated rays are now accounted for rather than dropping the anomalous ray or accepting an odd crossing count.

The other three geometries have identical mean/q95 path summaries across all four tested tolerances. The exact-coordinate VTK feature-edge screen of sheet-4 found 0 boundary-edge segments and 0 non-manifold edge segments. This is a useful screen, not a mathematical proof of watertightness.

## Code correction and regression

The production constant `INTERSECTION_DEDUP_TOLERANCE_MM` is now 1 × 10⁻⁶ mm in `analysis/geometry_material_budget.py`. The function remains configurable for tests.

A regression test uses the actual supplied sheet-4 STL and regenerates ray 4798:
- at 10 nm, asserts 17 unique intersections and a non-finite path (the old failure);
- at 1 nm, asserts 18 intersections and a finite positive path.

The test ran in the geometry-analysis GitHub Actions workflow with VTK installed and passed. The run also passed the geometry-analysis regression suite and the source-mesh audit.

## Independent follow-up at alignment offsets

A separate geometry-only workflow [48471945105](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48471945105) completed successfully after the correction. It ran the regression suite, audited the original meshes, and generated four target-offset CAD path reports (x−0.5, x+0.5, y−0.5 and y+0.5 mm). Each report used 10,000 common incident rays across all four geometries: 16 geometry/offset combinations total.

All four reports recorded:
- all four geometries present;
- no odd-intersection geometries;
- all path values finite and nonnegative.

The exact regression test was included in the run's successful geometry-analysis regression step. This extends evidence beyond the single narrow-beam ray sample, although it is still a finite collection of geometry-only beam samples and not a proof for every possible ray or mesh.

## Scope and limits

- This correction changes only the numerical deduplication threshold for CAD line/surface intersections.
- It does not edit any STL, change the Geant4 physics list, alter raw hit CSVs, or modify classifier features.
- It does not establish that the four classes are reliably distinguishable.
- The Stage-B four-class validation gate remains failed (10/12 overall, sheet-4 recall 1/3).
- The original seven-condition Geant4 robustness run remains incomplete: the nominal and four offset target scenarios are fully analysed; narrow-beam target files exist and are now eligible for offline reprocessing; wide-beam empty references exist but the wide-beam target transport was never started.
- No new Geant4 simulation was run for this correction. No Stage-C fresh validation was launched; sealed final-test seeds remain untouched.

The six-scenario offline replay is separately tracking at [post-processing run 48472030295](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/48472030295). It uses the original archived hit files, processes six target-available scenarios, and explicitly excludes the unavailable wide-beam target scenario.
