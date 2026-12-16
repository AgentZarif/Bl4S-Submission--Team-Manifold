# AlSi10Mg versus porous-alumina gyroid material pilot

**Date:** 15 December 2026  
**Status:** completed simulation campaign; not physical validation or material approval.

## 1. Reproducibility record

The canonical campaign is GitHub Actions run [49468162946](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49468162946), evaluated from source commit `9a2b99ebc2cdf25f1bb689b2bc67d10c27a95e50`.

- Geant4 11.4.3, electromagnetic Option 4.
- 2 target material models × 5 independent seed blocks × 5 acquisitions per block = 50 transport runs.
- Each block: one empty reference and one run for each of network-4, network-8, sheet-4 and sheet-8.
- 12,000 primary electrons requested per acquisition.
- 3.2 GeV/c electron momentum; ELSA-style Gaussian beam scenario (σx = 4 mm, σy = 2 mm; RMS divergences 0.5 and 0.2 mrad).
- Six idealized 50 μm silicon planes at z = −75, −50, −25, +25, +50 and +75 mm; 3 μm Gaussian hit smearing; 20 × 10 mm² active area.
- Analysis uses the fixed 16 × 8 mm² fiducial window.
- 101 Python regression tests passed; Geant4 Option 4 compiled.
- The workflow verified 50 run-metadata files, 50 hit CSV files, 100 SHA-256 digests and five seed blocks for both materials. Across the 50 acquisitions, the evaluator reconstructed 10,863–10,980 **complete six-plane tracks that also passed the fixed 16 × 8 mm² incoming-intercept fiducial cut** per run, from 12,000 requested primaries. This is the window-filtered field `complete_six_plane_tracks_in_window`; it is not the uncut six-plane hit-event count or a detector-acceptance measurement.



### Six-plane hit counts before and after the fiducial cut

The evaluator now records two separate quantities. `complete_six_plane_events_before_window` counts recorded event IDs with a hit row on each of the six planes, before applying the 16 × 8 mm² incoming-intercept cut. `complete_six_plane_tracks_in_window` is the subset whose reconstructed upstream intercept satisfies `|x0| <= 8 mm` and `|y0| <= 4 mm`. An event with no recorded tracker hits is absent from the hit CSV and is therefore not in the pre-window count; each run requested 12,000 primaries.

An offline re-audit of the 50 raw hit CSVs in the checksum-verified Actions artifact gave:

| Acquisition group | Number of distinct event banks | Six-plane hit events before window (mean; range) | Complete tracks after 16 × 8 mm² cut (mean; range) |
|---|---:|---:|---:|
| Empty references | 5 unique seed banks | 11,687.4 (11,674–11,700) | 10,914.8 (10,897–10,926) |
| Target runs | 40 | 11,677.03 (11,652–11,718) | 10,922.2 (10,863–10,980) |

The five empty-reference CSVs are byte-identical between the two material-labelled folders for each seed, so they are five unique event banks rather than ten independent empty samples. Across all 50 stored acquisitions, the pre-window count range is 11,652–11,718 and the window-filtered count range is 10,863–10,980; the latter is the range quoted above and is not an uncut six-plane count.

For context, the analytic centred empty-beam model predicts 97.483% all-six-plane geometric containment and 91.104% containment in the 16 × 8 mm² incoming-intercept window. The five unique empty-reference banks average 97.395% (11,687.4/12,000) and 90.957% (10,914.8/12,000), respectively. These are close consistency checks under the same idealized Geant4 scenario, not a facility measurement or a detector-efficiency estimate. The target-run counts are descriptive only; this campaign did not preregister them as a separate powered outcome, so no causal or material-dependent acceptance claim is made from these count differences.

The uploaded artifact is `alsi10mg-gyroid-five-block-material-pilot` (113,099,497 bytes; artifact ID `16852562203`). Its GitHub artifact digest is:

`sha256:9c620b62db2c727204c4e2c166a8cc5e9397dcba307091c2bc45240206123bf2`

