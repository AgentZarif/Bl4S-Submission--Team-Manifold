# Detector nuisance-model specification

**Status:** mathematical specification only; no alignment, resolution-smearing,
efficiency correction or outlier rejection is implemented by this document.

## 1. Existing reconstruction baseline

The current hit-only reconstruction uses six tracker planes with three planes
upstream and three downstream of the target. For each coordinate independently,
it fits an ordinary least-squares line in each arm:

\[
x(z)=a_x+b_xz, \qquad y(z)=a_y+b_yz.
\]

The reported features are the upstream intercepts at the global coordinate
origin, target-exit displacement and the slope differences:

\[
\Delta x_{\rm exit}
=\hat x_{\rm down}(z_t)-\hat x_{\rm up}(z_t),
\quad
\Delta\theta_x=1000(\hat b_{x,\rm down}-\hat b_{x,\rm up})\;\mathrm{mrad},
\]

with corresponding y quantities. A fixed target registration offset is
subtracted from the upstream intercepts only. Every event must have exactly
one usable hit in each of the six planes; incomplete events are skipped.
Duplicate event/plane rows are errors unless the caller explicitly selects
the recorded `first` policy.

This baseline does **not** perform robust fitting, outlier rejection,
alignment correction, resolution smearing, efficiency correction or
acceptance unfolding. The reconstruction audit now explicitly records
ordinary least squares and `outlier_rejection_applied: false`.

## 2. Plane alignment model

For event e and plane p, let the true transverse coordinate be
\(\mathbf r_{e,p}=(x_{e,p},y_{e,p})^T\). A calibrated plane observation is
modelled as

\[
\mathbf r^{\rm obs}_{e,p}
=R(\phi_p)\mathbf r_{e,p}+\mathbf d_p+\boldsymbol\epsilon_{e,p},
\qquad
R(\phi)=
\begin{pmatrix}
\cos\phi&-\sin\phi\\
\sin\phi&\cos\phi
\end{pmatrix},
\]

where \(\mathbf d_p=(d_{x,p},d_{y,p})^T\) is a transverse offset,
\(\phi_p\) is an in-plane rotation, and \(\boldsymbol\epsilon\) is
measurement noise. Given independently calibrated alignment constants, the
coordinate correction is

\[
\mathbf r^{\rm corr}_{e,p}
=R(-\phi_p)(\mathbf r^{\rm obs}_{e,p}-\mathbf d_p).
\]

Alignment values must come from independent calibration data or a declared
calibration fit. They must not be tuned to maximize separation between target
sample labels. Their source file, units, fit interval, covariance and SHA-256
must be included in provenance. Longitudinal plane-position uncertainty is
not part of this transverse model and must be added as a separate parameter
if it is non-negligible.

## 3. Hit-resolution model

For simulation or a resolution-sensitivity study, use

\[
\boldsymbol\epsilon_{e,p}\sim\mathcal N(\mathbf 0,\Sigma_p),
\qquad
\Sigma_p=
\begin{pmatrix}
\sigma_{x,p}^2&\rho_p\sigma_{x,p}\sigma_{y,p}\\
\rho_p\sigma_{x,p}\sigma_{y,p}&\sigma_{y,p}^2
\end{pmatrix}.
\]

The default must not assume equal x/y resolution or zero correlation unless
the calibration supports that simplification. For measured data, the observed
coordinates already contain detector resolution; do not smear them a second
time. A resolution study on measured data should instead propagate uncertainty
in the independently measured \(\Sigma_p\).

## 4. Efficiency, missing hits and acceptance

Let \(m_{e,p}\in\{0,1\}\) indicate whether event e has a reconstructed hit
on plane p. A simulation may model

\[
m_{e,p}\sim\mathrm{Bernoulli}(\eta_p(x,y,t)),
\]

where \(\eta_p\) is a calibrated, possibly position- and time-dependent
efficiency map. The current six-plane reconstruction requires all six hits.
It skips incomplete events rather than imputing missing coordinates. Any
future efficiency model must report per-plane denominators, observed hit
fractions, accepted complete-track counts and spatial masks. It must not
replace a missing hit or low-occupancy covariance cell with zero.

