# Team Manifold — BL4S 2027 execution sprint checkpoint

**Updated:** 15 December 2026  
**Purpose:** operational and technical readiness record. This is not proposal prose and must not be submitted as the student-written proposal.

## 1. Executive state

The experiment is a credible simulation-backed concept, but it is **not yet facility-ready or submission-ready**. The priority is closing external feasibility and eligibility gates while preserving a narrow, truthful scientific claim. The official application asks students to submit one student-authored written experiment proposal of up to 1,000 words; the 50-word form summary is separate. The optional one-minute video and optional 200-word outreach proposal are not prerequisites for entry.

| Area | State | What is actually established |
|---|---|---|
| Research question | Scoped, with limitations | A finite-specimen response comparison across four supplied gyroid designs; not a pure topology-causality test |
| CAD | Four designs available | Four 16 mm cubes; mesh and solid-fraction audits exist |
| Stage-B discrimination | Failed predeclared gate | 10/12 overall, but sheet-4 recall 1/3; do not claim a validated four-class classifier |
| Primary global-width contrast | Exploratory simulation signal | Positive network/sheet contrast in development and post-hoc archived validation groups; not physical confirmation or prospective independent validation |
| Facility compatibility | Conditional | ELSA is the closest modelled fit; CLEAR requires a new experiment/simulation model; DESY must be treated as a separate parameterization |
| Material | Candidate only | Nominal AlSi10Mg surrogate has been added to Geant4; no supplier-certified alloy, measured coupon density, safety approval or quote |
| Printability | Preliminary geometry screen passed | Sampled local-normal thickness proxy run completed; not a process qualification or supplier sign-off |
| Physical specimens | Not manufactured | Manufacturing deferred until selection and written facility/material approval |
| GyroidMCS | 0.1.0 pre-alpha | Useful software prototype; not a stable 1.0.0 library release |
| Team | Four previously confirmed | Fifth member still required for a winning-team invitation |
| Proposal/video | Student proposal not complete | Video deliberately deferred until after written proposal |

## 2. Official 2027 submission and eligibility requirements

Checked against the live official BL4S pages on 15 December 2026:

- Deadline: **12 March 2027, 23:59 CET (Geneva time)**.
- Written experiment proposal: PDF, up to 1,000 words. The form accepts up to 1,100 words (10% tolerance), but aim for 1,000 or fewer.
- Required content: motivation for taking part and choosing the topic; the experiment idea and how the beam will be used; what the team hopes to take away.
- The form asks for an approximately 50-word summary.
- Video (one minute) and outreach proposal (up to 200 words) are optional; winners are selected on the written proposal alone.
- Students must create the proposal themselves. The official feasibility guidance says AI must not write or generate it. Use AI only as a feasibility sounding board, for factual/calculation checks and for critique; students must verify technical answers against source documents.
- A team needs at least five student members to be eligible for the winning experimental-site invitation. Teams with fewer than five may still submit and may be shortlisted, but cannot win the invitation. Up to nine students and one or two adult supervisors are invited.
- The form requires a student fallback contact who is at least 16 years old.
- Students under 16 on submission day may participate anonymously or with parental consent for data processing; parental consent is needed for a personalised certificate. Only students aged 16 or older on the first day of the September 2027 visit may travel to the experimental site. This is a strict safety rule.
- All student numbers and age-group totals on the form must reconcile. The form also asks for school/country information and the team's total preparation time.

Official pages:
- Terms: https://beamlineforschools.cern/terms-and-conditions/
- FAQ: https://beamlineforschools.cern/faqs/
- Proposal structure: https://beamlineforschools.cern/proposal-submission/
- Submission form: https://beamlineforschools.cern/registration-2027/
- Feasibility guide landing page: https://beamlineforschools.cern/experiment-feasibility/

## 3. Scientific scope supported by current evidence

### Working scientific question

Compare the detector response of the four specified finite gyroid specimens using an electron beam and upstream/downstream tracking, then test whether the labelled network/sheet and 4 mm/8 mm pitch contrasts are larger than run-to-run variability.

Do not claim that the experiment directly measures genus, Betti numbers, topology, or CAD chord counts. The telescope measures particle positions and reconstructed directions. The primary detector-derived quantities are projected angular deflections:

- Δθx = θx,out − θx,in
- Δθy = θy,out − θy,in

A robust whole-window central-68% half-width is:

- W68_x = [Q84(Δθx) − Q16(Δθx)] / 2
- W68_y = [Q84(Δθy) − Q16(Δθy)] / 2

Subtract the matched empty-holder/reference width as defined in the internal preregistration. Use independent run blocks as the unit for uncertainty; tracks inside one run are not independent experimental replicates.

### Interpretation limit: saturated 2×2 geometry

The four supplied CAD designs have different solid fractions:

| Design | CAD solid fraction |
|---|---:|
| Network 4 mm | 0.499399 |
| Network 8 mm | 0.499422 |
| Sheet 4 mm | 0.503133 |
| Sheet 8 mm | 0.500190 |

The mean sheet fraction is approximately 0.4508% higher than the mean network fraction. The 2×2 design already uses its four cell means to estimate intercept, architecture, pitch and interaction; an additional solid-fraction covariate is not independently identifiable from those same four cells. Repeated runs do not create more independent geometries.

Therefore the defensible claim is a comparison of **these four finite specimens**, with CAD material-volume imbalance disclosed. Do not claim a pure causal architecture/topology effect or that the samples are mass-matched.

### Existing model results

- The Stage-B four-class validation gate failed: 10/12 correct overall, but sheet-4 mm recall was 1/3, below the predeclared 70% per-class threshold. Keep the sealed final-test set untouched. Four-class classification is not the primary success criterion.
- A training-only global central-68 width contrast showed a positive sheet-minus-network difference in both projections. An already-used validation cohort showed the same sign in a later post-hoc review. These are hypothesis-generating simulation results, not physical confirmation and not a prospective independent validation.
- The separate truth-path diagnostic uses Geant4 internal target path information. It is a simulation mechanism diagnostic only and must never be described as an observable from the beam telescope.
- Prior art already includes GeV-electron multiple-scattering tomography. The team's scope is a constrained finite-specimen response comparison, not invention of MCS tomography.
- The earlier claimed 38.6% two-view gain was withdrawn. The corrected equal-total-exposure CAD screen selected normal incidence alone among the seven tested views. No detector-level two-view benefit has been demonstrated.

## 4. Beamline compatibility and the main facility risk

BL4S 2027 has three facilities and organizers allocate the host laboratory. The experiment cannot assume a chosen site.

| Facility | 2027 published envelope | Current experiment consequence |
|---|---|---|
| ELSA, Bonn | Electron beam 0.8–3.2 GeV; ANEMONE six-plane Mimosa26 telescope; few-µm tracking; 2 × 1 cm² active area; 115 μs rolling shutter | Closest match to the existing 3.2 GeV six-plane model. The model's plane positions, silicon thickness, beam profile, divergence and hit smearing remain assumptions; real trigger/readout and usable complete-track rate are unconfirmed. |
| DESY | Electron or positron beam 1–6 GeV/c; beam telescope described in the main Beams & Detectors guide | Potential high-energy alternative, but exact telescope configuration, beam phase space, rate and sample mounting must be confirmed for this measurement. |
| CLEAR, CERN | Electron beam 60–220 MeV/c; available list includes scintillators, lead-glass calorimeters, YAG/cameras and TimePix3; 1 × 1 m experimental area | The current 3.2 GeV/six-plane detector simulation cannot be transferred. A CLEAR assignment requires a new low-energy transport and detector-observable model. |

Critical detail: ELSA's recommended 100 kHz is a beam-rate limit/recommendation, **not** a demonstrated rate of uniquely associated six-plane tracks. Its 115 μs rolling shutter and trigger association must be resolved with the facility. The candidate 16 × 8 mm² fiducial window fits the published 20 × 10 mm² active area, but the entire 16 × 16 mm² coupon face does not fit inside the telescope's 10 mm vertical active dimension. The proposed central window only uses part of the sample.

The 2027 ELSA prompt says flammable/radioactive targets are strongly discouraged and all detector/sample equipment must fit the dedicated footprint. The CLEAR prompt strongly discourages flammable/radioactive materials and limits the apparatus to 1 × 1 m. BL4S's 2027 Example Experiments says only non-combustible, non-biological materials can be tested at CERN and DESY. Written facility approval is required for the exact material and any residual support, coating, adhesive or other constituent.

