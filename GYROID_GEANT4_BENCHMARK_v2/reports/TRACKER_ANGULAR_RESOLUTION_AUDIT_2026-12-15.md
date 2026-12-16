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