The analysis-window and tracker-acceptance selection must be declared before
looking at sample labels and applied consistently to target and empty runs.
If target and empty data have different exposure, live time or trigger
selection, the correction must use independently recorded exposure metadata;
a raw covariance subtraction is not an exposure normalization.

## 5. Outlier diagnostics and rejection policy

The current line fits are ordinary least squares. A single corrupted hit can
change the fitted slopes and intercepts; it is retained. This behavior is
covered by a synthetic regression test and is exposed in the audit.

A future diagnostic may compute per-arm residuals and a generalized
least-squares residual statistic using the calibrated hit covariance. With
three planes per arm and two fitted line parameters per transverse coordinate,
the two-coordinate residual statistic has two residual degrees of freedom per
arm under the stated Gaussian model. Any rejection threshold must be
predeclared from an explicit false-rejection probability, calibrated on
independent detector data, and tested with injected outliers. Do not introduce
a median/MAD cutoff or tune a threshold on target/empty separation without a
separate validation protocol. Rejected events, reason codes and residuals must
remain in the audit.

## 6. Spatial covariance maps and occupancy

The existing maps are sample covariance estimates within fixed x0/y0 cells.
A cell is valid only when both target and matched-empty counts meet the
predeclared minimum. Invalid cells remain missing/null. Cell edges, coordinate
origin, registration, map dimensions and minimum occupancy are part of the
analysis configuration. Changing the bin width or threshold after inspecting
sample labels is a model-selection step and must use independent validation
data.

Per-run target-minus-empty maps must be kept separate. Independent seed groups
are the resampling units; tracks and map cells must not be treated as
independent bootstrap observations. The current batch workflow uses equal
seed weighting and a whole-seed bootstrap.

## 7. Correlated nuisance propagation

For each nuisance draw k, sample alignment and resolution parameters from
their calibrated covariance/uncertainty model and apply the same calibration
draw to the target and its matched empty reference when they share the same
detector. This preserves the common systematic component in the paired
difference. Uncorrelated effects may be sampled independently only when the
experimental configuration justifies that assumption.

Report separately:

1. statistical intervals from independent run/seed groups;
2. sensitivity envelopes from calibration/nuisance variations;
3. the nominal result using the central calibration.

Do not merge these into one interval unless the combined probability model
and sampling hierarchy are specified in advance. A nuisance envelope is not
a confidence interval unless its construction has that interpretation.

## 8. Required calibration inputs before implementation

No default numerical calibration constants should be guessed. A facility or
detector calibration package must provide, as applicable:

- per-plane x/y offsets and in-plane rotations, plus covariance;
- per-plane x/y hit-resolution covariance matrices;
- per-plane efficiency maps and active-area/dead-channel masks;
- plane z positions and their uncertainties;
- event-selection, trigger, live-time and exposure metadata;
- validated hit-residual distributions and a declared outlier policy;
- calibration run identifiers, time ranges, units, provenance and file hashes.

If these inputs are unavailable, the software may run explicit sensitivity
scenarios with user-provided ranges, but it must label them as scenarios and
must not claim calibrated detector correction.

## 9. Acceptance tests required before any correction becomes default

1. Identity alignment reproduces the current hit-only feature arrays exactly
   within floating-point tolerance.
2. A known injected plane translation/rotation is recovered by the declared
   inverse transform and does not change unrelated coordinates.
3. Resolution smearing recovers the configured covariance within the
   expected Monte Carlo uncertainty.
4. A known efficiency map reproduces expected per-plane and complete-track
   counts; missing planes are never imputed.
5. Injected outliers are visible in residual diagnostics; no event is silently
   removed and any rejection matches the frozen threshold.
6. Target and empty runs receive matched nuisance draws when the calibration
   uncertainty is shared.
7. Output provenance includes hashes and units for all calibration inputs.
8. A null-control sample does not acquire an artificial target-minus-empty
   signal after applying the same nuisance model.

**Implementation gate:** until the required detector calibration inputs and
these closure tests exist, keep the current OLS hit-only reconstruction as the
transparent baseline and do not advertise nuisance-corrected results.