Official source documents:
- Beams & Detectors: https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf
- ELSA feasibility prompt: https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf
- CLEAR feasibility prompt: https://beamlineforschools.cern/wp-content/uploads/2026/12/Feasibility_Prompt_CLEAR-CERN.pdf
- Example Experiments 2027: https://beamlineforschools.cern/wp-content/uploads/2026/10/BL4S_Example_Experiments_2027.pdf

## 5. Material and manufacturing state

The Geant4 code now supports:
- historical PLA repeat-unit model (not an approved target specification);
- effective porous alumina wall approximation (not a measured project coupon);
- nominal AlSi10Mg surrogate, 90.0 wt% Al / 9.7 wt% Si / 0.3 wt% Mg at 2.67 g/cm³.

The AlSi10Mg definition is a representative nominal material model, not a powder-batch certificate, a selected vendor grade, or a measured as-built density. Replace it with supplier-certified chemistry and measured coupon density before any quantitative physical claim. No physical coupons have been manufactured, purchased, or approved. No material quote validates the BDT 5,000 target; that remains a budget goal only.

The Geant4 material-pilot campaign completed successfully in
[Actions run 49468162946](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49468162946).
Four earlier duplicate runs also completed, but run 49468162946 is the
canonical report source. It passed 101 regression tests, built Geant4 Option
4, completed all 50 acquisitions, verified 50 run-metadata files, 50 hit
CSVs and 100 SHA-256 digests, and required at least 10,000 reconstructed complete six-plane tracks per
run after the fixed 16 × 8 mm² incoming-intercept fiducial cut. The archived
material-comparison results are in
`GYROID_GEANT4_BENCHMARK_v2/reports/ALSi10Mg_MATERIAL_PILOT_RESULTS_2026-12-15.md`.
The material workflow is now manual-only to prevent duplicate future runs.

A separate VTK local-normal-thickness geometry screen completed successfully (run 49470221278). It samples 5,000 area-weighted triangle centroids per STL and uses inward surface-normal ray intersections. It is a local geometric proxy, not a global minimum-feature calculation, not a manufacturing simulation, and not a supplier qualification. Current sampled minima range from about 0.115 to 0.202 mm; roughly 1.0–2.1% of valid sampled surface-normal measurements fall below 0.3 mm depending on geometry. Some rays have no exit within the chosen local-depth limit and are excluded from percentiles. Treat these as red flags for supplier review, not as process capability or automatic failure/pass.

The four-geometry thickness screen is stored in GitHub Actions run 49470221278:
https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49470221278

Do not manufacture before selection and written safety/material/process approval, as the team decided. No assumption that AlSi10Mg is affordable below BDT 5,000 is justified without a complete quote.

## 6. Provisional measurement protocol — not facility-confirmed

Planning design only:
- four existing specimens; one normal-incidence measurement view;
- five independent run blocks;
- each block contains empty reference before, four specimen acquisitions in randomized order, and empty reference after (30 acquisition runs total);
- use complete incoming/outgoing tracks and reconstructed Δθx/Δθy;
- report W68_x and W68_y separately;
- use the block as the statistical unit;
- predeclare architecture contrast as primary, pitch contrast secondary, architecture×pitch interaction exploratory;
- a null result (effect smaller than run-to-run variation) is a valid scientific outcome.

The 10,000 accepted reconstructed complete six-plane tracks inside the fixed 16 × 8 mm² incoming-intercept window per acquisition run is a provisional simulation-based planning target only; 18,000 is a higher-statistics option. Do not translate these counts into beam time until the assigned facility confirms a sustainable clean-track rate after trigger, shutter, DAQ and quality cuts. The five-block plan may need revision to fit the actual available time.

## 7. Work completed in this sprint

