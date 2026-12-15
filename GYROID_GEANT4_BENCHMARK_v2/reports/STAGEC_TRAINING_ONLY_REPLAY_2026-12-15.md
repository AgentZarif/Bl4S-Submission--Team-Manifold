# Stage-C amplitude-aware classifier: training-only replay

**Date:** 15 December 2026  
**Status:** development-only cross-validation; not independent validation.  
**GitHub Actions run:** [49526598844](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49526598844)  
**Source commit:** `98e0e006cbb9fa2fb164d2192bdf182196648958`  
**Output artifact:** `stagec-training-only-replay`, ID `16869949767`  
**Artifact SHA-256:** `be7703eff561db88ba6276cb14ec96aecf6f3814c17ed1994390693b875e77a8`

## 1. Data boundary and protocol

The workflow selected the pinned Stage-B training artifact (source run 46912760636, artifact 15634677038) and explicitly used only its `training/` partition. The archive SHA-256 was checked against the pinned source digest:

`48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`.

Five seed groups were analysed:

`202612301, 202612302, 202612303, 202612304, 202612305`.

Cross-validation was leave-one-seed-group-out: five folds, four held-out specimen maps per fold, 20 predictions total. Inputs were only `event`, `plane`, `x_mm`, and `y_mm`. The following columns were explicitly excluded from features: `target_path_mm`, `truth_tx_mrad`, `truth_ty_mrad`, and `truth_kinetic_GeV`.

The fixed map configuration was a 16 × 8 mm² window, 1 mm bins, at least five tracks per cell, seven robust scattering-map features and fixed-origin/no-registration processing. Both target-minus-empty and target-only representations were evaluated.

The complete training-bank audit verified 25 run metadata files and 75 data products with per-file hashes. The CI workflow passed all Stage-B/Stage-C unit tests, the training-only replay, artifact upload and guarded-workflow parsing.

## 2. Results

| Representation | Classifier | Correct / total | Accuracy | Balanced accuracy | Sheet-4 recall |
|---|---|---:|---:|---:|---:|
| Target − empty | Frozen mean Pearson | 16/20 | 80% | 80% | 20% |
| Target − empty | Amplitude-aware standardized distance | 20/20 | 100% | 100% | 100% |
| Target-only | Frozen mean Pearson | 16/20 | 80% | 80% | 20% |
| Target-only | Amplitude-aware standardized distance | 20/20 | 100% | 100% | 100% |

The frozen Pearson model's confusion matrix in both representations was:

```text
                 Predicted
Actual          N4  N8  S4  S8
Network 4 mm     5   0   0   0
Network 8 mm     0   5   0   0
Sheet 4 mm       3   0   1   1
Sheet 8 mm       0   0   0   5
```

The amplitude-aware standardized-distance classifier assigned all 20 training-bank cross-validation maps correctly in both representations.

## 3. Interpretation: encouraging development result, not validation

The new distance-based metric substantially improves the *training-bank* leave-one-seed-out result and addresses the earlier sheet-4 confusion within this development cohort. However, the feature/representation/classifier choice was informed by these same five development seed groups. Leave-one-seed-out cross-validation does not erase that model-selection dependence.

Therefore:

- Do not describe 20/20 as an independent validation score.
- Do not withdraw the prior Stage-B validation result: the frozen Stage-B classifier had 10/12 correct and sheet-4 recall 1/3, below its predeclared 70% class-recall threshold.
- Do not reuse the Stage-B validation/final-test groups to tune this candidate.
- Do not claim that the four classes are experimentally distinguishable.

This replay is useful for selecting a candidate classifier to be frozen before a genuinely fresh test. It does not establish that the candidate will pass independent validation.

## 4. Fresh-validation workflow safeguard

The fresh Stage-C workflow is manual-only. It requires:
1. A successful preflight on the exact same commit.
2. A numeric preflight run ID tied to that commit.
3. `confirm_fresh_validation=true`.
4. A separate `fresh_validation` dispatch phase.

The fresh campaign would use ten new seed groups, but it was **not run** by this training-only CI check. No new final-test or fresh-validation data were consumed.

A fresh validation campaign should only be launched after the team has reviewed and frozen the candidate metric, feature definitions, acceptance gates and scientific interpretation. The result must be reported whether it passes or fails.

## 5. Reproduction

Workflow: `.github/workflows/stagec-candidate-ci.yml`  
Training-only evaluator: `reports/amplitude_aware_training_cv.py`  
Training-bank selector and integrity checks: `reports/stagec_artifacts.py`, `reports/stagec_training_bank.py`  
Machine-readable output: the `analysis.json` file in the linked Actions artifact.

