# Seven-condition detector robustness campaign: partial results and failure audit

**Date:** 8 December 2026  
**Source run:** [GitHub Actions 47980121450](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47980121450)  
**Artifact:** `elsa-gyroid-detector-robustness`, artifact ID `16138103482`

## Executive status

The seven-condition Geant4 robustness workflow **completed with failure**, not success. The failure occurred in the independent CAD straight-ray path analysis after the narrow-beam Geant4 target runs had completed. It was not a Geant4 transport exception.

The artifact contains:
- Five fully processed scenarios: nominal beam and the four known ±0.5 mm x/y target-offset scenarios.
- All four target geometries and all three seed groups for the narrow-beam scenario, but no narrow-beam CAD path report or detector/CAD comparison.
- Three wide-beam empty-reference runs, but no wide-beam target runs.

No new transport was started during this audit. No STL was modified. Stage-C validation was not launched, and sealed final-test seed groups remain untouched.

## Exact failure

The workflow failed in `analysis/geometry_material_budget.py` during the CAD-only ray analysis for the **narrow-beam** scenario:

```
RuntimeError: sheet4: 1 rays produced an odd number of unique surface intersections;
first indices=[4798].
```

The ray sample used the narrow-beam CAD ensemble (20,000 rays, seed `202612850`). The analysis deliberately rejects an odd number of unique surface crossings rather than guessing a path length or silently dropping the ray. This is the correct fail-fast behavior until the cause is understood.

The original STL audit passed its facet, bounds, winding, signed-volume and degeneracy screens. However, that audit explicitly does not prove watertight edge closure. The present evidence therefore does **not** establish whether this was a grazing/tangent-intersection numerical case or a mesh-closure issue. The failure is a CAD ray-intersection audit issue; it is not evidence that Geant4 transport failed.

The target-hit files for narrow beam were written before the CAD-analysis error. The workflow then stopped before starting the wide-beam target loop. The completion-triggered post-processing run [47994004569](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/47994004569) was skipped.

## Campaign accounting

| Component | Planned | Present in artifact | Status |
|---|---:|---:|---|
| Target scenarios | 7 | 6 have target files | Wide-beam targets were not started |
| Target runs | 84 (4 geometries × 3 seeds × 7 conditions) | 72 | 60,000 wide-beam target primaries absent |
| Target primaries | 420,000 | 360,000 | Nominal, four offsets and narrow |
| Empty-reference primaries | 45,000 | 45,000 | Nominal, narrow and wide references present |
| Fully processed conditions | 7 | 5 | Narrow CAD analysis failed; wide targets absent |

Each completed target dataset requested 5,000 primary electrons. The five processed conditions are nominal, x offset −0.5 mm, x offset +0.5 mm, y offset −0.5 mm and y offset +0.5 mm. The narrow condition has all 12 target hit files (four geometries by three seeds), but is not included in the correlation analysis below.

## Results from the five fully processed conditions

The table gives the **range of pooled seed-average Pearson correlations** across the five conditions and the three detector observables:
- central-68% width of Δθx;
- central-68% width of Δθy;
- median radial deflection.

The two CAD descriptors are mean solid path length and zero-path fraction. Valid spatial-cell counts were approximately 117–122 per map. Individual seed-group correlations showed the same broad ordering: strong positive mean-path correspondence for both network geometries, weak/variable correspondence for sheet-4, and intermediate positive correspondence for sheet-8.

| Geometry | Mean-path correlation range | Zero-path-fraction correlation range | Reading |
|---|---:|---:|---|
| Network 4 mm | +0.827 to +0.919 | −0.880 to −0.752 | Strong spatial correspondence |
| Network 8 mm | +0.833 to +0.946 | −0.802 to −0.702 | Strong spatial correspondence |
| Sheet 4 mm | −0.302 to +0.157 | −0.131 to +0.095 | Weak or unresolved correspondence |
| Sheet 8 mm | +0.380 to +0.657 | −0.428 to −0.221 | Intermediate correspondence |

These are descriptive correlations across spatial cells, not independent-cell significance tests, causal estimates, or classifier accuracy. The ±0.5 mm conditions use the known imposed target offsets for target-relative coordinate registration; they do not test blind offset estimation.

## What can and cannot be concluded

1. In the nominal beam and four known-offset simulations, network-4 and network-8 show reproducible spatial correspondence between hit-only scattering summaries and independent CAD path descriptors.
2. Sheet-8 is weaker but remains intermediate; sheet-4 remains weak across these conditions.
3. These results do not show that the four geometries can be classified reliably. The independent Stage-B four-class validation remains failed at 10/12 overall, with sheet-4 recall 1/3.
4. Beam-width sensitivity is not established: narrow-beam hit data exist but the CAD comparison stopped at the intersection audit, and wide-beam target data do not exist.
5. The offset analysis is a registered best-case sensitivity test because the imposed offset is supplied to post-processing. It is not proof of tolerance to an unknown real alignment error.
6. All results are Geant4 simulation evidence with the provisional material and beam model, not measured ELSA beam data or proof of physical coupon acceptance.

## Next safe steps

- Investigate the sheet-4 odd-intersection ray without changing or silently filtering the geometry data. In particular, distinguish a tangent/grazing ray from an actual mesh closure defect.
- Add a regression test for the discovered intersection case and document any revised intersection rule before reprocessing the already-generated narrow-beam hit files.
- Only after that audit passes, run the narrow-beam post-processing on archived hit data (no Geant4 rerun required).
- The missing wide-beam target transport is a separate remaining campaign condition and must not be started without explicit authorization for the additional simulation.
- Keep Stage-C and the sealed final-test seeds on hold.

## Reproducibility

Raw inputs and run metadata are in Actions artifact `16138103482`. The five completed scenario reports are:
- `nominal/detector_cad_correlations.json`
- `offset_xm05/detector_cad_correlations.json`
- `offset_xp05/detector_cad_correlations.json`
- `offset_ym05/detector_cad_correlations.json`
- `offset_yp05/detector_cad_correlations.json`

The artifact is retained for 90 days. The source workflow is `.github/workflows/elsa-gyroid-robustness.yml`.