### Geant4 material model and analysis
- Added nominal AlSi10Mg material definition to the Geant4 detector construction.
- Added material-specific run metadata including nominal composition and an explicit surrogate qualification.
- Generalized target path diagnostic wording so it no longer implies every target is PLA.
- Added a hit-only material-pilot evaluator. It reads only event, plane, x_mm and y_mm; it ignores target_path_mm and truth columns.
- Added tests for factorial contrast signs, Student-t block-level uncertainty, metadata validation, hit-only reconstruction and paired material-model comparisons.
- Added a paired five-seed, 2-material × 5-block × 5-run CI campaign.
- Fixed a missing SciPy dependency in the Geant4 test environment.
- The regression suite and Geant4 Option 4 build passed; the complete 50-run simulation, hit-only evaluation, completeness checks and artifact upload passed in canonical run 49468162946.

### Local thickness geometry audit
- Added a VTK local surface-normal intersection audit for all four meshes.
- Added analytic cube and sphere controls and an open-plane censoring test.
- Corrected the method to exclude rays that reach the ray-depth endpoint instead of reporting the endpoint as wall thickness.
- Added complete sample accounting and a dedicated CI workflow.
- The corrected audit passed the analytic tests and all four mesh sampling checks in run 49470221278.

### Material-pilot interval and hit-resolution audit (15 December 2026)
- Corrected an off-by-one Student-t critical-value lookup in `evaluate_material_pilot.py`. The table is keyed by sample count, but the old code indexed it by degrees of freedom. Five-block intervals now use t(0.975, 4) = 2.776445 rather than 3.182446; point estimates and between-block SDs are unchanged.
- Replaced the material-pilot report intervals and updated the interpretation: the nominal x-axis difference between the two material models narrowly excludes zero at the original 3 μm assumption, while y does not. The x interval already overlaps zero at the 3.24 μm MIMOSA26 literature-reference point resolution.
- Added a reduced-order 3.24/4/5/6 μm per-hit noise augmentation audit of the 50 existing target/reference hit files. Twelve noise realizations per scenario were averaged within each original seed block; no new Geant4 transport was run.
- Added regression tests for the exact three- and five-block t intervals and the hit-resolution formula, plus the reusable script `reports/reproduce_material_resolution_sensitivity.py`. The full method and caveats are in `reports/TRACKER_ANGULAR_RESOLUTION_AUDIT_2026-12-15.md`.

- Reproduced corrected machine-readable material and resolution outputs from the checksum-pinned raw-hit artifact in post-merge workflow [49728358196](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49728358196). Artifact 16966293255 SHA-256: `bc0ea4f4c4793cbb3317614d2d98fc5895ed7167bdf9ab5a80ddd28eaf510d9d`; the sensitivity JSON includes the 3.24 μm MIMOSA26 reference.
- The separate analytic intra-arm spacing calculation and its seven regression tests passed in workflow [49728358209](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49728358209). Its 20–150 mm values are generic EUDET-type literature scenarios, not confirmed ANEMONE plane settings.
- Added a post-merge upload step; workflow [49729757185](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49729757185) passed and published the 12-case plane-spacing JSON as artifact 16967392958 (archive SHA-256 `08ff06fe1ef54ef71be8bce2ecd92c08980a364b56cee931a69f385246083372`).
- Cross-checked the 3 μm simulation smearing against MIMOSA26 literature. The EUDET-type telescope paper reports 3.24 ± 0.09 μm intrinsic single-point resolution, distinct from its 1.83 ± 0.03 μm track-pointing result for a particular 5 GeV / 20 mm-spacing setup. ANEMONE is identified as an EUDET-type replica. Added a 3.24 μm raw-hit sensitivity reference; this is not an ELSA calibration or a Geant4 configuration change.

### Tracker material-budget completeness audit (16 December 2026)
- Inspected the actual Geant4 detector construction: six 50 μm silicon planes, with no Kapton, jigs, support, cooling or board material represented.
- Calculated the current sensor-only model as 0.0032034 \\(X_0\\). The published EUDET-type reference sandwich (54 μm silicon plus two 25 μm Kapton foils per plane) gives 0.0045101 \\(X_0\\) across six planes.
- The paper's complete telescope totals are 0.0048 \\(X_0\\) at 20 mm and 0.0070 \\(X_0\\) at 150 mm, 49.84% and 118.52% above the current silicon-only model. These remain EUDET literature references, not confirmed ANEMONE material budgets.
- Added the reproducible comparison to the MIMOSA26 spacing calculator and its regression workflow. No Geant4 volumes, campaign inputs or results were changed. A scalar material-budget gap is not a substitute for the missing spatial material map.
- Cross-checked Fig. 2 in the Jansen paper: \(\varepsilon_{M26}\) is the telescope sensor-plane budget, while \(\varepsilon_{DUT}\) separately includes the DUT and associated material such as PCBs/cooling. The 0.0048/0.0070 \(X_0\) telescope references therefore exclude the gyroid specimen and holder; their material budget must be calculated separately.

