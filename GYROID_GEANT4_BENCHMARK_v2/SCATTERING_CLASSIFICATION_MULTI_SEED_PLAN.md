# Multi-seed scattering-classification plan

**Purpose:** determine whether the four nominally areal-density-matched gyroid coupons can be distinguished from detector-observable electron-scattering maps, without using Geant4 truth variables.

## Current starting point

The first successful 2.5 GeV/c Geant4 smoke run contains 1,000 primaries per Option 4 target (about 774–801 accepted tracks per geometry) and one random seed per class. A five-fold classifier using only incident x/y and reconstructed Δθx/Δθy reached 24.7–28.1% four-class accuracy, against 25% chance. A simple position-binned covariance classifier was similarly near chance.

That result is not a final negative result, because the current map is very sparse and there are no independent-seed holdouts. It does mean that the next simulation must be an actual map-and-classification experiment, not another collection of global RMS plots.

## Fixed class library

1. Network gyroid, 4 mm pitch.
2. Network gyroid, 8 mm pitch.
3. Sheet gyroid, 4 mm pitch.
4. Sheet gyroid, 8 mm pitch.

All targets remain the current 16 × 16 × 16 mm STL coupons. CAD solid fractions are close to 50%, but not mathematically identical. Physical samples must still be weighed and their areal density measured. Do not call them physically mass-matched until that measurement exists.

## Observable data contract

The classifier may use only quantities reconstructed from the six tracker hit positions:
- incident track intercept (x,y) at the target plane;
- projected scattering-angle change (Δθx, Δθy);
- event selection/track-quality information that would be available in the real detector.

It must **not** use Geant4 truth direction, true kinetic energy, primary material path length, target identity, random seed, or file/run ordering as an input feature. Preserve these truth fields separately for validation and debugging only.

Use a common 14 × 14 mm incident analysis window, centred on the target (|x|, |y| ≤ 7 mm). Its corners lie inside the assumed 20 mm-diameter uniform beam, avoiding the poorly illuminated corners of the 16 × 16 mm target footprint. A 0.5 mm grid gives 28 × 28 = 784 spatial cells. The current 1,000-primary samples provide only about one accepted track per 0.5 mm cell on average, far too sparse for a stable local distribution estimate. The initial single-track classifier used the wider ±8 mm square as an exploratory QA cut; the final spatial-map protocol should use the ±7 mm window.


## Hierarchical scientific endpoints

The four-class task should not be treated as a single all-or-nothing outcome. The simulation-truth path pilot showed strong exploratory differences between network and sheet architectures, while the network-4 vs network-8 global path-distribution comparison did not show a difference. These are not detector-observable classification results, but they motivate a hierarchy of predeclared questions:

**Primary endpoint — architecture discrimination:** network vs sheet, with pitch balanced and evaluated both pooled across pitches and separately at 4 mm and 8 mm. The binary chance baseline is 50%.

**Secondary endpoint — pitch discrimination:** 4 mm vs 8 mm, evaluated separately within network and within sheet architecture. Each is a binary task with a 50% chance baseline.

**Exploratory endpoint — four-class discrimination:** network-4, network-8, sheet-4 and sheet-8 simultaneously, with a 25% chance baseline.

This hierarchy avoids letting a pitch effect masquerade as an architecture effect, or vice versa. It also allows a scientifically useful partial result: the method might identify network vs sheet while failing to resolve pitch. All endpoints must use detector-observable spatial maps only and be evaluated on untouched seed-level holdouts. Do not infer any of these outcomes from the Geant4 truth path distributions alone.

## Staged event campaign

### Stage A — independent-seed pilot

Run Option 4 at the same 2.5 GeV/c scenario for all four geometries, with at least three independent seeds per class. Begin with 10,000 primaries per geometry per seed. Keep target and empty-control runs separate and pair the acquisition settings.

The final 14 × 14 mm analysis square retained approximately 60–65% of generated primaries in the one-seed smoke data (about 597–653 accepted tracks per 1,000 primaries). At that rate, 10,000 primaries should yield roughly 6,000–6,500 accepted tracks per geometry/seed, or about 7.6–8.3 tracks per 0.5 mm pixel averaged over 784 cells. This is a pilot to estimate map variance and seed-to-seed reproducibility, not the final classifier dataset. The older ~80% acceptance refers to the wider 16 × 16 mm square and must not be used for the final ±7 mm analysis window.

### Stage B — power-informed expansion

Use Stage A to estimate the between-class map difference, within-class event variation, and seed-to-seed variation. Only then choose the final event count.