The downloaded archive was checked against the digest; all 50 hit CSV digests and 50 metadata digests inside the evaluator report were independently rechecked with zero mismatches. The archive contains the raw run files, per-run metadata, mesh preflight audit and `material_comparison.json`.

## 2. Material definitions used

| Geant4 material model | Density | Radiation length X₀ |
|---|---:|---:|
| `AlSi10Mg_Nominal` | 2.67 g/cm³ | 89.074 mm |
| `Al2O3_DLP_Sintered_Approx` | 3.04 g/cm³ | 91.9075 mm |

The AlSi10Mg model uses nominal mass fractions 90.0% Al, 9.7% Si and 0.3% Mg. This is a simulation surrogate, not a supplier certificate, powder-batch composition or measured as-built coupon density. The alumina is an effective porous-wall approximation. Neither material has been approved by a host facility, purchased or manufactured as a project coupon.

## 3. Primary observable and estimator

The evaluator reconstructed six-plane tracks using only the hit columns `event`, `plane`, `x_mm` and `y_mm`. It ignores Geant4 truth angles and the internal `target_path_mm` diagnostic.

For each run and projection, the primary summary is the whole-window central-68% half-width:

`W68 = [Q84(Δθ) − Q16(Δθ)] / 2`

Each specimen's matched-empty response is `ΔW68 = W68(target) − W68(empty)`. The architecture contrast is the difference of the mean sheet and network ΔW68 across the two nominal pitch levels. The pitch contrast and architecture×pitch interaction are also reported. The independent seed block—not the individual track—is the uncertainty unit. Intervals below are two-sided 95% Student-t intervals across five seed-block estimates. A statistical audit on 15 December 2026 corrected an off-by-one lookup: the critical-value table is keyed by sample count, but the earlier evaluator indexed it by degrees of freedom. The corrected five-block critical value is t(0.975, 4) = 2.776445. Block means, standard deviations and point estimates are unchanged; all intervals in this report have been recalculated. The pre-correction `material_comparison.json` embedded in the original uploaded artifact contains superseded, too-wide intervals; rerun the evaluator with the corrected code to regenerate that JSON.

## 4. Results

### Architecture contrast: sheet minus network

| Material model | Projection | Mean contrast (mrad) | 95% t interval (mrad) | Seed blocks positive |
|---|---|---:|---:|---:|
| AlSi10Mg | x | +0.05917 | [+0.03632, +0.08202] | 5/5 |
| AlSi10Mg | y | +0.04953 | [+0.03954, +0.05951] | 5/5 |
| Porous alumina | x | +0.04047 | [+0.01923, +0.06172] | 5/5 |
| Porous alumina | y | +0.05659 | [+0.03723, +0.07594] | 5/5 |

Under this particular Geant4 and detector-response setup, the sheet-labelled specimens have a larger target-minus-empty central-68% width increment than the network-labelled specimens in both projections, for both material models. These are model-dependent finite-specimen contrasts, not measurements and not proof of a pure topology/architecture effect.

### Pitch contrast: 4 mm minus 8 mm

| Material model | Projection | Mean contrast (mrad) | 95% t interval (mrad) |
|---|---|---:|---:|
| AlSi10Mg | x | −0.00042 | [−0.02396, +0.02313] |
| AlSi10Mg | y | +0.00419 | [−0.01113, +0.01952] |
| Porous alumina | x | −0.00679 | [−0.02149, +0.00791] |
| Porous alumina | y | −0.00692 | [−0.02299, +0.00915] |

All four pitch intervals include zero. This pilot does not resolve a pitch effect.

### Architecture×pitch interaction

All four interaction intervals also include zero:

| Material model | Projection | Mean interaction (mrad) | 95% t interval (mrad) |
|---|---|---:|---:|
| AlSi10Mg | x | +0.00664 | [−0.02543, +0.03872] |
| AlSi10Mg | y | −0.00072 | [−0.02342, +0.02198] |
| Porous alumina | x | +0.00372 | [−0.02163, +0.02908] |
| Porous alumina | y | +0.00648 | [−0.00985, +0.02281] |