### Workflow reliability correction
- Changed the expensive AlSi10Mg material-pilot workflow to manual-only. Do not add a push trigger for this full 50-run Geant4 campaign.
- Four duplicate jobs were launched by earlier code pushes during development. All completed successfully, but their repeated 50-run campaigns were redundant. Run 49468162946 is designated the canonical result because its full job, JSON report, raw CSVs and 100 file hashes were verified.

## 8. Proposal and team execution gates

| Gate | Current state | Evidence needed to close |
|---|---|---|
| Five team members | Four confirmed in prior team roster; fifth still open | Fifth student confirms participation |
| Adult coach | Must be identified | Coach accepts responsibility and can supervise full trip |
| Student fallback contact | Form requires at least one student aged 16+ | Identify contact privately before form completion |
| Under-16 submission privacy | Requires anonymous participation or parental consent for data processing | Coach checks each member's situation and uploads consent as needed |
| September 2027 travel eligibility | Only students 16+ on first day may travel | Privately verify the roster; plan remote contribution for any non-travelling member |
| Assigned-site compatibility | Unresolved | Facility/organizer confirms suitable beam, tracker and data-taking |
| Material approval | Not obtained | Written approval for exact alloy, final part, supports/residues and manufacturing route |
| Supplier/manufacturing | No supplier or price confirmed | Process review, quote and measured physical coupons after selection/approval |
| Physical specimens | Not built | Build only after selection and written approval |
| Written proposal | Must be created by the students | Student-written PDF and student-understood content |
| Video | Deferred | Optional, create after the written proposal |
| Outreach activity | Optional | Decide after the proposal is stable |

## 9. Immediate critical actions

1. Confirm the fifth student and the adult coach. Privately check the official age/consent fields and identify a student fallback contact aged 16 or older.
2. Ask BL4S directly whether a team member who cannot travel due to the September age requirement can participate remotely in data analysis, and what restrictions apply.
3. Send one concise feasibility request to BL4S asking whether the existing 16 × 16 × 16 mm gyroid target and one-view six-plane scattering measurement is best suited to ELSA or DESY, and whether CLEAR would require rejection/redesign.
4. Ask the facility to confirm usable complete-track rate, trigger/readout handling, sample holder/active-area alignment, beam profile/divergence and exact telescope geometry.
5. Ask for written acceptability of the exact proposed solid AlSi10Mg specimen and its complete manufacturing/residue documentation. Do not procure or handle metal powder; any manufacturing must be performed by an appropriately qualified, supervised supplier.
6. Treat the verified five-block material-pilot report as conditional simulation evidence only; do not repeat the 50-run campaign unless a named model or facility parameter changes.
7. Students write the proposal in their own words. Technical review may check factual consistency, physics, math, feasibility, word count and whether the team understands its null outcome; AI must not author the application.
8. Produce the optional one-minute video after the written proposal is internally stable.
9. Only after selection and written approval: manufacture, weigh, dimension, inspect and measure the actual coupons; replace nominal Geant4 material parameters with certified/observed properties; rerun the final material/facility simulation.

## 10A. Stage-C training-only classifier replay (15 December)

After the simulation package was merged, the guarded Stage-C candidate CI workflow passed on main in [Actions run 49526598844](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49526598844). It used only the pinned Stage-B `training/` partition and five seed groups, with leave-one-seed-group-out cross-validation (20 predictions).

The frozen mean-Pearson baseline scored 16/20 (80%), with sheet-4 recall 1/5. The amplitude-aware standardized-distance candidate scored 20/20 in both target-minus-empty and target-only representations, with 5/5 recall for every class. This is a useful development result, but the classifier choice was informed by the same five development groups. It is **not independent validation** and does not undo the earlier Stage-B held-out result (10/12 overall; sheet-4 recall 1/3).

