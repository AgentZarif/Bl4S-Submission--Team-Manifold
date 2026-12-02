# Stage-B independent gyroid-map validation campaign

**Prepared:** 2 December 2026  
**Basis:** Stage-A run 46696091683 and the Stage-A template diagnostic report  
**Status:** proposed; no Stage-B runs have been launched

## Objective

Test whether the four CAD gyroid classes can be classified using detector-hit-derived, position-resolved multiple-scattering maps on entirely new random seeds. The Stage-A maps are development data only and must never appear in the final test set.

The primary challenge is sheet-4 mm, which was misclassified as network-8 mm in one of three Stage-A leave-one-seed-out folds and had weak correct-template margins.

## Freeze before data generation

Candidate analysis selected from Stage A:
- 14 × 14 mm² analysis window, x,y ∈ [−7,+7] mm;
- 1.0 mm spatial bins, 14 × 14 map cells;
- seven maps: median Δθx, median Δθy, central-68% half-width x/y, MAD scale x/y, median radial scattering;
- map-template classifier: for each candidate class, average the Pearson correlations across the seven corresponding spatial maps; assign the highest-scoring class;
- target-only and target-minus-empty representations retained as a declared sensitivity comparison, not as an opportunity to pick whichever wins on test data.

All analysis is hit-only. Prohibited features remain target ID, seed ID, truth direction, truth energy and Geant4 target_path_mm.

The seven-metric score is a pilot-selected candidate. It must be reviewed and frozen by the team before Stage-B test seeds are opened. No bin width, metric, score aggregation, analysis window or threshold may be changed after inspecting the final test set.

## Independent seed split

Use 18 new seed groups that do not overlap with Stage-A seeds 202612101–202612103:

| Partition | Seed groups | Use |
|---|---:|---|
| Training | 5 | Build one map template per class |
| Validation | 3 | Verify the frozen pipeline and predeclared go/no-go rule |
| Final test | 10 | Untouched final generalization estimate |

A seed group consists of four target runs (network-4, network-8, sheet-4, sheet-8) and one empty-control run. Use the same seed label across the five runs to match the initial beam-generation sequence, but do not claim exact event-by-event pairing after transport begins. In any evaluation, the entire seed group is held out together.

## Event budget

Stage A used 10,000 primaries per target/seed and produced about 6,230 tracks inside the analysis window (median about 32 tracks per 1 mm cell). For Stage B, use 20,000 primaries per target and empty run to target approximately 60–65 accepted tracks per 1 mm cell.

The proposed total is:
- 18 seed groups × 4 target geometries × 20,000 = 1,440,000 target primaries;
- 18 empty controls × 20,000 = 360,000 empty primaries;
- total = 1,800,000 primary electrons.

Run training/validation and final test in separate campaigns/artifacts. Do not upload or inspect final-test labels until the trained templates, evaluator code, nuisance policy and acceptance criteria have been frozen and hashed. Each artifact should contain the seed manifest, geometry identifiers, run logs, CSVs, maps, code commit SHA and SHA-256 checksums.

## Primary metrics and reporting

On the untouched final test set report:
- four-class confusion matrix;
- overall and balanced accuracy;
- per-class recall and precision, particularly sheet-4 mm;
- correct-template versus next-best-template score margins;
- confidence intervals resampled at seed-group level;
- a seed-level permutation baseline;
- target-only versus target-minus-empty sensitivity, as predeclared.

The Stage-A 11/12 result is not the target performance threshold. It is an exploratory result on three seeds. The team must declare numerical go/no-go thresholds before opening the Stage-B test bank. Do not tune them after seeing test outcomes.

## Robustness scans

After nominal validation, test predeclared nuisance ranges:
- incident beam divergence and nonuniform spatial profile;
- momentum setting and momentum spread within the permitted beam range;
- hit-position resolution and tracker active-area/efficiency assumptions;
- target translation and rotation;
- PLA density/composition uncertainty;
- CAD/print dimensional tolerances and actual coupon areal-density deviations.

The model presently assumes a uniform 10 mm-radius beam, 1 mrad RMS divergence, six 20 × 20 mm² silicon planes, 50 μm thickness, 3 μm hit smearing, and a provisional C3H4O2 PLA model at 1.24 g/cm³. These assumptions are not confirmed DESY specifications or measured coupon properties. Nuisance ranges should be finalized after the official beamline configuration is confirmed.

## Go/no-go logic

Proceed toward a proposal claim of reliable architecture discrimination only if:
1. the frozen detector-only classifier is clearly above the 25% four-class chance baseline on the untouched test seed groups;
2. no class, especially sheet-4 mm, has unacceptably low recall;
3. uncertainty intervals and seed-level permutations support the result;
4. the correct-template margins remain stable across independent seeds;
5. plausible beam, detector, alignment and material variations do not erase the separation.

If network-vs-sheet works but pitch classification fails, narrow the research question to architecture discrimination. If sheet-4 remains confused with network-8, do not conceal it by reporting only binary averages; either refine the physical target library or reduce the claim to the distinctions actually supported.

If the detector-only map classifier fails, revisit the scientific question before scaling simulation further. Do not use Geant4 truth path length as a proxy for an observable.


## Stage-A nuisance scan update (2 December 2026)

A post-pilot reduced-order stress test has now been added in [STAGEA_NUISANCE_SENSITIVITY_2026-12-02.md](./STAGEA_NUISANCE_SENSITIVITY_2026-12-02.md). It reprocessed the existing six-plane hits, without Geant4 re-transport.

Effective hit resolution:
- 3 μm baseline: 11/12 correct.
- 5 μm: 10/12.
- 7 μm: 9/12.

Horizontal map displacement of held-out target runs:
- 0.1–0.3 mm: 11/12 in this pilot.
- 0.4 mm: 8/12.
- 0.5 mm: 7/12.
- 0.6–0.9 mm: 6/12.
- 1.0 mm: 4/12.

The response is not monotonic at sub-bin shifts, which is consistent with sensitivity to the hard 1 mm grid phase. A 0.5 mm y-only shift retained 11/12, while a 0.5 mm shift in both axes gave 8/12. These are not measured mechanical tolerances; translation was applied to reconstructed x0/y0 while holding scattering angles fixed.

**Stage-B requirements are therefore strengthened:**
1. Include randomized x/y sample offsets and a translated-STL Geant4 run, not only coordinate relabelling.
2. Compare a frozen, bounded spatial-registration fit against fixed-origin maps. Train/validation seeds may be used to choose the registration strategy; final test seeds may not.
3. Test bin-grid phase sensitivity and a smoothed/continuous map representation.
4. Include 3, 5 and 7 μm independent hit noise, then separate correlated plane-alignment errors.
5. Report four-class performance and class-specific recall, especially sheet-4 mm, both before and after registration.

Do not freeze the final test protocol until the alignment/registration strategy is fixed on validation seeds.

## Prior-art constraint on the Stage-B claim

The Stage-B result must be framed against the established TBMST technique of Jansen & Schütze (2018), which already uses GeV electrons, a tracking telescope, position-resolved angular-variance maps and multiple rotations for 3D reconstruction. Do not present those components as new. Stage B tests the narrower fixed-view classification of this finite gyroid library, not arbitrary 3D reconstruction. The final report must state that a single projection is not a general 3D reconstruction and that X-ray CT is already a conventional TPMS characterization method. See PRIOR_ART_AND_NOVELTY_BOUNDARY_2026-12-02.md.