### Sensitivity to the material model

The paired comparison uses identical five seed groups and the sign convention “porous alumina minus AlSi10Mg.” The change in the architecture contrast was:

| Projection | Mean material-model difference (mrad) | 95% t interval (mrad) |
|---|---:|---:|
| x | −0.01870 | [−0.03639, −0.00100] |
| y | +0.00706 | [−0.01787, +0.03199] |

The corrected x interval excludes zero by a narrow margin, while the y interval includes zero. This is a paired difference between two nominal Geant4 material models, not evidence about the real supplier alloy. The x-axis distinction is not robust to the higher hit-resolution scenarios in the [tracker angular-resolution audit](TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md): at 4–6 μm per-hit coordinate RMS, the paired x intervals overlap zero. This does not cover other alloy chemistries, density errors, porosity, print defects, detector calibration, alignment, or beamline systematics.

## 5. What the pilot establishes—and what it does not

**Established:** the Geant4 code can instantiate the two named target materials; all four supplied STL geometries ran under both models; the fixed-window hit-only reconstruction completed across five seed groups; the paired material analysis and its checksums are reproducible; the simulated architecture contrast is positive in both projections for both material surrogates; the simulated pitch and interaction contrasts are unresolved at this sample of seed blocks.

**Not established:**

1. This is not a facility-matched simulation. The telescope plane locations, sensor thickness, hit smearing, trigger and beam profile remain scenario inputs, not operator-confirmed values.
2. The results do not predict a real beam measurement with calibrated uncertainties. They omit facility alignment, detector efficiency/dead areas, rolling-shutter/trigger effects, beam backgrounds and physical run-to-run drift.
3. The CAD solid fractions differ slightly. A 2×2 design with one geometry per cell is saturated; architecture, pitch, their interaction and a separate solid-fraction covariate cannot all be identified independently. The observed effect is a contrast among the four supplied finite CAD specimens, not an isolated causal topology effect.
4. The Stage-B four-class classifier failed its predeclared per-class recall gate (sheet-4 recall 1/3). This material pilot does not reverse that result or validate four-class classification.
5. The five seed blocks quantify variability conditional on this simulation setup; they do not include physical coupon variation or uncertainty in material and detector inputs.
6. The material surrogates are not selected supplier products. There is no safety approval, purchase quote, manufacturing partner, or measured as-built density.

## 6. Consequence for the experiment concept

The present evidence supports focusing the proposal on a limited, measurement-first comparison of the network-labelled versus sheet-labelled specimens using reconstructed projected angular widths. Pitch should remain secondary, and four-class classification should not be the success criterion.

The next simulation improvement should not be another classifier or a larger number of arbitrary seeds. It should replace the assumed beam, telescope, readout and alignment inputs with the actual assigned facility's technical values, then rerun the same frozen hit-only analysis. The physical samples must also be weighed and dimensioned, and the exact alloy/process accepted in writing, before any material-specific experimental prediction is claimed.

## 7. Reproduction

The exact evaluator is `reports/evaluate_material_pilot.py`; it reports both `complete_six_plane_events_before_window` (events with all six tracker-plane hits before the fiducial cut) and `complete_six_plane_tracks_in_window` (the subset whose reconstructed incoming intercept lies inside the fixed 16 × 8 mm² window). Events with no recorded tracker hits cannot be counted from the hit CSV alone. Tests are in `tests/test_material_pilot.py`. The CI workflow is `.github/workflows/alsi10mg-material-pilot.yml` and is now **manual-only** to avoid accidentally launching another 50-run campaign on every code change.

After downloading and extracting the Actions artifact into a results directory, rerun:

```bash
python reports/evaluate_material_pilot.py \
  --results-root results/material_pilot \
  --seeds 202612520 202612521 202612522 202612523 202612524 \
  --output results/material_pilot/material_comparison.json
```