The fresh Stage-C workflow remains manual-only, requires a successful preflight on the exact same commit, and requires the explicit `confirm_fresh_validation=true` input. The ten new validation seed groups were **not run** by this CI replay; no sealed final-test data was consumed. Do not call 20/20 a validation result. See `GYROID_GEANT4_BENCHMARK_v2/reports/STAGEC_TRAINING_ONLY_REPLAY_2026-12-15.md`.

## 11. GyroidMCS status

GyroidMCS remains **0.1.0 pre-alpha**, not stable 1.0.0. It supports geometry/STL auditing, CAD ray/path analysis, detector-hit reconstruction, robust observables, run-level/factorial analysis, provenance verification, a CLI/API and reproducible examples. The library is a useful enabling research tool and can be cited as such, but it is not itself evidence that the BL4S experiment has been validated. Do not relabel it 1.0.0 until its published release gates are completed, including larger-mesh performance and memory, broader edge-case references, provenance coverage and independent reproduction.
## 12. Current next actions after training-only replay
1. Freeze the amplitude-aware candidate only after reviewing the code, features and decision thresholds; do not tune against any held-out data.
2. Keep the Stage-C fresh-validation workflow gated. Run its preflight first; launch the ten new validation groups only after explicit team authorization and confirmation that all acceptance rules are frozen.
3. Preserve and report the outcome of fresh validation whether it passes or fails. Do not reuse the old Stage-B validation groups or label training-only cross-validation as independent validation.
4. Continue to prioritize assigned-facility beam/readout data, team eligibility, material approval and supplier feasibility over more classifier development.



## 13. ELSA readout-rate and momentum-spread audit (15 December 2026)

Added
[`docs/ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md`](ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md)
to separate published ELSA limits from modelling assumptions.

Key correction: ELSA's published **<0.8% energy spread at 3.2 GeV** has no width convention stated in the feasibility prompt. The existing 0.0256 GeV/c Gaussian sigma run is a sensitivity case only, not a facility-verified RMS beam spread.

The preferred secondary-user mode specifies 1 Hz–100 kHz extraction, and the ANEMONE Mimosa26 planes have a 115 μs rolling shutter. A Poisson-window calculation in the new note shows why the 100 kHz extraction ceiling cannot be interpreted as 100 kHz of clean, uniquely associated six-plane tracks. It is a screening calculation only, not a pile-up model or a rate recommendation. The time-reference-plane and TLU association details remain unconfirmed.

No Geant4 parameters or simulation claims were changed. The next technical dependency is a written ELSA answer on (i) momentum-distribution width convention at the target and (ii) sustainable accepted six-plane track rate/readout association.


## 14. ELSA operating-mode distinction correction (15 December 2026)

A second source-level review found that the ELSA documents describe two different operating modes. The preferred secondary-user mode is fixed at 2.9 or 3.2 GeV, with 1 Hz–100 kHz extraction and 4–8 s spills (depending on the primary experiment). The exclusive detector-test-beam mode permits 0.8–3.2 GeV and 1 Hz–625 MHz; the broader feasibility prompt gives 3–60 s spills with a 2 s pause. These envelopes must not be combined.

The facility table and rolling-shutter note now label the modes separately. The present BL4S concept should be assessed against the preferred secondary-user mode unless ELSA/organizers confirm otherwise. This supersedes the previous wording that incorrectly placed the 1 Hz–625 MHz and 3–60 s values inside the preferred secondary-user description. No Geant4 parameters or simulation results were changed.

Sources: [ELSA BL4S 2027 feasibility prompt](https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf), pp. 1–2; [BL4S 2027 Beams & Detectors guide](https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf), ELSA section.


## 15. ELSA beam-aperture and six-plane acceptance correction (15 December 2026)

A source-code review showed that the earlier centred-rectangle screen (91.11% in the analysis window and 97.53% in a single 20 × 10 mm² rectangle) omitted the configured beam divergence and conflated a single-plane aperture with six-plane tracking. That wording is superseded.

The material-pilot ELSA scenario launches particles at z = −100 mm with source-position widths σₓ = 4 mm and σᵧ = 2 mm and independent angular RMS values 0.5 mrad (x) and 0.2 mrad (y). Propagating those inputs to the sample centre gives σₓ(0) = 4.00031 mm and σᵧ(0) = 2.00010 mm. The ideal centred 16 × 8 mm² incoming-track analysis-window containment is therefore **91.10%**.

