# BL4S claim-to-evidence ledger

**Updated:** 13 December 2026  
**Purpose:** prevent stale, unsupported or overstated claims from entering the student proposal.

| Proposed claim | Evidence source | Permitted wording | Do not claim |
|---|---|---|---|
| Four finite gyroid STL meshes are valid closed boundary surfaces under the tested audit | `GYROID_GEANT4_BENCHMARK_v2/reports/ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md` | The submitted finite boundary meshes passed the stated integrity/topology checks | Their genera are volumetric Betti numbers or detector observables |
| Mean CAD path lengths are similar while chord counts differ | `GYROID_GEANT4_BENCHMARK_v2/reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md` | CAD straight-ray intersections show different path/chord distributions for the supplied meshes | The detector directly counts internal chords or measures genus |
| Hit-only spatial covariance maps have some association with CAD path moments | `GYROID_GEANT4_BENCHMARK_v2/reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md`; `postprocessing/compare_hit_only_axial_covariance.py` | Exploratory, geometry-dependent spatial associations were observed in archived simulated hits | Causality, independent-cell significance, robust topology sensing or a validated classifier |
| Stage-B four-class validation | `GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md`; `BENCHMARK_STATUS.md` | 10/12 overall; sheet-4 recall 1/3; predeclared per-class gate failed | Successful four-class validation or use of sealed final-test groups |
| Training-bank architecture/pitch effects | `GYROID_GEANT4_BENCHMARK_v2/reports/STAGEB_TRAINING_FACTOR_EFFECTS_AUDIT_2026-12-13.md`; validation review dated 2026-12-13 | Exploratory matched-reference central-68 width contrasts suggest a network/sheet specimen-response difference; pitch separation is weak in the current small simulation bank | Independent validation, physical confirmation, a prospectively preregistered result, or a pure causal architecture effect |
| CAD solid-fraction matching | `GYROID_GEANT4_BENCHMARK_v2/reports/CAD_SOLID_FRACTION_FACTOR_CONFOUND_AUDIT_2026-12-13.md` | The four CAD specimens have measured-in-CAD solid fractions of 0.499399, 0.499422, 0.503133 and 0.500190; the mean sheet fraction is 0.4508% higher than network | Calling the four designs exactly material-matched, treating idealized mass as a physical coupon measurement, or fitting an extra solid-fraction covariate to separate all saturated 2×2 effects |
| Defensible current specimen interpretation | CAD solid-fraction audit and provisional experiment protocol dated 2026-12-13 | Compare the detector response of these four specified finite designs and report material-volume differences as a known confound | Generalizing to all network/sheet gyroids or claiming that the observed contrast isolates topology |
| Fixed-budget CAD view selection | `GYROID_GEANT4_BENCHMARK_v2/reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md`; corrected fixed-total-exposure analysis | Among seven tested orientations and under the declared CAD screening objective, normal incidence received all allocated exposure | The earlier 38.6% unbudgeted score as an equal-exposure gain; normal incidence is proven physically optimal |
| Two-view acquisition | Corrected fixed-budget analysis | Additional views are a future hypothesis only if a new model/measurement objective justifies them | A demonstrated two-view detector-level improvement |
| Facility feasibility | `docs/BL4S_2027_FACILITY_COMPARISON.md` and official beam guide linked there | The published facility envelope makes ELSA and DESY plausible candidates; critical details remain to be confirmed | Unverified beam profile, rate, tracker details, holder, rotation or material approval as confirmed facts |
| GyroidMCS software | Package CI run 49075472411 and current package docs | The pre-alpha library has tested geometry/CAD, detector-hit analysis, repeatability and factorial-analysis utilities | A Geant4 engine inside the package, a physically validated detector classifier or proof of BL4S scientific success |

## Pre-submission checks

- [ ] Confirm every numerical result against the cited report and exact run.
- [ ] Verify the official BL4S form, current deadline, question wording and word limits.
- [ ] Confirm facility beam/telescope/rate/DAQ/sample-holder details.
- [ ] Obtain written approval for the exact sample material and all additives.
- [ ] Weigh and dimension all physical coupons.
- [ ] Keep CAD, simulation and physical measurement claims visibly separate.
- [ ] Preserve the sealed Stage-B final-test groups.
- [ ] Remove the withdrawn 38.6% two-view claim from every current-facing summary.
- [ ] Ensure the students can explain every method and limitation without relying on the software author.
