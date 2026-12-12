# BL4S claim-to-evidence ledger

**Updated:** 12 December 2026  
**Purpose:** prevent stale, unsupported or overstated claims from entering the student proposal.

| Proposed claim | Evidence source | Permitted wording | Do not claim |
|---|---|---|---|
| Four finite gyroid STL meshes are valid closed boundary surfaces under the tested audit | `reports/ACTUAL_GYROID_STL_BOUNDARY_TOPOLOGY_AUDIT_2026-12-11.md` | The submitted finite boundary meshes passed the stated integrity/topology checks | Their genera are volumetric Betti numbers or detector observables |
| Mean CAD path lengths are similar while chord counts differ | `reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md` | CAD straight-ray intersections show different path/chord distributions for the supplied meshes | The detector directly counts internal chords or measures genus |
| Hit-only spatial covariance maps have some association with CAD path moments | Same report; `postprocessing/compare_hit_only_axial_covariance.py` | Exploratory, geometry-dependent spatial associations were observed in archived simulated hits | Causality, independent-cell significance, robust topology sensing or a validated classifier |
| Stage-B four-class validation | `reports/STAGEB_FIT_VALIDATION_RESULTS_2026-12-03.md`; `BENCHMARK_STATUS.md` | 10/12 overall; sheet-4 recall 1/3; predeclared per-class gate failed | Successful four-class validation or use of sealed final-test groups |
| Fixed-budget CAD view selection | `reports/TWO_VIEW_OPTIMIZED_GYROID_MCS_RESEARCH_PLAN_2026-12-11.md`; workflow 48806835095 | Among seven tested orientations and under the declared CAD screening objective, normal incidence received all allocated exposure | The earlier 38.6% unbudgeted score as an equal-exposure gain; normal incidence is proven physically optimal |
| Two-view acquisition | Corrected fixed-budget analysis | Additional views are a future hypothesis only if a new model/measurement objective justifies them | A demonstrated two-view detector-level improvement |
| Facility feasibility | `BL4S_FACILITY_FEASIBILITY_AUDIT.md` and official beam guide linked there | The nominal envelope appears geometrically compatible; critical details remain to be confirmed | Unverified beam profile, rate, tracker details, holder, rotation or material approval as confirmed facts |
| Sample material matching | CAD solid-fraction table and planned physical measurements | The CAD designs are nominally material-matched, with known fraction differences | Physical mass/areal-density matching before weighing and measuring actual coupons |
| GyroidMCS software | package CI run 48821442103 and current package docs | The library has tested geometry/CAD and hit-only analysis utilities | A Geant4 engine, physical detector classifier or proof of BL4S scientific success |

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
