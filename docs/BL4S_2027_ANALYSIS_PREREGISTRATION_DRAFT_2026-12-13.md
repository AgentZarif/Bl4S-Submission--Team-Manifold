# BL4S GyroidMCS measurement analysis lock — internal technical draft

**Prepared:** 13 December 2026  
**Purpose:** freeze the measurement and analysis decisions that can be made before facility assignment.  
**Status:** internal technical protocol for student/facility review. This is not proposal prose and must not be pasted into the BL4S application.

## 1. Scope and claim boundary

The experiment compares the detector response of four supplied finite specimens:

- network, nominal 4 mm pitch;
- network, nominal 8 mm pitch;
- sheet, nominal 4 mm pitch;
- sheet, nominal 8 mm pitch.

The primary question is whether the two network-labelled specimens and two sheet-labelled specimens produce a reproducible difference in reconstructed electron deflection widths under the same beam and tracker configuration. Pitch is secondary.

This is a **finite-specimen response comparison**, not yet a pure causal test of gyroid topology. The supplied CAD solid fractions are 0.499399, 0.499422, 0.503133 and 0.500190 for network-4, network-8, sheet-4 and sheet-8, respectively. The mean sheet fraction is 0.4508% above the mean network fraction. These are CAD values, not physical mass measurements. With one specimen in each of the four 2×2 design cells, the architecture, pitch, interaction and an additional solid-fraction covariate are not independently identifiable.

Do not:
- call the four specimens mass-matched;
- claim the tracker measures genus, Betti numbers, chord counts or CAD path lengths;
- infer a physical result from Geant4;
- describe the four-class classifier as validated (the prior Stage-B gate failed);
- fit an extra mass correction to the four design means and call it an isolated architecture effect;
- open the sealed final-test cohort as part of ordinary continuation work.

## 2. Acquisition structure

The provisional design is five independent measurement blocks. Each block contains:

1. one empty-holder reference before the specimen sequence;
2. one acquisition for each of the four specimens;
3. one empty-holder reference after the specimen sequence.

That is 30 acquisition runs for five blocks. The final block count and per-run event target remain conditional on available beam time and facility information.

### 2.1 Balanced specimen order

The four specimen acquisitions must not always occur in the same order. Use the checked-in schedule generator:

    python scripts/generate_bl4s_balanced_run_schedule.py --blocks 5 --seed 20261213 --output results/bl4s_run_schedule.json

The generator uses a seeded restricted randomization of cyclic Latin-square rotations. In each complete four-block cycle, every specimen occupies each of the four acquisition positions exactly once. A partial cycle keeps the position counts as balanced as possible. The schedule is reproducible; archive the JSON and its SHA-256 before collecting labelled data.

Do not change the order after examining sample responses. Record actual start/end timestamps, sample identity, orientation, holder position and acquisition configuration for every run. If operational constraints force a deviation, record the deviation rather than silently editing the planned schedule.

### 2.2 Why order balancing matters

The empty references before and after each block monitor changes in the no-sample response. They do not prove that all drift within a block is linear. Balancing specimen positions over four-block cycles prevents a steady acquisition-position trend from being systematically assigned to one specimen. It does not correct arbitrary or non-linear drift; that remains a measured limitation.

## 3. Event reconstruction and run-level observable

For every acquisition, use the same six-plane reconstruction and data-quality rules:

1. require one valid hit on each of the three upstream and three downstream planes;
2. fit an incoming and outgoing track using the declared reconstruction;
3. calculate Δθx = θx,out − θx,in and Δθy = θy,out − θy,in;
4. apply the same fixed reconstructed incident-position fiducial to every specimen and empty run;
5. record accepted complete-track counts and all exclusions.

The exact plane positions, calibration constants, fiducial dimensions, efficiencies, resolution and trigger/readout rules must be taken from the assigned facility. Do not substitute the current simulation assumptions as hardware facts. Alignment and resolution corrections may only use independently measured calibration inputs; never tune them to increase separation between specimen labels.