For orientation, 50 accepted tracks per 0.5 mm cell over 784 cells corresponds to approximately 39,200 accepted tracks per class. At the observed 60–65% acceptance in the final ±7 mm square, that is roughly 60,000–65,000 generated primaries. One hundred accepted tracks per cell corresponds to approximately 78,400 accepted tracks, or roughly 121,000–131,000 generated primaries. These are coverage calculations, **not a formal power calculation**; nonuniform acceptance, bad pixels, and the variance of robust map estimators can require more.

Do not scale to very large runs until the pilot shows a reproducible class signal across independent seeds.

### Stage C — untouched holdout

Separate random seeds into:
- template/training seeds;
- validation seeds used only for selecting analysis settings;
- a final untouched test-seed bank.

No tracks from the final test seeds may influence template construction, feature selection, nuisance tuning, or classifier hyperparameters.

## Spatial-map features

Primary map estimators should be robust to rare large-angle events:
- median Δθx and Δθy per cell (diagnostic);
- central-68% half-width in each projected axis;
- median radial scattering magnitude;
- robust MAD-based scale in x/y;
- event-count and accepted-track fraction per cell.

Tail fractions (for example r > 2 mrad and r > 4 mrad) should be reported separately and only used as classification features after their sample-size uncertainty is acceptable. Do not use raw per-cell RMS as the sole map descriptor: the smoke data show strong tail sensitivity.

Compare maps against the empty reference without assuming that non-Gaussian quantile widths subtract in quadrature. Where detector response and empty scattering matter, use an explicit likelihood/convolution model or matched-control calibration.

## Validation metrics

Report:
- four-class confusion matrix;
- balanced accuracy and per-class recall;
- confidence intervals resampled by independent seed, not merely by event;
- per-seed template correlations and class margins;
- permutation baseline;
- sensitivity to pixel size, map estimator, and analysis window;
- performance on untouched holdout seeds.

The test must compare network 4 mm vs network 8 mm separately, because the first global path-distribution comparison did not separate these two network pitches. The network-vs-sheet distinction in Geant4 truth path distributions is promising but is not proof that measured scattering can recover it.

## Nuisance/robustness matrix

After the nominal 2.5 GeV/c pilot, test at least:
- beam divergence and spatial profile variations;
- detector hit resolution and finite active-area effects;
- target translation and rotation;
- momentum setting;
- PLA density/material-budget variation.

A lower DESY momentum may increase scattering, but it also changes tails and possibly classification robustness. Treat momentum selection as an optimization using simulation, not an assumption that stronger scattering is always better.

## Provisional go/no-go logic

Proceed to the full high-statistics campaign only if:
1. the path-length geometry cross-check passes;
2. the detector-only spatial maps show repeatable structure across independent seeds;
3. a frozen analysis performs above chance on validation seeds without using truth information;
4. nuisance scans do not erase the observed class margins.

The final acceptance threshold for accuracy, balanced accuracy, and confidence intervals must be declared before opening the untouched test seeds. Do not tune the threshold after seeing the test results.

## Current decision

**Do not claim successful gyroid classification yet.** The current evidence validates initial Geant4 import/transport and independently supports the material-path diagnostic. The detector-observable discrimination problem is still open. Stage A is the next meaningful research simulation after the current CI path cross-check completes.


## Latest baseline classifier checkpoint

The 1,000-primary-per-class pilot provided 2,479 accepted tracks in the 14 × 14 mm analysis window (roughly 600 tracks/class). Eight standard event-level classifiers using incident x/y and projected scattering Δθx/Δθy remained at 24.5–27.2% accuracy, against 25% chance. This reinforces that Stage A must build repeatable spatial maps across independent seeds rather than relying on global per-track classification. Do not treat random-event cross-validation within one seed as a final holdout result.


## Prior-art boundary

Before calling the experiment novel, use the [literature and novelty scope audit](./LITERATURE_AND_NOVELTY_SCOPE_2026-12-01.md). Track-based MCS tomography with position-resolved variance maps and sample rotations is established prior art; the proposed question is finite-template single/sparse-view discrimination of printed TPMS, not a new tomography method.

## Multi-angle contingency

If Stage A single-view maps remain close to chance, the next simulation should test a small number of known sample rotations (for example 0°, 45°, 90°, 135°) for finite-template classification. This is a sparse-view extension of established TBMST, not unrestricted 3D tomography. Physical rotation/holder feasibility must be confirmed before including it in the main BL4S proposal.