Using the same source widths and angular distributions, the six simulated tracker-plane positions, and the 20 × 10 mm² active area on every plane, the ideal **straight, unscattered empty-beam** probability of passing all six planes is **97.48%**. It is not the old single-rectangle 97.53% figure. A simultaneous illustrative 1 mm centroid offset in x and y reduces these values to 87.85% (analysis window) and 96.04% (six-plane empty beam).

An earlier independent NumPy ray ensemble using the same beam and tracker assumptions found 9,751/10,000 = 97.51% six-plane acceptance; the analytic result differs by only 0.03 percentage points, well within that ensemble's binomial sampling uncertainty. The numerical screen is a separate implementation, not an event-by-event replay.

All these values are ideal geometric calculations, not detector efficiencies, measured ELSA acceptance, or target-run acceptance. A specimen changes downstream trajectories; target runs must use target-specific complete-six-plane Geant4 hit counts and ultimately facility data. The beam centroid/profile, telescope registration, and readout association remain unconfirmed. The full equations and offset table are in section 6–7 of the [ELSA rolling-shutter and rate note](ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md). No Geant4 parameters or simulation outputs changed.

### MIMOSA26 telescope spacing sensitivity (16 December 2026)
- Added an analytic calculator for the readout-only uncertainty in the upstream/downstream slope difference with three equally spaced planes per arm, varying adjacent-plane spacing 20–150 mm while holding the current assumed 50 mm sample gap fixed.
- At the 3.24 μm literature-grounded MIMOSA26 point-resolution reference, the readout-only \(\sigma_{\Delta\theta}\) term falls from 0.162 mrad at 20 mm spacing to 0.0216 mrad at 150 mm; current 25 mm geometry gives 0.1296 mrad.
- This is not a spacing recommendation: it excludes multiple scattering in telescope silicon/Kapton/support material, alignment, pointing covariance and DAQ, and the published 20–150 mm is generic EUDET-type mechanical range, not confirmed ANEMONE geometry.
- Added analysis/calculate_mimosa26_spacing_sensitivity.py, six regression tests and a focused GitHub Actions workflow. No Geant4 transport was changed.

### ELSA DAQ confirmation checklist (16 December 2026)
- Added `docs/ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md` to turn the remaining facility unknowns into exact operator questions, commissioning-data requirements, separate rate definitions and decision rules.
- The central acceptance quantity is the measured **analysis-usable unique complete-six-plane track rate** after trigger association and the fixed 16 × 8 mm² incoming-intercept selection—not beam extraction rate or raw TLU trigger rate.
- Checklist explicitly asks ELSA to confirm AIDA vs EUDET TLU mode, software/firmware/event builder, time-reference synchronization, double-frame association, spill-sustained rate, loss counters and raw data needed for offline validation. All remain unconfirmed until ELSA supplies the assigned BL4S configuration and commissioning evidence.

### ELSA rolling-shutter mode clarification (16 December 2026)
- Replaced the implicit frame-cadence/track-rate conflation with a mode-aware readout screen. The nominal 115.2 μs MIMOSA26 period is about 8,680.6 frames/s, not a universal trigger ceiling.
- Distinguished legacy EUDET-TLU/global-busy operation (published generic high-time-resolution track-rate reference about 4 kHz) from AIDA-TLU/trigger-ID operation (generic EUDAQ2 MIMOSA26 telescope example up to 115 kHz).
- Added ELSA-specific 2025 evidence: AIDA-TLU trigger-rate studies at 90 kHz and ANEMONE/time-reference/AIDA-TLU tests up to 100 kHz. Those are trigger/system tests, not measured clean six-plane BL4S track rates.
- Added a Poisson occupancy calculator, now covering both the 115.2 μs MIMOSA26 shutter period and the EUDAQ2 paper's 115.2–230.4 μs double-frame telescope busy-time range. At 100 kHz, the screen gives 11.52 trigger times per 115.2 μs and 23.04 per conservative 230.4 μs maximum window. These are occupancy bounds, not event-failure probabilities or measured usable-track rates; AIDA trigger IDs/time-reference association and actual shutter phase matter. Added regression coverage for both bounds. No Geant4 settings or simulation outputs changed. The executable is `GYROID_GEANT4_BENCHMARK_v2/analysis/calculate_elsa_readout_mode_sensitivity.py`; tests are in `GYROID_GEANT4_BENCHMARK_v2/tests/test_elsa_readout_mode_sensitivity.py`.

