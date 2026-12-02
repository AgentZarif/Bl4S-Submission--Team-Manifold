# Stage-B independent gyroid-map validation campaign

**Prepared:** 2 December 2026  
**Basis:** Stage-A run 46696091683, ELSA pilot runs 46876627264 / 46876799636 / 46883876953, and the completed ELSA Gaussian-beam pilot report  
**Status:** proposed; no Stage-B runs have been launched

## Objective

Test whether the four CAD gyroid classes can be classified using detector-hit-derived, position-resolved multiple-scattering maps on entirely new random seeds under the ELSA Gaussian-beam scenario. Neither Stage-A nor the ELSA pilot seed groups may appear in the Stage-B final test set.

The ELSA pilot gave 10/12 at 2.9 GeV/c and 12/12 at 3.2 GeV/c on the preselected 16 × 8 mm² window. At 2.9 GeV/c, sheet-4 mm recall was only 1/3. At 3.2 GeV/c it was 3/3, but its three top-versus-runner-up margins were only 0.0206, 0.0354 and 0.0506. Stage B must primarily test the 3.2 GeV/c result on new seed groups; the small sheet-4 mm margins make this the key stress class.

## Freeze before data generation

Candidate ELSA analysis frozen from the completed pilot:
- **Primary energy: 3.2 GeV/c only.** Keep 2.9 GeV/c as a separately reported secondary comparison; do not pool energies.
- 16 × 8 mm² centred analysis window, x ∈ [−8,+8] mm and y ∈ [−4,+4] mm;
- 1.0 mm spatial bins, 16 × 8 = 128 map cells;
- seven maps: median Δθx, median Δθy, central-68% half-width x/y, MAD scale x/y, median radial scattering;
- minimum five reconstructed tracks per cell; use the same missing-cell mask rule for templates and held-out maps;
- nominal target translation fixed at (0,0) mm and a fixed-origin map grid; Stage B tests ideal centring only;
- map-template classifier: for each candidate class, average the Pearson correlations across the seven corresponding spatial maps; assign the highest-scoring class;
- **Primary representation:** target-minus-matched-empty; target-only is a predeclared sensitivity comparison, not an opportunity to choose whichever performs better on final-test data.
- **Control comparison:** a position-independent seven-number global-scattering summary with a nearest class centroid, feature scaling fitted on training groups only. It must use the same training and held-out seed groups as the spatial-map classifier; it is a comparator, not a substitute primary method.
- keep the 16 × 8 mm² window, 1 mm binning, seven observables and score aggregation fixed before opening Stage-B test seeds. The alternate windows in the pilot's exploratory JSON must not be mined for a better Stage-B result.

All analysis is hit-only. Prohibited features remain target ID, seed ID, truth direction, truth energy and Geant4 target_path_mm.

The seven-metric score is a pilot-selected candidate. It must be reviewed and frozen by the team before Stage-B test seeds are opened. No bin width, metric, score aggregation, analysis window or threshold may be changed after inspecting the final test set.

## Independent seed split

Use 18 new seed groups that do not overlap with Stage-A seeds 202612101–202612103 or ELSA pilot seeds 202612201–202612203 and 202612211–202612213. Proposed fixed seed manifest:

| Partition | Seed groups | Use |
|---|---:|---|
| Training | 5 | Build one map template per class |
| Validation | 3 | Verify the frozen pipeline and predeclared go/no-go rule |
| Final test | 10 | Untouched final generalization estimate |

Use seed groups 202612301–202612305 for training, 202612306–202612308 for validation, and 202612309–202612318 for final test. Record and hash this manifest in the fit/validation artifact before final-test generation.

A seed group consists of four target runs (network-4, network-8, sheet-4, sheet-8) and one empty-control run. Use the same seed label across the five runs to match the initial beam-generation sequence, but do not claim exact event-by-event pairing after transport begins. In any evaluation, the entire seed group is held out together.

### Separate compute phases

Run Stage B in two sequential campaigns, not one 300-minute job:

1. **Fit/validation phase:** 5 training + 3 validation seed groups = 8 groups.
2. **Final-test phase:** 10 untouched test seed groups, launched only after the frozen classifier, code commit, feature list, nuisance policy and numerical decision thresholds have been recorded.

Do not inspect final-test raw CSVs, maps or labels before the classifier freeze. Keep the final-test artifact separate from the fit/validation artifact. The seed manifest may be pre-generated and hashed; it must not be used to tune the method.

## Event budget and runtime feasibility