The artifact layout is `results/material_pilot/{alsi10mg,alumina}/...`; rename or move the extracted top-level folders into that layout before using the command above. The report schema is `gyroid-material-mcs-pilot-1.0`.

The 3.24 μm reference scenario is motivated by the published MIMOSA26
intrinsic single-point resolution of \(3.24\pm0.09\;\mu\mathrm m\)
(Jansen et al., [EUDET-type telescope performance](https://doi.org/10.1140/epjti/s40485-016-0033-2)).
That study's separate 1.83 μm track-pointing result was obtained at 5 GeV
with 20 mm plane spacing and is not used as the point-smearing input here.
ANEMONE is an EUDET-type replica, but facility-specific threshold and
alignment calibration remain unconfirmed.

## 8. Tracker angular-resolution sensitivity

The simulation assumes independent 3 μm RMS x/y coordinate smearing at each tracker plane. A reduced-order augmentation of the checksum-verified hit CSVs increased the total per-hit coordinate RMS to 3.24, 4, 5 and 6 μm, re-ran the exact six-plane slope reconstruction and 16 × 8 mm² incoming-intercept selection, and recomputed the matched-empty W68 contrasts. Twelve noise augmentations were averaged within each of the original five seed blocks; the five original seed blocks remain the uncertainty unit. This does not create new independent physics or Geant4 blocks.

All four sheet-minus-network architecture point estimates remained positive, and their corrected five-block 95% Student-t intervals remained above zero through the 6 μm scenario. The paired x-axis difference between the two nominal material models, however, already overlaps zero at the 3.24 μm MIMOSA26 intrinsic point-resolution reference and continues to do so at 4–6 μm. The 3.24 μm value is a literature-grounded reference for MIMOSA26 intrinsic single-point resolution, not a measured ANEMONE calibration. Full formulas, tables, reproducibility command and limitations are in [TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md](TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md). This is a reduced-order sensitivity exercise, not a measured ANEMONE resolution or a Geant4 re-transport.

### Corrected machine-readable outputs (16 December 2026)

After the Student-t correction and the 3.24 μm MIMOSA26 reference were merged, the post-merge workflow [49728358196](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49728358196) regenerated both output JSON files from the checksum-pinned original hit artifact. All regression, compile, source-download checksum, corrected-evaluator, and 3/3.24/4/5/6 μm sensitivity steps passed.

- GitHub Actions output artifact: **16966293255** (material-pilot-corrected-statistics-and-resolution-audit), archive SHA-256: `bc0ea4f4c4793cbb3317614d2d98fc5895ed7167bdf9ab5a80ddd28eaf510d9d`.
- material-pilot-corrected.json SHA-256: `c131aa66d896b52ce9d394f9e472c30dfa7caddbfc109864a905a667612c21d3`.
- material-resolution-sensitivity.json SHA-256: `dfd4ed8bddd6ac7c421c3ad638c0f898b41ad162c8967d898dcdbeea374f5f6a`.

The resolution output includes the 3.24 μm literature-reference scenario in addition to the 3, 4, 5 and 6 μm scenarios. Its 3.24 μm paired x-axis material-model difference is −0.01610 mrad with 95% interval [−0.03412, +0.00193], so the nominal 3 μm x-only interval exclusion is no longer present at the literature-reference point. These outputs remain reduced-order sensitivity calculations and simulation summaries, not facility measurements.

### Canonical post-merge outputs (16 December 2026)

The corrected material-pilot and resolution JSON were regenerated on `main` from the checksum-pinned original hit artifact in [Actions run 49731917944](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917944). Output artifact 16968024868; archive SHA-256 `1724d65cdfc38aa5d68cb8fd111f451bb5a32905911366fed7bab3c10698cbbb`. Inner JSON hashes: material-pilot-corrected.json `189392c9e7d042509a2c868601b51eea23c64944a02144508b77d2d80e2df215`; material-resolution-sensitivity.json `dfd4ed8bddd6ac7c421c3ad638c0f898b41ad162c8967d898dcdbeea374f5f6a`.
