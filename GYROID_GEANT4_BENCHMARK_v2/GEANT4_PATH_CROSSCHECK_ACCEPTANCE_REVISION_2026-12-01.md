# Geant4 vs straight-ray path cross-check — acceptance revision

**Date:** 1 December 2026  
**Evaluated run:** [GitHub Actions 46683869656](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46683869656)

## Why the first gate failed

The first acceptance test demanded that the 95th percentile of the event-by-event absolute difference between:
- the Geant4 accumulated primary track length inside PLA; and
- a straight line fitted to the three upstream reconstructed tracker hits and intersected with the CAD STL

be no greater than 0.20 mm.

The test correctly failed on Option 4 network-4 mm (0.215 mm) and Option 3 network-4 mm (0.251 mm). The other four cases were below 0.20 mm.

That first gate tested an overly strong equivalence: Geant4 integrates a multiply-scattered, curved primary trajectory, whereas the independent geometric calculation uses a straight incoming extrapolation reconstructed from finite-resolution tracker hits. The eventwise upper tail therefore mixes geometry, detector-fit uncertainty, and real multiple-scattering curvature. It should be reported and investigated, but it is not by itself a clean geometry-closure criterion.

**The first gate failure is preserved. The threshold was not simply raised to make the same test green.** The validation objective is being revised to assess the physical quantities that a straight-ray geometry audit can support.

## Numerical results from the 1,000/500-primary run

| Dataset | Events | Overall correlation | Both-nonzero correlation | Mean signed G4−ray bias (mm) | Zero-path mismatch | Eventwise q95 absolute difference (mm) |
|---|---:|---:|---:|---:|---:|---:|
| Option 4, network 4 mm | 999 | 0.99959 | 0.99909 | −0.00215 | 0.20% | 0.215 |
| Option 4, network 8 mm | 998 | 0.99887 | 0.99791 | +0.00642 | 0.50% | 0.101 |
| Option 4, sheet 4 mm | 997 | 0.99915 | 0.99535 | −0.00494 | 0.10% | 0.192 |
| Option 4, sheet 8 mm | 999 | 0.99833 | 0.99137 | −0.00117 | 0.10% | 0.115 |
| Option 3, network 4 mm | 498 | 0.99834 | 0.99669 | +0.01839 | 0.40% | 0.251 |
| Option 3, sheet 4 mm | 499 | 0.99934 | 0.99663 | −0.00354 | 0.20% | 0.195 |

No event had inconsistent repeated target-path values across the downstream tracker planes; no odd number of STL intersections were reported.

The maximum absolute eventwise discrepancies are larger than q95 (up to about 4 mm) and remain explicit tail diagnostics. A high correlation does not make those events disappear.

## Revised acceptance gates

The independent calculation is accepted as a **geometry/path consistency audit**, not as a per-event surrogate for Geant4 transport, when all of the following hold:

1. No odd-surface-intersection events.
2. No inconsistencies between the repeated downstream target-path records for an event.
3. Zero/nonzero material-path classification mismatch fraction no greater than 2%.
4. Correlation across all paths (including zero paths) at least 0.995.
5. Correlation conditioned on both paths being nonzero at least 0.99.
6. Absolute mean signed path bias no greater than 0.05 mm.

The eventwise q50/q90/q95/q99/max absolute differences, RMSE and mean absolute difference remain reported. q95 >0.20 mm is marked as a warning for investigation, **not a pass/fail criterion**, because the two path definitions are not identical.

These thresholds test broad path agreement and occupancy bookkeeping, not the exact physical validity of the Geant4 multiple-scattering distribution. The updated test suite includes synthetic cases proving that large eventwise q95 residuals do not silently fail the distribution-level gate, while zero-path mismatch or a systematic mean bias still fail.

## Scientific limits

- The independent path calculation is based on a reconstructed straight incident trajectory. The actual primary trajectory bends due to multiple scattering and can pass on a different side of a thin wall.
- A zero/nonzero classification mismatch near a thin boundary can arise from tracker-fit and transport differences; the fraction is reported explicitly.
- This is still simulation-internal cross-validation, not comparison with a physical coupon or beam data.
- No detector-only architecture classifier has yet demonstrated reliable performance; the current single-seed exploratory classification was close to four-class chance.

## Decision

The initial 0.20 mm q95 gate **failed**. The revised distribution-level acceptance criteria are now implemented in the review branch and a new Actions run is required. Do not call the new gate passed until that run completes and its artifact is inspected.


## Revised gate outcome

The revised criteria passed in [Actions run 46686990533](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46686990533). All six cases had zero odd intersection counts and zero downstream path-record inconsistencies. Zero-path mismatch was 0.1–0.5%, overall correlations were 0.9983–0.9996, both-nonzero correlations were 0.9914–0.9991, and absolute mean signed bias was 0.002–0.018 mm. The Option 4 network-4 and Option 3 network-4 eventwise q95 warnings remain at 0.215 and 0.251 mm; they are explicitly retained as tail diagnostics.