The merged-main ELSA pilot ran 300,000 primaries (24 target runs + 6 empty controls) in about 50 minutes on the successful GitHub-hosted runner. Linear scaling is only a rough planning estimate. Use 20,000 primaries per target and empty run to increase occupancy, especially in the low-illumination edge cells:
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

### Stage-C robustness campaign — separate from the nominal Stage-B test

Stage B is deliberately a **nominal, fixed-origin** test. It does not demonstrate tolerance to misplacement. Do not tune sample registration on the Stage-B final-test results.

If nominal Stage-B passes, conduct a separate nuisance/robustness campaign:
- generate genuinely translated target geometries in Geant4 (not only relabel x0/y0 in an existing CSV);
- use randomized x/y offsets, for example ±0.25, ±0.5 and ±1.0 mm, with offsets assigned by seed group and kept independent of the class;
- compare the frozen fixed-origin classifier with a bounded registration method;
- select any registration bounds and interpolation strategy using Stage-C development/validation seeds only;
- if a registered classifier is selected, run a new untouched robustness test bank after that method is frozen;
- separately test rotation, hit-position resolution, correlated plane alignment, beam divergence/profile, momentum spread, efficiency, PLA density/composition, CAD/print tolerances and coupon areal-density differences.

A favourable nominal Stage-B final test supports a claim only for a well-centred fixed-view measurement. A more general experimental feasibility claim additionally requires Stage-C alignment robustness and operator-confirmed positioning capability.

The ELSA Stage-B nominal model should use the pilot configuration: independent Gaussian transverse coordinates σx=4.0 mm and σy=2.0 mm, angular divergences 0.5/0.2 mrad RMS, six 20 × 10 mm² silicon planes at z=−75,−50,−25,+25,+50,+75 mm, 50 μm silicon, 3 μm hit-coordinate smearing, and the provisional C3H4O2 PLA model at 1.24 g/cm³. The beam widths/divergences remain scenario inputs, not operator-confirmed settings; the plane positions, plane material budget and response model are also provisional. Add measured ELSA energy spread, beam profile and DAQ response only after operators supply the corresponding details.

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

**Stage-B scope decision:** the first Stage-B campaign is fixed to a centred (0,0) mm target and fixed-origin analysis. It intentionally does not claim to test translation or registration robustness. Those tests have been moved to the separate Stage-C campaign above. Report the Stage-A translation sensitivity prominently, and make any claim from Stage B conditional on accurate sample centring.

## Prior-art constraint on the Stage-B claim

The Stage-B result must be framed against the established TBMST technique of Jansen & Schütze (2018), which already uses GeV electrons, a tracking telescope, position-resolved angular-variance maps and multiple rotations for 3D reconstruction. Do not present those components as new. Stage B tests the narrower fixed-view classification of this finite gyroid library, not arbitrary 3D reconstruction. The final report must state that a single projection is not a general 3D reconstruction and that X-ray CT is already a conventional TPMS characterization method. See PRIOR_ART_AND_NOVELTY_BOUNDARY_2026-12-02.md.


## Facility-specific ELSA scenario gate (added 2 December 2026)

A separate ELSA Gaussian-beam mode has been exercised successfully without changing the uniform-disk default. Three corrected campaigns (46876627264, 46876799636 and merged-main 46883876953) each ran 300,000 primaries: three seed groups per energy, four target geometries plus matched empty controls, and 10,000 primaries per run. The merged-main result is documented in [ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md](./ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md).

The Actions logs confirm the configured beam profile and settings: σx=4.0 mm, σy=2.0 mm, divergences0.5/0.2mrad RMS, 20×10mm² active tracker and separate 2.9/3.2GeV/c momenta. These remain **scenario inputs**, not operator-confirmed beam settings. The run_metadata.json files omit the beam profile and dimensions; the Stage-B implementation must serialize them. The reused Stage-A evaluator also leaves a stale Stage-A purpose string in its JSON output; Stage-B must write a correct ELSA-specific analysis manifest.

The 3.2 GeV/c pilot result is 12/12 (three seed groups), but the sheet-4 mm score margins are small. The 2.9 GeV/c result is 10/12 with sheet-4 mm recall 1/3. Both energies remain separately reported. Neither is a final independent classification test.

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

## ELSA pilot result and Stage-B decision (2 December 2026)

The completed ELSA pilot is reported in [ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md](./ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md). The primary 16 × 8 mm², 1 mm, seven-map target-minus-empty diagnostic gives:
- 2.9 GeV/c: 10/12; sheet-4 mm recall 1/3.
- 3.2 GeV/c: 12/12; all three held-out sheet-4 mm cases correct, but median class margin only 0.0354 and minimum 0.0206.

