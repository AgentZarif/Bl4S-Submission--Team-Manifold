# Training-only classifier development: standardized spatial-map distance

**Date:** 5 December 2026  
**Status:** exploratory development result; not an independent validation  
**Scope:** the five Stage-B training seed groups only

## Decision in one paragraph

A simple amplitude-aware alternative to the frozen mean-Pearson template score performed better on the five training seed groups under leave-one-seed-group-out cross-validation. It uses the same seven detector-derived spatial maps already defined for Stage-B; it adds no Geant4 truth variables, new detector variables, or new physical assumptions. On the 20 held-out-within-training maps, its primary target-minus-empty representation classified 20/20 correctly, versus 16/20 for the frozen Pearson score. The target-only sensitivity representation also classified 20/20. This is promising evidence that the Pearson score's scale/offset invariance may be discarding useful scattering-map information. It is **not** a new independent validation: the sheet-4 failure in the previously examined Stage-B validation informed this investigation, the five training groups were used for method development, and a fresh independent validation campaign is still required. The original Stage-B gate remains failed and the final-test phase remains unauthorized.

## Data partition and audit

The analysis downloaded Stage-B workflow run `46912760636`, artifact `stageb-fit-validation` (`15634677038`). The complete ZIP SHA-256 was `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`. Only the archive's `training/` partition was extracted and read. The analysis used seed groups:

- `202612301`
- `202612302`
- `202612303`
- `202612304`
- `202612305`

That partition contains 25 simulation runs: five seed groups, each with four target geometries and one empty control, 20,000 requested primary electrons per run (500,000 requested primaries in total). The 25 tracker CSVs yielded between 18,125 and 18,292 complete six-plane tracks in the fixed 16 × 8 mm² incident-intercept window per run. Every empty/target map had 128/128 cells meeting the five-track minimum.

The classifier loader reads only `event`, `plane`, `x_mm`, and `y_mm`. It reconstructs the incident intercept and the change in track slope from the six tracker planes. Columns `target_path_mm`, `truth_tx_mrad`, `truth_ty_mrad`, and `truth_kinetic_GeV` are excluded. No validation seed (`202612306`–`202612308`) and no final-test seed (`202612309`–`202612318`) is read by this analysis.

## Methods compared

The seven observables and map construction remain unchanged:

1. median horizontal scattering deflection;
2. median vertical scattering deflection;
3. central-68% horizontal half-width;
4. central-68% vertical half-width;
5. horizontal MAD scale;
6. vertical MAD scale;
7. median radial deflection.

The map window remains x = [−8, 8] mm and y = [−4, 4] mm, with 1 mm bins, 16 × 8 cells, fixed origin/no registration, and at least five tracks per cell. Two representations were checked: target-minus-empty (primary) and target-only (sensitivity).

### Frozen comparator: mean Pearson template score

For each class and map observable, the class template is the cell-wise average over the training seed groups. The sample is scored by the mean Pearson correlation between its seven maps and the candidate class's seven templates. This reproduces the frozen Stage-B scoring rule.

### Development candidate: amplitude-aware standardized pixelwise distance

For each outer fold, each class template is the cell-wise average of the four training seed-group maps. For each observable f, its scale s_f is the standard deviation pooled over valid map cells, classes, and training seeds only. For candidate class c, the score is the negative mean standardized pixelwise mean-squared error:

\[
S(c)=-\frac{1}{7}\sum_{f=1}^{7}\frac{1}{|V_f|}
\sum_{p\in V_f}\left(\frac{M_f(p)-T_{c,f}(p)}{s_f}\right)^2.
\]

Here M_f is the observed spatial map, T_{c,f} is the candidate class template, and V_f is the valid-cell intersection for that observable. The predicted class has the highest score (equivalently, the smallest distance). The method has no tuned weighting parameters: all seven maps receive equal weight after training-fold feature scaling. Scales and templates are refit inside each fold; the held-out seed group is not used to fit either.

The key distinction is that Pearson correlation is invariant to an additive offset and positive rescaling of each map. The standardized distance retains absolute map levels and amplitudes as well as their spatial arrangement.

## Cross-validation results

Each of the five folds withheld one complete seed group, trained on the other four, and classified the four geometry maps from the withheld group. The unit of withholding was the seed group, not individual target maps.

### Primary: target-minus-empty

| Classifier | Correct | Accuracy | Balanced accuracy | Network-4 recall | Network-8 recall | Sheet-4 recall | Sheet-8 recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frozen mean Pearson | 16/20 | 80.0% | 80.0% | 100% | 100% | 20% | 100% |
| Standardized pixelwise distance | 20/20 | 100% | 100% | 100% | 100% | 100% | 100% |

