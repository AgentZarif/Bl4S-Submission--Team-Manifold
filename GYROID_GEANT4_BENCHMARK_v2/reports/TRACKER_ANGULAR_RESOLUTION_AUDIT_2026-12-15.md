# Tracker angular-resolution and material-pilot sensitivity audit

**Date:** 15 December 2026  
**Status:** reduced-order hit-coordinate sensitivity analysis; no new Geant4 transport and no facility measurement.

## 1. What the 3 μm simulation input implies

The material-pilot Geant4 configuration places six idealized tracker planes at
\(z=(-75,-50,-25,+25,+50,+75)\) mm. The reconstruction fits one straight
line to the first three points and another to the last three, then forms
\(\Delta\theta=\hat\theta_{\rm down}-\hat\theta_{\rm up}\).
The existing simulation applies independent Gaussian x/y hit-coordinate
smearing with a nominal RMS of 3 μm at each plane.

For either three-plane group,

\[
S_{zz}=\sum_i(z_i-\bar z)^2
=(-25)^2+0^2+25^2=1250\;\mathrm{mm}^2.
\]

If each plane's coordinate error is independent with RMS
\(\sigma_{\rm hit}\), the least-squares slope variance is
\(\sigma_{\rm hit}^2/S_{zz}\). The upstream and downstream groups use
disjoint hits, so their measurement errors are independent:

\[
\sigma_{\Delta\theta,\rm meas}
=\sigma_{\rm hit}
\sqrt{\frac{1}{1250}+\frac{1}{1250}}.
\]

When \(\sigma_{\rm hit}\) is expressed in μm, the result in mrad is
particularly simple:

\[
\boxed{\sigma_{\Delta\theta,\rm meas}=0.04\,
\sigma_{\rm hit}(\mu\mathrm m)\;\mathrm{mrad}.}
\]

For a purely Gaussian measurement-noise distribution, the central-68%
half-width is \(W_{68}=0.994458\,\sigma\). This is a single-track
measurement-noise contribution, not a predicted target scattering width.

| Per-plane hit-coordinate RMS (μm) | RMS error in \(\Delta\theta\) (mrad) | Pure-noise Gaussian \(W_{68}\) (mrad) |
|---:|---:|---:|
| 1 | 0.040 | 0.03978 |
| 2 | 0.080 | 0.07956 |
| 3 | 0.1200 | 0.11933 |
| 3.24 | 0.1296 | 0.12888 |
| 4 | 0.1600 | 0.15911 |
| 5 | 0.2000 | 0.19889 |
| 6 | 0.2400 | 0.23867 |

This calculation assumes independent point errors with equal variance in all
six planes. It does not include correlations, alignment, scattering in the
telescope planes, hit association, dead areas or reconstruction losses.

## 2. Do not identify this directly with ELSA's “few μm” phrase

The BL4S ELSA documentation describes ANEMONE's telescope tracking resolution
as a few micrometres. That wording is not a measured per-plane, single-hit
RMS residual, and it cannot be substituted directly for
\(\sigma_{\rm hit}\) in the formula above. The simulation's 3 μm value is
an assumed independent coordinate smearing at each idealized plane. The
facility must clarify whether the quoted resolution is a per-plane point
resolution, a reconstructed telescope track resolution at a reference
surface, or another performance metric.

### Published MIMOSA26 point-resolution reference