### Post-merge artifact verification (16 December 2026)
- On main commit `105e79334846fefce7d6330d2801423239328d64`, MIMOSA26 spacing/material-budget workflow [49731917952](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917952) passed and published artifact 16968536907; archive SHA-256 `62e6e8353a74968555fbdcc0be995d345d15f4383dd51c6d2ca9e1c1145714c4`, contained JSON SHA-256 `34109a738366bfcd553a0c4a3efb022bfb37aa6741cba3573aed7aa04e4d9983`.
- Material-pilot correction/resolution workflow [49731917944](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917944) passed and published artifact 16968024868; archive SHA-256 `1724d65cdfc38aa5d68cb8fd111f451bb5a32905911366fed7bab3c10698cbbb`.
- Stage-C workflow [49731917921](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49731917921) passed the strict pagination check and training-only replay; it is not independent classifier validation.

### Canonical ELSA readout-mode artifact (16 December 2026)
- Post-merge readout occupancy workflow [49735196077](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49735196077) passed seven tests and uploaded artifact 16969069849. Archive SHA-256: `75e80edc98750ec563d620463fbe6774a7bb195f3f94cd48d3421d60c5314396`; contained JSON SHA-256: `4d5f07a5490410d6595c4b49702b7541c6bde2f17ac482905f5299f4aefb178c`.
- The same main commit passed material-pilot workflow [49735196087](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49735196087) and Stage-C workflow [49735196045](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49735196045). Stage-C remains a training-only replay.

### Post-merge double-frame readout artifact verification (16 December 2026)
- Main commit `ae70b5411d99e155900ba066df8972a68f7a1228`; readout-mode workflow [49737433953](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49737433953) passed eight tests and published artifact 16971330757. Archive SHA-256 `b729b771a9bc87b1c233792fe1c780619ec15c49493c1a9e8800147470c564ae`; contained JSON SHA-256 `ae22818d119333e4e4774097d1882d6078bebbf2c13c7f2c2e0f34c63d76032c`.
- At 100 kHz, Poisson occupancy means 11.52 triggers in 115.2 μs and 23.04 in the 230.4 μs conservative maximum double-frame window. Those are occupancy bounds, not failure probabilities or usable-track-rate measurements.
- The same main commit passed material-pilot workflow [49737434028](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49737434028) and Stage-C workflow [49737434024](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49737434024); Stage-C remains training-only.
### ELSA commissioning-data auditor and repository cleanup (16 December 2026)

- Merged PR [#31](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/pull/31), adding analysis/audit_elsa_commissioning_data.py, eleven standard-library regression tests, a dedicated CI workflow, normalized CSV schema documentation, and root/v2 README updates.
- The audit requires normalized triggers.csv, time_reference.csv and tracks.csv tables. It checks duplicate/orphan IDs, missing references, ambiguous/unassociated/incomplete tracks, missing intercepts and the inclusive 16 × 8 mm² analysis window.
- Optional rates use the supplied wall-clock DAQ acquisition interval, including internal busy periods. The JSON report records input SHA-256 values and explicit method limitations. The utility does not parse raw DAQ formats or verify upstream synchronization.
- Main run [49750229443](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49750229443) passed all eleven tests and the synthetic CLI smoke test. Artifact 16975078977 is clearly labelled synthetic only; archive SHA-256 784132a1755b4350616dcd22804151a6bc3a3bcb4bd2bcec1dec0a7c3026f98c.
- The post-merge Stage-C workflow [49750229348](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49750229348) passed; its replay remains training-only, not independent validation.
- The checklist containment values were corrected to 97.53% full active area and 91.11% analysis-window geometric containment. These are ideal beam-aperture fractions, not tracking efficiency.

**Still open:** ELSA must supply the assigned TLU mode, firmware/software/event-builder details, time-reference synchronization, spill-level loss counters and measured analysis-usable track rate. No actual commissioning CSV export has yet been received or audited.