The primary Stage-B hypothesis is therefore fixed at **3.2 GeV/c**. The 2.9 GeV/c pilot result is not pooled with it and should remain a separate comparison. This energy choice is a development-stage decision made using the pilot; the new Stage-B final-test seed groups are untouched.

### Proposed pre-registered Stage-B decision rule

Before generating or opening the final-test artifact, the team should freeze these proposed thresholds:
1. Overall accuracy at least 80% across the 40 final-test class assignments (10 seed groups × 4 classes).
2. Balanced accuracy at least 75%.
3. Recall at least 70% for every class, especially sheet-4 mm.
4. A seed-group bootstrap 95% lower confidence bound for overall accuracy above the 25% four-class chance baseline.
5. A seed-group permutation test with p < 0.05 under a predeclared within-seed label-permutation scheme.

These are proposed go/no-go criteria, not observed results. They must be agreed, written to the protocol hash and committed before final-test data are inspected. A failed validation phase means revise the method using development data and allocate a new untouched final-test seed set; do not tune against the existing Stage-B final test.

### Fixed, pre-registered numerical decision thresholds

The final Stage-B test is judged against the following thresholds, declared before its data are generated or inspected:
- overall accuracy ≥ 80% over 40 class assignments;
- balanced accuracy ≥ 75%;
- recall ≥ 70% for each class, especially sheet-4 mm;
- seed-group bootstrap 95% lower confidence bound for accuracy > 25%;
- within-seed class-label permutation test p < 0.05.

These are proposed acceptance thresholds for the simulation claim, not estimates of physical experiment success. They are stored as part of the hashed Stage-B protocol. Validation results may be used to decide whether to proceed; the final-test results must not be used to change the thresholds or classifier.

### Stage-B data-provenance fixes

Before Stage-B generation:
- write beam profile, sigmas, divergences, tracker dimensions, plane positions/thickness, hit resolution, energy and material radiation length into every per-run metadata file;
- generate a separate analysis manifest containing window, binning, feature list, cell occupancy threshold, classifier score, template seed list and source commit;
- remove the inherited Stage-A purpose label from the ELSA output metadata;
- package per-file SHA-256 checksums, raw hits, empty controls, analysis JSON and all Geant4 logs;
- keep training/validation and final-test artifacts separate, with final-test data not downloaded until the freeze is recorded.

The ELSA pilot's 30 raw hit CSVs and 30 run metadata files were byte-identical across three same-seed campaign executions. This establishes reproducible output for the pilot seeds; it does not substitute for the new Stage-B seed groups.

## CAD material-volume and global-summary confound controls

The ELSA pilot result report now includes a position-independent global-summary diagnostic. At 3.2 GeV/c, the seven global scattering summaries classified only 7/12 held-out class assignments, compared with 12/12 for the seven position-resolved maps. This is consistent with spatial pattern carrying additional information, but the comparator is exploratory and only three seed groups are available. See [ELSA_GLOBAL_SUMMARY_BASELINE_2026-12-02.json](./ELSA_GLOBAL_SUMMARY_BASELINE_2026-12-02.json) and the associated script.

The four CAD STLs do not have exactly equal solid fractions:
- network-4 mm: 49.9399%;
- network-8 mm: 49.9422%;
- sheet-4 mm: 50.3133%;
- sheet-8 mm: 50.0190%.

The sheet-4 mm STL is about 0.693% higher in solid volume than the mean of the other three. Pearson spatial-map correlation is invariant to a uniform affine rescaling of each flattened feature map, so a pure global scale difference is not sufficient by itself to explain the spatial-template score. But local wall distribution and physical as-built mass differences remain confounds.

**Required before a topology-only claim:**
1. Either regenerate all four CADs to a common measured solid fraction, or preserve the existing geometries and explicitly limit the claim to classification of these four as-supplied CAD meshes.
2. In the physical campaign, record coupon mass, dimensions and calculated areal density for each coupon; target a predeclared mass-matching tolerance.
3. Add a global-summary-only baseline to Stage-B reporting (already developed for the pilot) to show whether position-resolved maps add information beyond a single overall scattering vector.
4. Include the measured mass/areal-density spread as a nuisance parameter; if it is large enough to change class assignments, revise the sample fabrication or narrow the claim.

The Stage-B final-test bank must not be used to tune solid fractions, global features or nuisance ranges. These decisions belong in the fit/validation phase.