For run r, calculate the whole-run central-68% half-width separately in each projection:

\[
W_{68,x,r} = \frac{Q_{84}(\Delta\theta_x)-Q_{16}(\Delta\theta_x)}{2},
\qquad
W_{68,y,r} = \frac{Q_{84}(\Delta\theta_y)-Q_{16}(\Delta\theta_y)}{2}.
\]

This is a robust width of the reconstructed deflection distribution. It is not a deconvolved sample-only scattering variance.

For block b, define the common empty reference:

\[
E_{68,b,a} =
\frac{W_{68,\mathrm{empty\ pre},b,a}
      +W_{68,\mathrm{empty\ post},b,a}}{2},
\quad a\in\{x,y\}.
\]

For specimen g, the descriptive matched-reference response is:

\[
\delta W_{68,g,b,a}=W_{68,g,b,a}-E_{68,b,a}.
\]

Use the same block reference for all four specimens. Report the empty pre-minus-post difference for each block and each axis. The common empty term cancels algebraically from the balanced architecture, pitch and interaction contrasts; retaining the empty runs is still necessary for baseline reporting and drift diagnostics.

## 4. Frozen contrasts

Calculate all contrasts separately for x and y in every independent block.

**Primary — specimen-labelled architecture contrast:**

\[
A_{b,a} =
\frac{
(\delta W_{\mathrm{sheet4},b,a}+\delta W_{\mathrm{sheet8},b,a})
-
(\delta W_{\mathrm{network4},b,a}+\delta W_{\mathrm{network8},b,a})
}{2}.
\]

Because the same empty reference is subtracted from all four specimens in a block, the numerical value is unchanged if the expression is calculated directly from the four target-run widths.

**Secondary — pitch contrast:**

\[
P_{b,a} =
\frac{
(\delta W_{\mathrm{network4},b,a}+\delta W_{\mathrm{sheet4},b,a})
-
(\delta W_{\mathrm{network8},b,a}+\delta W_{\mathrm{sheet8},b,a})
}{2}.
\]

**Exploratory — architecture-by-pitch interaction:**

\[
I_{b,a} =
\delta W_{\mathrm{sheet4},b,a}
-\delta W_{\mathrm{sheet8},b,a}
-\delta W_{\mathrm{network4},b,a}
+\delta W_{\mathrm{network8},b,a}.
\]

Do not change the primary observable, fiducial, quantiles, axis definitions or contrast formulas after examining specimen labels. Any alternate width, map, classifier or cut analysis must be labelled secondary/exploratory and its choice documented.

## 5. Uncertainty and decision rule

The measurement block is the unit of replication. Block independence is an assumption to examine, not something guaranteed by assigning block IDs: record timestamps, intervening resets/calibrations and beam conditions; inspect temporal trends; and show leave-one-block-out sensitivity. If strong serial dependence is evident, ordinary Student-t intervals over blocks are not reliable and the result must be described as exploratory or analysed with a justified dependence model. Tracks within a run are not independent experimental blocks; the four specimen runs within a block must remain paired when constructing the contrasts.

For each contrast and axis, report:
- every block-level contrast;
- the mean across blocks;
- sample standard deviation and standard error across blocks;
- a Student-t confidence interval with B − 1 degrees of freedom, where B is the number of valid independent blocks.

The minimum provisional target is five complete independent blocks. With five blocks the interval has only four degrees of freedom and may be wide. Do not present the five-block plan as high-powered by itself.

### 5.1 Primary decision

The architecture question has two co-primary projections, x and y. A **two-axis specimen-response difference** is declared only when the 95% block-level Student-t confidence intervals for both A_x and A_y exclude zero. Both axes must be reported, regardless of sign or apparent strength. If only one interval excludes zero, report an axis-specific indication but do not claim the predeclared two-axis result. If neither excludes zero, report that no architecture-labelled response was resolved at the achieved precision; this is a valid null/inconclusive outcome, not a failed experiment.

