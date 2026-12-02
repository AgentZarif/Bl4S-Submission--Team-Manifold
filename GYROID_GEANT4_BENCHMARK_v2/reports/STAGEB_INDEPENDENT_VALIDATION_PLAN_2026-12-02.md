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

### Separate compute phases

Run Stage B in two sequential campaigns, not one 300-minute job:

1. **Fit/validation phase:** 5 training + 3 validation seed groups = 8 groups.
2. **Final-test phase:** 10 untouched test seed groups, launched only after the frozen classifier, code commit, feature list, nuisance policy and numerical decision thresholds have been recorded.

Do not inspect final-test raw CSVs, maps or labels before the classifier freeze. Keep the final-test artifact separate from the fit/validation artifact. The seed manifest may be pre-generated and hashed; it must not be used to tune the method.

## Event budget and runtime feasibility

Stage A ran 150,000 primaries (120,000 target + 30,000 empty) in 25 minutes 31 seconds on the successful GitHub-hosted runner. Linear scaling is only a rough planning estimate, but it gives a useful compute bound.

For Stage B, use 20,000 primaries per target and empty run to target approximately 60–65 accepted tracks per 1 mm cell:
- **Fit/validation:** 8 groups × 5 runs/group × 20,000 = 800,000 primaries. Linear Stage-A estimate ≈ 136 minutes.
- **Final test:** 10 groups × 5 runs/group × 20,000 = 1,000,000 primaries. Linear Stage-A estimate ≈ 170 minutes.
- **Total:** 18 groups × 5 runs/group × 20,000 = 1,800,000 primary electrons. Linear Stage-A estimate ≈ 306 minutes across both separate jobs.

Each phase is expected to remain below the 300-minute per-job limit with margin, subject to compile/setup/analysis overhead and event-rate variability. Use a 300-minute job timeout, but split each phase into smaller resumable seed batches if the measured rate or failure recovery requires it. Do not assume the 306-minute total can be run as one job.

Each artifact should contain the phase name, seed manifest, geometry identifiers, run logs, raw hit CSVs, maps, code commit SHA, analysis protocol hash and SHA-256 checksums. The final-test artifact should not be downloaded or analysed until the freeze is complete.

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


## Facility-specific ELSA scenario gate (added 2 December 2026)

A separate preliminary ELSA Geant4 mode has been added without changing the existing uniform-disk default:
- 2.9 and 3.2 GeV/c electron scenarios run separately;
- Gaussian transverse source widths σx = 4.0 mm and σy = 2.0 mm;
- independent angular divergences 0.5 mrad and 0.2 mrad;
- six tracker planes with a 20 × 10 mm² active area;
- candidate 16 × 8 mm² map window, fitting the 16 × 16 mm sample and leaving 2 mm horizontal / 1 mm vertical margins to the nominal tracker edge;
- provisional PLA repeat-unit material, which still requires ELSA-specific fire-safety review.

These source widths/divergences are **scenario inputs within the published adjustable-beam ranges**, not ELSA-confirmed beam settings. The actual beam profile and orientation conventions must be agreed with the operators.

The first ELSA pilot uses three new seed groups per energy, four target geometries plus matched empty controls, and 10,000 primaries per run. This is a feasibility pilot only. It is not the Stage-B final independent classifier test.

### ELSA rolling-shutter and rate gate

The published ANEMONE readout is a 115 μs rolling shutter. The ELSA feasibility prompt separately recommends limiting beam rate to 100 kHz, but it does not say that 100 kHz is a valid six-plane track-reconstruction rate.

For a simple Poisson-arrival sanity check, a 115 μs interval has expected arrivals μ = R × 115 μs. At 100 kHz, μ = 11.5; at 1 kHz, μ = 0.115. The probability of at least two arrivals in one such interval would be about 99.987% and 0.613%, respectively, **if** the 115 μs interval behaved like a single event gate. Mimosa26 rolling-shutter row timing and the TLU/DAQ matching scheme may behave differently, so this is not a detector pile-up prediction.

Before ELSA is marked feasible, ask the operators for:
1. the practical track-rate limit for six-plane reconstruction;
2. what the 115 μs shutter period represents (frame readout, effective row integration, or minimum frame spacing);
3. how six-plane hits are associated in time and whether more than one beam electron can be tracked in one readout frame;
4. whether a controlled low-rate mode (e.g. 100 Hz–1 kHz) is available without affecting beam quality;
5. how trigger/TLU timing and spill/pause structure are recorded.

The beamline's recommended 100 kHz ceiling must not be adopted as the telescope's usable rate without confirmation. The rate/rolling-shutter study is recorded in [ELSA_ANEMONE_RATE_AND_ROLLING_SHUTTER_FEASIBILITY_2026-12-02.md](./ELSA_ANEMONE_RATE_AND_ROLLING_SHUTTER_FEASIBILITY_2026-12-02.md).

### Material condition for ELSA

The ELSA prompt strongly discourages flammable targets and requires early safety review. PLA is not automatically approved. Obtain written review of the exact filament SDS, technical datasheet, printed material, mass, geometry, colourants, support residues, coatings, adhesives and cleaning materials. If ELSA rejects PLA, the existing PLA Stage-A results do not transfer to alumina; the STL wall fraction/material model and entire transport campaign must be redone. The Geant4-derived alumina t/X0 estimate is archived in the sample-material review and JSON report.
