# Merged-main Geant4 smoke and path-validation audit

**Date:** 2 December 2026  
**Workflow:** Geant4 gyroid STL transport smoke test  
**Actions run:** [46883877174](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46883877174)  
**Source revision:** `027ae4e0d15cd38cc6dd86a825762971677ea35f` (merge commit for PR #1)  
**Artifact:** `gyroid-geant4-stl-smoke`, artifact ID `15604702591`  
**Result:** successful

## Scope

This run verifies that the merged source still builds under Geant4 EM Options 3 and 4, runs representative gyroid geometries, passes the available hit-analysis regression tests, screens the four binary STL files, and checks Geant4 primary target paths against an independent VTK straight-ray intersection calculation.

It is **not** a detector-level classifier validation, a physical measurement, a proof of material equivalence, or a full validation of the ELSA setup.

## Test and mesh results

- All 6 analysis regression tests passed.
- All 4 supplied STL structural screens passed.
- Every STL had zero degenerate facets, zero zero-normal facets, and zero facet-normal/winding mismatches.
- All bounds matched the intended 16 × 16 × 16 mm³ coupon (x,y = −8…+8 mm; z = 0…16 mm).
- Signed-volume solid fractions were:
  - network-4 mm: 49.9399%;
  - network-8 mm: 49.9422%;
  - sheet-4 mm: 50.3133%;
  - sheet-8 mm: 50.0190%.

The mesh audit is a facet/bounds/winding/signed-volume screen. It does not claim a formal edge-closure proof; Geant4 runtime structure checks remain separately required.

## Independent path comparison

The path cross-check compared 4 EM Option 4 geometries and 2 representative EM Option 3 geometries, for 4,990 event records in total.

| Quantity | Observed range across 6 cases |
|---|---:|
| Overall Pearson path correlation | 0.997231–0.999642 |
| Pearson correlation when both paths are nonzero | 0.992897–0.998994 |
| Mean signed Geant4-minus-ray path bias | −0.01298 to +0.00603 mm |
| Zero-path classification mismatch | 0–0.4008% |

All six cases passed the predeclared geometry/path-consistency gates:
- no odd ray/STL intersection counts;
- no downstream target-path bookkeeping inconsistencies;
- zero-path classification mismatch no greater than 2%;
- overall path correlation at least 0.995;
- correlation conditioned on both paths being nonzero at least 0.99;
- absolute mean signed path bias no greater than 0.05 mm.

### Tail diagnostics retained

Three of six cases exceeded the diagnostic q95 absolute-discrepancy warning level of 0.20 mm:

| Case | q95 absolute difference |
|---|---:|
| EM Option 4, network-4 mm | 0.21356 mm |
| EM Option 4, sheet-4 mm | 0.25792 mm |
| EM Option 3, sheet-4 mm | 0.21483 mm |

The largest q95 was 0.25792 mm. The largest single eventwise absolute difference was 6.99991 mm in the EM Option 4 network-4 mm case. These tails are preserved in the raw JSON and must not be omitted from any technical account.

The q95/q99 values are diagnostics rather than equality gates because the two calculations are not identical observables: VTK intersects a straight incoming line fitted from upstream tracker hits, whereas Geant4 sums the actual primary step length, including the trajectory's multiple-scattering curvature inside the material. The acceptance gates instead test correlation, mean bias, zero-material classification, and internal bookkeeping consistency. This is a geometry/path consistency result, not evidence that the straight-line and curved transport paths coincide event by event.

## Scientific interpretation

The merged Geant4 geometry and path-accounting pipeline has passed its current software-level checks. The result supports continuing to use the STL geometries for controlled simulation studies, with the retained tail warnings visible.

It does **not** establish that the four gyroid classes can be distinguished from detector hits. In particular:
- a correct Geant4 material-path calculation is not itself an experimentally available feature;
- the classifier must remain based on tracker hits and reconstructed angular deflections, not `target_path_mm` or truth columns;
- the ELSA Gaussian-beam campaign is a separate, still-pending transport study;
- actual beam profiles, telescope material/response, readout rate and target-material safety remain unconfirmed facility inputs.

## Reproduction

Download the Actions artifact from run 46883877174. Key files:
- `tests.log` — six analysis regression tests;
- `mesh_audit/mesh_audit.json` — STL structural screen;
- `path_crosscheck/path_crosscheck.json` — complete per-case path correlations, zero-path statistics, tail diagnostics and acceptance gates;
- `opt3/` and `opt4/` — representative run logs, metadata, hit CSVs and angle analyses.

The complete raw result is retained in the GitHub Actions artifact; this report is a numerical summary, not a replacement for the artifact.

## Merge reproducibility comparison

The artifact from pre-merge branch smoke run [46876799638](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46876799638), artifact ID `15601046751`, was compared with the merged-main artifact from run 46883877174, artifact ID `15604702591`.

Both archives contain the same 49 file paths. **47 of 49 files are byte-for-byte identical**, including the complete path-crosscheck JSON, mesh audit, test log, material metadata, representative target hit CSVs, angle-analysis JSONs, run logs, and compiled build logs. The only two differences are the CMake configure logs, each differing only in the reported wall time for the final configure step (1.0 s versus 1.5 s for EM Option 4; 1.0 s versus 1.3 s for EM Option 3).

This confirms that the merged-main revision reproduces the earlier successful smoke outputs for the fixed seeds and configuration. It is a software/run reproducibility comparison, not an independent-seed physics validation.