If both intervals exclude zero with the same sign, report the direction consistently. If they exclude zero with opposite signs, describe an anisotropic response difference rather than a single overall broadening/narrowing.

This is a conjunction rule: the confirmatory two-axis claim requires both co-primary tests to pass. Do not claim success by selecting the better-looking axis after data collection.

### 5.2 Secondary and exploratory decisions

Pitch contrasts are secondary. Report their estimates and 95% intervals in both axes, but do not promote a nominal interval crossing or excluding zero into a confirmatory claim unless the team prospectively updates this plan before measurement and justifies the change. The interaction and all four-way classification metrics remain exploratory. A classifier is not the primary success criterion.

### 5.3 Drift and data-quality handling

- Report every empty pre/post difference.
- Use facility-provided or independently measured calibration limits for any block-level quality flag.
- Define run exclusion rules before sample-labelled analysis. Valid examples include a documented DAQ failure, missing/invalid six-plane tracking, beam permit loss or a predeclared calibration-control failure.
- Never drop a block because its specimen contrast is inconvenient.
- If calibration-derived drift limits are unavailable, retain the data, report the drift, and provide a labelled sensitivity analysis rather than applying an invented correction or exclusion threshold.
- Show results with and without any flagged block, with the reason recorded before interpreting specimen labels.

## 6. Material and specimen controls

Before beam time, record for every physical coupon:
- mass, external dimensions and measurement precision;
- filament manufacturer, grade, density evidence and current safety documentation;
- print orientation and all relevant print settings;
- supports, adhesives, coatings and other materials;
- physical sample ID, CAD/STL hash and print-batch provenance.

Compare measured areal-density differences and uncertainties alongside the CAD solid fractions. If the actual specimens differ in mass or material budget, report that as a limitation of the four-specimen comparison. Do not try to statistically remove an extra solid-fraction covariate from the saturated four-cell factorial. A causal architecture study would require additional independently designed/matched specimens or a rematched geometry library, followed by a new mesh audit and transport validation.

## 7. Event budget and facility dependency

The current 10,000 accepted reconstructed complete six-plane tracks inside the fixed 16 × 8 mm² incoming-intercept fiducial per acquisition run is a provisional target derived from finite-track resampling of five Geant4 training seed groups. It is not a physical rate, power guarantee or facility commitment. The 18,000-track figure is a higher-statistics option only if the assigned facility can support it.

Calculate beam time only after receiving the sustainable rate of unique accepted complete six-plane tracks that pass the fixed incoming-intercept fiducial and accounting for trigger association, dead time, rolling shutter, sample changes, calibration and analysis cuts. Preserve independent blocks; do not replace them with a single very large run.

## 8. Pre-beam acceptance checklist

- [ ] The assigned facility and its current beam/telescope documentation have been reviewed.
- [ ] Beam momentum, profile, divergence, usable track rate and run timing are confirmed or explicitly listed as unresolved.
- [ ] Plane positions, active areas, resolutions, efficiencies and calibration inputs are documented.
- [ ] The sample holder, clearances, alignment procedure and mounting repeatability are approved.
- [ ] The exact material, additives, supports and safety documentation have written approval.
- [ ] All four physical specimens are weighed and dimensioned, with uncertainties and provenance.
- [ ] The run-order JSON is generated, archived and frozen before acquisition.
- [ ] The primary observable, fiducial, quality rules and decision rule are frozen.
- [ ] The team can explain why a valid null result is scientifically meaningful.
- [ ] The sealed simulation final-test cohort remains untouched unless separately authorized.

## 9. What this document does not resolve

This plan does not establish facility feasibility, material approval, physical specimen equivalence, sample-to-sample manufacturing variability, a validated four-way classifier or a causal topology effect. Those require physical measurements, facility answers and/or additional independently designed specimens. This internal plan is a control against post-hoc analysis choices, not a substitute for student-authored proposal work.