Frozen Pearson confusion matrix (actual rows, predicted columns; class order network-4, network-8, sheet-4, sheet-8):

```text
[[5, 0, 0, 0],
 [0, 5, 0, 0],
 [3, 0, 1, 1],
 [0, 0, 0, 5]]
```

Standardized-distance confusion matrix:

```text
[[5, 0, 0, 0],
 [0, 5, 0, 0],
 [0, 0, 5, 0],
 [0, 0, 0, 5]]
```

The new method's top-versus-runner-up score margin had a minimum of 0.00688 and median of 0.39573. Sheet-4 mm's median margin was 0.09219, the smallest class median. Its weakest fold was seed `202612304` (margin 0.00688), so the perfect classification count should not be mistaken for uniformly large separation.

### Sensitivity: target-only

The same standardized-distance rule classified 20/20 target-only maps (100% overall and balanced accuracy). The frozen Pearson comparator again classified 16/20. This suggests the training-bank result is not dependent on subtracting the empty map, although it does not remove the need to retain the predeclared target-minus-empty primary analysis for future validation.

## Sheet-4 versus network-8 diagnostic

For the five held-out-within-training sheet-4 maps, the average standardized squared mismatch to the network-8 template exceeded the mismatch to the sheet-4 template for all seven observables. The strongest average contributions were the width/scale observables:

| Observable | Mean mismatch to sheet-4 template | Mean mismatch to network-8 template | Network-8 minus sheet-4 |
|---|---:|---:|---:|
| Median Δθx | 1.215 | 1.310 | 0.095 |
| Median Δθy | 1.138 | 1.210 | 0.071 |
| Central-68% x half-width | 0.421 | 2.199 | 1.778 |
| Central-68% y half-width | 0.377 | 2.093 | 1.716 |
| x MAD scale | 0.538 | 2.027 | 1.489 |
| y MAD scale | 0.396 | 1.902 | 1.505 |
| Median radial deflection | 0.289 | 2.233 | 1.944 |

These are mean per-feature squared standardized distances over five cross-validation folds, not calibrated probabilities or independent effect estimates. They suggest that the useful sheet-4/network-8 distinction in this training bank is carried mainly by the absolute scattering-width/radial levels, which Pearson correlation can suppress. This is a hypothesis about the simulated detector maps, not a proven physical mechanism in printed samples.

## Interpretation and limitations

1. **This is method-development evidence only.** The previously inspected Stage-B validation failure motivated the search for a scale-sensitive score. Choosing the new score after seeing the failure makes these five groups unsuitable as an untouched assessment of the final selected method.
2. **Twenty correct maps are not twenty independent experiments.** There are five independent seed groups and four correlated geometry runs within each group. No p-value or confidence interval is claimed here.
3. **The result remains a Geant4 simulation result.** It uses the provisional ELSA beam/tracker scenario and the PLA repeat-unit material approximation. It does not establish that real printed coupons can be distinguished under the eventual facility configuration.
4. **No classifier truth leakage was used.** The evaluator reads only tracker hit coordinates and reconstructs track-level variables from them. Geant4 target-path and truth kinematics are explicitly excluded.
5. **Physical matching remains open.** Real coupon masses, dimensions, filament composition, additives/supports, and areal densities are not established by this classifier study.
6. **The Stage-B acceptance thresholds are unchanged.** This method has not passed the predeclared all-class recall gate on a fresh validation set. The already-examined Stage-B validation seeds cannot be reused for that purpose.

## Next gate

Keep the existing Stage-B final-test phase locked. Treat standardized pixelwise distance as a candidate analysis method. Before any fresh validation, independently review this method, its masks/scales, and its fixed scoring rule; freeze the code and protocol; then evaluate it once on genuinely new seed groups that have not informed development. Preserve the existing acceptance thresholds unless a scientifically justified protocol revision is documented before the new data are generated. Do not describe this 100% training-bank cross-validation result as validated four-class discrimination.

## Reproducibility files

- `reports/amplitude_aware_training_cv.py` — standalone training-only LO(S)O evaluator; reads only the training directory.
- `tests/test_amplitude_aware_training_cv.py` — tests for distance selection, training-only scaling, truth-column exclusion, and duplicate hit rejection.
- `reports/TRAINING_ONLY_AMPLITUDE_AWARE_MAP_CV_2026-12-05.json` — machine-readable fold predictions and input audit; the script regenerates fold-specific scales.