Jansen et al., *Performance of the EUDET-type beam telescopes* (EPJ Techniques and Instrumentation 3, 7; 2016; [doi:10.1140/epjti/s40485-016-0033-2](https://doi.org/10.1140/epjti/s40485-016-0033-2)), report a mean MIMOSA26 **intrinsic single-point resolution** of \(3.24\pm0.09\;\mu\mathrm m\) across six sensors. The same paper separately estimates a **track-pointing resolution** of \(1.83\pm0.03\;\mu\mathrm m\) halfway between the two inner planes for a 5 GeV electron/positron beam and an equidistant 20 mm plane spacing. It notes that track pointing worsens at lower beam energy because multiple scattering increases. The paper explicitly lists ANEMONE at ELSA among the EUDET-type telescope replicas based on MIMOSA26 sensors and the same DAQ framework.

The BL4S ELSA feasibility prompt independently lists six MIMOSA26 planes, 18.4 μm pitch, 115 μs rolling-shutter readout and “a few μm” tracking spatial resolution ([official ELSA feasibility prompt](https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf)). These sources support 3.24 μm as a literature-grounded **sensor point-resolution reference scenario**, but do not establish the current ANEMONE calibration, threshold setting, plane alignment or resolution at the assigned beam conditions. In particular, the published 1.83 μm track-pointing value is not transferable to this project's different assumed plane spacing, target gap and 3.2 GeV beam.

The audit now includes a 3.24 μm total per-plane coordinate-RMS scenario. Starting from the archived 3.00 μm simulation smearing, it adds independent Gaussian noise with \(\sqrt{3.24^2-3.00^2}=1.2238\;\mu\mathrm m\) RMS per coordinate and plane. This is a reduced-order sensitivity scenario, not a change to Geant4 or a claim that ELSA has measured exactly 3.24 μm.

## 3. Reduced-order hit-resolution augmentation

The 50 raw hit CSVs from the checksum-verified material-pilot artifact
(artifact ID 16852562203, SHA-256
9c620b62db2c727204c4c2e166a8cc5e9397dcba307091c2bc45240206123bf2)
were used for a noise-only sensitivity screen. The original coordinates
already contain the 3 μm simulation smearing. To reach a larger total
per-hit RMS \(r\), the audit added independent Gaussian coordinate noise
with

\[
\sigma_{\rm added}=\sqrt{r^2-(3\;\mu\mathrm m)^2}.
\]

The original six-plane slope fits, upstream-intercept reconstruction and
fixed incoming-intercept fiducial \(|x_0|\leq8\) mm,
\(|y_0|\leq4\) mm were then reapplied. Each target's W68 was matched to
its same-seed empty reference. Twelve independently seeded noise
augmentations were run at each 3.24, 4, 5 and 6 μm scenario. The 12 augmented
results were averaged within each of the five original Geant4 seed blocks;
the five original blocks—not the noise augmentations—remain the uncertainty
unit. The 3 μm row is the original stored data with no extra noise.

### Sheet-minus-network architecture contrast

Values are mean contrasts in mrad with corrected two-sided 95% Student-t
intervals across the five independent seed blocks. At 4–6 μm, the interval
is calculated from each block's average over the 12 added-noise
augmentations. The final column is the across-augmentation standard
deviation of the grand mean; it is zero for the unaugmented 3 μm row.

| Total per-hit RMS (μm) | AlSi10Mg x | AlSi10Mg y | Porous alumina x | Porous alumina y | Across-augmentation SD range (mrad) |
|---:|---:|---:|---:|---:|---:|
| 3 | +0.05917 [+0.03632, +0.08202] | +0.04953 [+0.03954, +0.05951] | +0.04047 [+0.01923, +0.06172] | +0.05659 [+0.03723, +0.07594] | — |
| 3.24 | +0.05799 [+0.03444, +0.08155] | +0.05021 [+0.04040, +0.06002] | +0.04190 [+0.02230, +0.06149] | +0.05670 [+0.03941, +0.07398] | 0.00109–0.00152 |
| 4 | +0.05836 [+0.03512, +0.08160] | +0.05062 [+0.04108, +0.06017] | +0.04405 [+0.02262, +0.06549] | +0.05607 [+0.03829, +0.07385] | 0.00098–0.00179 |
| 5 | +0.05993 [+0.03559, +0.08427] | +0.05056 [+0.04036, +0.06076] | +0.04499 [+0.02307, +0.06691] | +0.05604 [+0.03671, +0.07536] | 0.00174–0.00202 |
| 6 | +0.06002 [+0.03534, +0.08469] | +0.05041 [+0.04043, +0.06040] | +0.04645 [+0.02316, +0.06973] | +0.05618 [+0.04055, +0.07182] | 0.00182–0.00336 |

The point estimates stay close to the original values, and all four
architecture-contrast intervals remain above zero at the 3.24 μm
literature-reference scenario and throughout the 4–6 μm
noise-augmentation scenarios. This is evidence of robustness to this one
independent-Gaussian coordinate-noise perturbation of the existing simulated
hit records; it is not independent experimental validation.

### Paired difference between nominal material models

The sign convention is porous alumina minus AlSi10Mg for the sheet-minus-
network architecture contrast.

| Total per-hit RMS (μm) | x difference (mrad), 95% interval | y difference (mrad), 95% interval |
|---:|---:|---:|
| 3 | −0.01870 [−0.03639, −0.00100] | +0.00706 [−0.01787, +0.03199] |
| 3.24 | −0.01610 [−0.03412, +0.00193] | +0.00648 [−0.01713, +0.03010] |
| 4 | −0.01431 [−0.03063, +0.00201] | +0.00545 [−0.01926, +0.03015] |
| 5 | −0.01494 [−0.03175, +0.00187] | +0.00548 [−0.02011, +0.03107] |
| 6 | −0.01357 [−0.03154, +0.00440] | +0.00577 [−0.01731, +0.02886] |

The nominal 3 μm x-axis interval excludes zero narrowly after the
Student-t correction, but the interval already overlaps zero at 3.24 μm,
the literature-grounded MIMOSA26 intrinsic point-resolution reference, and
continues to overlap zero in each 4–6 μm scenario. The apparent difference
between the two nominal material models is therefore not robust at the
literature-reference resolution. The y-axis paired difference
overlaps zero throughout.

## 4. Student-t interval correction made during this audit

The material-pilot evaluator's critical-value table was keyed by sample
count \(n\), but the earlier implementation indexed it using \(n-1\).
For five blocks this selected 3.182446 instead of the correct
\(t_{0.975,4}=2.776445\), making the earlier intervals approximately
14.6% wider. The evaluator and regression tests now use the correct
sample-count key. Point estimates, between-block standard deviations and
per-block values are unchanged; all intervals in the material-pilot report
have been replaced.

The original uploaded artifact is immutable and its embedded
material_comparison.json still contains the pre-correction intervals.
Re-run reports/evaluate_material_pilot.py with the current source to
regenerate that JSON before using it. The new noise-augmentation report can
be regenerated from the extracted artifact with:

python reports/reproduce_material_resolution_sensitivity.py --results-root /path/to/extracted-artifact --output /path/to/resolution-sensitivity.json

## 5. Limitations and next measurement needed

- This audit transforms existing hit coordinates. It does not rerun Geant4,
  alter the target geometry or simulate new detector transport.
- Noise is independent, Gaussian, equal in x and y, and identical in scale
  across planes. It does not model correlated alignment errors, non-Gaussian
  residuals, sensor dead regions, efficiency, rolling-shutter ambiguity,
  trigger association or time-dependent calibration.
- The five Geant4 seed blocks quantify variability conditional on the
  simulation. The 12 augmentation replicates are numerical perturbations,
  not new independent transport samples.
- The 4–6 μm values are scenario tests, not claims about ANEMONE's actual
  per-plane resolution.
- The W68 target-minus-empty response is not deconvolved into an intrinsic
  sample-only variance. Widths do not generally add linearly for
  non-Gaussian scattering distributions.

Before using these numbers as an experimental prediction, ask the facility
for the plane-by-plane spatial residuals or point-resolution estimate,
telescope alignment and covariance model, and track pointing resolution at
the sample plane. The current experiment concept should retain the
measurement-first target-minus-empty comparison and should not rely on the
nominal x-axis material-model difference.

## 6. Analytic sensitivity to intra-arm plane spacing

The current Geant4 tracker geometry uses three equally spaced planes in each
arm, with 25 mm spacing inside each arm and a 50 mm gap between the two
innermost planes (the assumed target region). For a plane spacing \(d\) and
fixed gap \(g=50\) mm, the idealized plane positions are

\[
\begin{aligned}
z_{\mathrm{up}}&=(-g/2-2d,\;-g/2-d,\;-g/2),\\
z_{\mathrm{down}}&=(+g/2,\;+g/2+d,\;+g/2+2d).
\end{aligned}
\]

For three equally spaced measurements with independent coordinate uncertainty
\(\sigma_{\mathrm{hit}}\), the straight-line least-squares slope variance in
one arm is \(\sigma_{\mathrm{hit}}^2/S_{zz}\), with

\[
S_{zz}=\sum_i(z_i-\bar z)^2=2d^2.
\]

The two arm fits use disjoint hit measurements, so their readout-only slope
difference variance is

\[
\operatorname{Var}(\Delta\theta) =
\frac{\sigma_{\mathrm{hit}}^2}{2d^2}
+\frac{\sigma_{\mathrm{hit}}^2}{2d^2}
=\frac{\sigma_{\mathrm{hit}}^2}{d^2}.
\]

When \(\sigma_{\mathrm{hit}}\) is entered in μm and \(d\) in mm, the RMS
measurement error in \(\Delta\theta\) is numerically
\(\sigma_{\mathrm{hit}}/d\) mrad. The calculation below holds the 50 mm
innermost-plane gap fixed while varying only the spacing within each arm.

### Readout-only sensitivity at the published MIMOSA26 point-resolution reference

The EUDET-type telescope performance paper describes three movable sensor
jigs per arm and an adjacent-plane spacing range of 20–150 mm. ANEMONE is
identified as an EUDET-type replica, but the paper's mechanical range is not
confirmation of ANEMONE's currently installed plane positions. The table uses
the published MIMOSA26 intrinsic point-resolution reference of 3.24 μm, not
the different 1.83 μm track-pointing result reported for a 5 GeV / 20 mm
specific configuration.

| Adjacent-plane spacing in each arm (mm) | Upstream plane z positions (mm) | \(\sigma_{\Delta\theta,\mathrm{readout}}\) RMS (mrad) | Pure-Gaussian readout \(W_{68}\) (mrad) | Upstream intercept RMS extrapolated to sample (μm) |
|---:|---:|---:|---:|---:|
| 20 | −65, −45, −25 | 0.16200 | 0.16110 | 5.484 |
| 25 (current simulation) | −75, −50, −25 | 0.12960 | 0.12888 | 4.949 |
| 40 | −105, −65, −25 | 0.08100 | 0.08055 | 4.166 |
| 60 | −145, −85, −25 | 0.05400 | 0.05370 | 3.746 |
| 100 | −225, −125, −25 | 0.03240 | 0.03222 | 3.421 |
| 150 | −325, −175, −25 | 0.02160 | 0.02148 | 3.262 |

The angular column is the measurement-noise contribution from independent
per-plane point errors only. It is not the total track angular resolution and
not the width of a target-scattering distribution. The upstream-intercept
column is the propagated uncertainty of the upstream straight-line fit at
the sample plane; it quantifies only the point-error component of the
incoming-position estimate.

For the current assumed 25 mm spacing, changing the point-error RMS from the
simulation's 3.00 μm to the literature-grounded 3.24 μm reference increases
the readout-only slope-difference RMS from 0.1200 to 0.1296 mrad. At fixed
point resolution, increasing \(d\) lowers this isolated slope-fit term in
inverse proportion to spacing. This does **not** establish that the widest
spacing is experimentally best: the EUDET-type study reports that its total
telescope material budget changes from approximately \(4.8\times10^{-3}\)
at 20 mm spacing to \(7.0\times10^{-3}\) at 150 mm spacing, and multiple
scattering in the telescope planes, DUT distance, pointing covariance and
mechanical constraints affect the actual track resolution. Wider spacing
also expands the longitudinal footprint of the assumed setup.

### Assumptions and exclusions

- The 50 mm gap between innermost planes is held fixed in this sensitivity
  calculation; it remains an unconfirmed project/ELSA geometry assumption.
- The model treats the six point errors as independent, Gaussian, equal-RMS
  measurements. It excludes multiple Coulomb scattering in silicon, Kapton,
  jigs and supports; correlated alignment/tilt; sensor efficiency and dead
  areas; cluster finding; and readout/trigger association.
- The 20–150 mm range is reported for the generic EUDET-type telescope
  mechanics in Jansen et al.; it is not an operator-confirmed ANEMONE setting.
- The 1.83 μm telescope track-pointing resolution from the paper is not used
  in the calculation because it applies to a separate 5 GeV / 20 mm setup and
  includes a different telescope/DUT geometry.
- No Geant4 input, transport event or detector assumption has been changed.
  The reproducible analytic implementation is
  [calculate_mimosa26_spacing_sensitivity.py](../analysis/calculate_mimosa26_spacing_sensitivity.py);
  regression tests are
  [test_mimosa26_spacing_sensitivity.py](../tests/test_mimosa26_spacing_sensitivity.py).

**Sources:** Jansen et al., “Performance of the EUDET-type beam telescopes,”
*EPJ Techniques and Instrumentation* 3, 7 (2016),
[doi:10.1140/epjti/s40485-016-0033-2](https://doi.org/10.1140/epjti/s40485-016-0033-2).
The article describes the adjustable 20–150 mm adjacent-plane spacing and
reports the associated change in telescope material budget. The official
[BL4S ELSA feasibility prompt](https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf)
lists ANEMONE's six MIMOSA26 planes but does not provide its installed
plane-by-plane z coordinates.

## 7. Reproduced sensitivity output

The latest post-merge reproduction is [Actions run 49728358196](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49728358196), based on the checksum-pinned original 50-run hit artifact. Its output artifact is 16966293255, archive SHA-256 `bc0ea4f4c4793cbb3317614d2d98fc5895ed7167bdf9ab5a80ddd28eaf510d9d`. The contained material-resolution-sensitivity.json has SHA-256 `dfd4ed8bddd6ac7c421c3ad638c0f898b41ad162c8967d898dcdbeea374f5f6a`. It includes the 3.24 μm MIMOSA26 intrinsic single-point-resolution reference together with the 3, 4, 5 and 6 μm cases. The separate plane-spacing calculation and tests passed in [Actions run 49728358209](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49728358209).

## 8. Downloadable plane-spacing calculation

The post-merge workflow [49729757185](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49729757185) passed all seven plane-spacing tests, generated the 12-case JSON report, and uploaded it as artifact **16967392958**. Archive SHA-256: `08ff06fe1ef54ef71be8bce2ecd92c08980a364b56cee931a69f385246083372`. The contained `mimosa26_spacing_sensitivity.json` SHA-256 is `50d68f14b6b56b45b114c3cc2ce6bf9fb5f506be78c7575a652749e4c583f428`. It covers six equal intra-arm spacings (20, 25, 40, 60, 100 and 150 mm) at 3.00 and 3.24 μm independent point-error assumptions. The values are analytical readout-only estimates; they do not include telescope material scattering, alignment, correlations or detector reconstruction effects, and they do not identify ANEMONE's installed positions.

## 9. Tracker material-budget gap: silicon-only simulation versus EUDET-type references

The Geant4 detector construction currently places six 50 μm pure-silicon slabs and no Kapton foils, support jigs, cooling material or other telescope structures. The simulation therefore contains

\[
x/X_0 = 6(0.050\;\mathrm{mm})/(93.65\;\mathrm{mm})
= 0.0032034
\]

from the six active silicon planes. This is a valid simplified sensor-only model, but it must not be described as the total telescope material budget.

The EUDET-type telescope performance paper reports a MIMOSA26 sensor-layer reference consisting of a 54 μm silicon sensor plus a 25 μm Kapton foil on each side. Using the paper's radiation lengths, \(X_{0,Si}=93.65\) mm and \(X_{0,K}=285.6\) mm, the six such sensor-layer stacks contribute:

| Component in six planes | Total physical thickness | \(x/X_0\) |
|---|---:|---:|
| MIMOSA26 silicon (54 μm each) | 324 μm | 0.0034597 |
| Kapton foils (2 × 25 μm each) | 300 μm | 0.0010504 |
| **Six reference sensor-layer stacks** | — | **0.0045101** |

The paper gives complete EUDET-type telescope material budgets of approximately \(4.8\times10^{-3}X_0\) at 20 mm adjacent-plane spacing and \(7.0\times10^{-3}X_0\) at 150 mm. Subtracting the assumed six sensor-layer stacks leaves inferred support/other-material residuals of \(0.0002899X_0\) and \(0.0024899X_0\), respectively. These residuals are differences between aggregate totals, not a component-by-component breakdown.

**Separate DUT exclusion:** Fig. 2 of the paper labels the telescope sensor-plane contribution as \(\varepsilon_{M26}\) and the device-under-test contribution separately as \(\varepsilon_{DUT}\). The text explicitly says \(\varepsilon_{DUT}\) includes the DUT itself and associated material such as PCBs and cooling boxes. Therefore the 0.0048 and 0.0070 \(X_0\) values are telescope references, not totals that include the gyroid specimen, its holder or its user-side mounting material. The specimen/holder contribution must be budgeted separately using the actual material and geometry; the paper's figure does not provide that contribution for this project.


Compared with the current Geant4 silicon-only value \(0.0032034X_0\), those complete-telescope reference totals are:

| Literature reference geometry | Complete telescope (x/X_0) | Additional versus current simulation | Increase versus current model |
|---|---:|---:|---:|
| EUDET-type 20 mm spacing | 0.0048 | 0.0015966 | 49.84% |
| EUDET-type 150 mm spacing | 0.0070 | 0.0037966 | 118.52% |

**Interpretation boundary:** these are published EUDET-type reference values, not measured ANEMONE material budgets. The BL4S prompt identifies ANEMONE as six MIMOSA26 planes but does not publish its installed Kapton, support, cooling, jig, board or per-plane material map. The current simulation already transports through its six silicon sensor slabs; the gap identified here is the omitted non-silicon telescope material and the difference between the assumed 50 μm plane and the paper's 54 μm reference.

Do not add the missing \(x/X_0\) as one equivalent slab without its actual position and geometry. Multiple-scattering displacements depend on where material sits relative to the upstream/downstream fits and sample. Moreover, a common empty-reference contribution does not necessarily cancel linearly in a central-68% width. Before a facility-matched Geant4 update, request ANEMONE's per-plane sensor thickness, both foil layers, support/jig/cooling materials, material map along the beam, and installed z coordinates. No Geant4 settings or material volumes were changed by this audit.

**Reproduction:** the analytic report now includes `material_budget_comparison` from [calculate_mimosa26_spacing_sensitivity.py](../analysis/calculate_mimosa26_spacing_sensitivity.py). The regression tests check the silicon-only model, the reference six-plane sensor stack and both complete-telescope literature totals. The output remains an accounting comparison; it does not calculate a Highland scattering angle or claim a detector-resolution prediction.

**Source:** Jansen et al., “Performance of the EUDET-type beam telescopes,” *EPJ Techniques and Instrumentation* 3, 7 (2016), [doi:10.1140/epjti/s40485-016-0033-2](https://doi.org/10.1140/epjti/s40485-016-0033-2).

## 10. Canonical post-merge outputs (16 December 2026)

The material-budget calculator and all regression assertions were merged to `main` in commit `105e79334846fefce7d6330d2801423239328d64`. The post-merge MIMOSA26 spacing workflow [49731917952](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917952) passed the twelve-test suite, generated the updated JSON, and uploaded artifact **16968536907**.

- Archive SHA-256: `62e6e8353a74968555fbdcc0be995d345d15f4383dd51c6d2ca9e1c1145714c4`.
- Contained `mimosa26_spacing_sensitivity.json` SHA-256: `34109a738366bfcd553a0c4a3efb022bfb37aa6741cba3573aed7aa04e4d9983`.
- The JSON includes the readout-only plane-spacing cases and the six-plane (x/X_0) accounting: current silicon-only model 0.00320341698; six reference silicon/Kapton stacks 0.00451011050; published EUDET-type full-telescope references 0.0048 (20 mm spacing) and 0.0070 (150 mm spacing).

The post-merge material-pilot workflow [49731917944](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917944) also passed and regenerated the corrected material statistics and resolution sensitivity from the checksum-pinned original hit artifact. Output artifact **16968024868** has archive SHA-256 `1724d65cdfc38aa5d68cb8fd111f451bb5a32905911366fed7bab3c10698cbbb`. Contained JSON hashes:

- `material-pilot-corrected.json`: `189392c9e7d042509a2c868601b51eea23c64944a02144508b77d2d80e2df215`.
- `material-resolution-sensitivity.json`: `dfd4ed8bddd6ac7c421c3ad638c0f898b41ad162c8967d898dcdbeea374f5f6a`.

The corrected paired alumina-minus-AlSi10Mg architecture-contrast difference is −0.0186973 mrad in x (95% interval [−0.0363922, −0.0010024]) and +0.0070605 mrad in y ([−0.0178716, +0.0319926]) at the original 3 μm coordinate-smearing assumption. The x interval overlaps zero in the 3.24, 4, 5 and 6 μm sensitivity cases. The five original Geant4 seed blocks remain the statistical units; the noise augmentations are not new transport replications.

The Stage-C workflow [49731917921](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917921) passed its tests, strict artifact inventory selection, and training-only replay. This remains a training-only workflow check, not independent classifier validation.
