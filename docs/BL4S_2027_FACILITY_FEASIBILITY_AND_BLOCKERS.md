# BL4S 2027 facility feasibility and hard blockers

**Last checked:** 12 December 2026  
**Status:** planning/eligibility audit, not a student proposal and not a facility approval.

This document is a technical decision log. It must not be copied into the
student-authored proposal as ready-made text. The team must understand the
experiment and write its own submission.

## 1. Current concept and evidence boundary

The working concept is to compare the hit-derived transverse response of
printed network and sheet TPMS coupons using a multi-plane tracker. The
GyroidMCS library has two distinct evidence paths:

- **CAD path screening:** finite STL topology, straight-ray intersections,
  material-path/chord statistics and geometry comparisons.
- **Hit-only detector analysis:** six-plane straight-line reconstruction,
  target-minus-empty covariance maps, run pairing and seed-level uncertainty.

Neither path currently simulates multiple Coulomb scattering in a real
facility detector. A CAD path length is not a measured chord count, genus,
scattering angle or material classifier. Do not write those as if the
detector observes them directly.

The four-class independent Stage-B check failed (10/12 overall; sheet-4
recall 1/3). The sealed final-test seed groups remain untouched, and Stage-C
fresh validation has not been run. The present evidence therefore does not
support a four-class classifier claim. The team must choose a simpler,
defensible observable or strengthen the independent validation before making
a discrimination claim.

## 2. Facility assignment means the beamline cannot be assumed

For the 2027 competition, the organizers allocate selected teams to one of
the available facilities; teams do not choose a site as part of the initial
proposal. The technical design must therefore be parameterized and must not
assume that every selected team receives the same beam energy, detector or
readout.

| Facility candidate | Published information located in the guide review | Consequence for the current design | Open blocker |
|---|---|---|---|
| ELSA, Bonn | Electron beam range reported as 0.8–3.2 GeV. The described ANEMONE telescope has six planes; the guide describes a 115 μs rolling-shutter readout. | The existing 3.2 GeV setting is at the upper end of this ELSA range, not a facility-independent value. The six-plane reconstruction is structurally relevant, but the idealized plane positions/resolutions in the code are not confirmed detector constants. | Confirm beam momentum spread/profile, trigger and usable event rate, detector active area/resolution/efficiency, rolling-shutter implications and sample station geometry. |
| CERN CLEAR | The facility page reports a beam momentum range of approximately 60–220 MeV/c. | This is not interchangeable with the 3.2 GeV electron setup. Re-run all transport predictions at the actual assigned momentum/species and detector configuration. | Confirm whether the relevant BL4S configuration has the required tracker planes and readout, and obtain the beam and sample-station parameters. |
| DESY | A facility-specific technical guide and complete parameter set have not yet been recovered in this work log. | No numerical compatibility claim can be made. Keep the experiment configuration generic until the correct guide is obtained. | Obtain the current DESY BL4S beamline guide and confirm beam species/energy, detector and sample constraints. |

The ELSA and CLEAR rows are candidate facility descriptions, not confirmation
that the team will be assigned there or that the proposed sample is accepted.

## 3. Eligibility and team blockers

- The 2027 team rules reviewed require at least five student members. The
  team roster and each member's eligibility must be checked before submission.
- The guide reviewed states that students under 16 on submission day need to
  participate anonymously or have parental consent for the relevant data
  processing.
- The facility visit rule reviewed requires a travelling student to have
  reached 16 by the September 2027 visit; the rule was stated as strict.
- Any team member who will still be under 16 during the September 2027 visit
  cannot travel under the age requirement reviewed. Do not place individual
  dates of birth in this public repository. An affected student should ask
  the organizers to confirm whether non-travelling team participation is
  allowed and what parental-consent requirements apply.

This is a hard logistics/eligibility issue, not something that can be fixed by
changing the scientific proposal. Do not misstate age or bypass consent
requirements.

## 4. Physical sample and detector feasibility blockers

The repository currently has a provisional PLA repeat-unit/density assumption
from earlier planning, but no final filament datasheet, independently checked
composition, weighed coupon mass, measured dimensions, holder design or
written facility safety approval. Do not present the provisional density or
repeat-unit model as a verified sample property.

Before claiming feasibility, obtain written answers to these questions:

1. **Beam:** What particle species and momentum/energy, momentum spread,
   transverse profile, divergence, intensity and stable operating modes will
   the team actually receive?
2. **Tracker:** What are the plane z positions, active areas, spatial
   resolutions, efficiencies, dead regions, trigger logic and data format?
   What is the maximum sustainable trigger/event rate with the relevant
   rolling-shutter/readout configuration?
3. **Sample station:** What are the permitted sample dimensions, mass,
   materials, holder/mounting geometry, positioning tolerances and safety
   review requirements?
4. **Run design:** Can target and empty-reference runs be alternated under
   the same beam/detector configuration? What exposure or live-time metadata
   will be recorded? How much beam time is realistically available?
5. **Data:** Which hit fields, timestamps, trigger identifiers and detector
   quality flags will be supplied? Can calibration and background data be
   taken?

Until these are answered, the simulation cannot honestly claim detector
acceptance or facility-level feasibility.

## 5. Model and analysis gates

The existing QALC/GyroidMCS package is a software research tool, not a
facility detector simulation. Before any physical discrimination claim:

- replace idealized tracker geometry and resolution with facility values;
- model the correct beam species, energy/momentum spread and transverse phase
  space;
- add the material transport physics required for the proposed observable;
- include detector resolution, alignment, efficiency, dead areas and
  readout/trigger acceptance using calibration inputs, not guessed constants;
- preserve target/empty run pairing and independent seed groups;
- freeze one primary metric and its sign/units before inspecting labels;
- validate on new independent seed groups and retain the sealed final set;
- report failure cases and uncertainty, not only the best geometry or
  classifier score.

The current hit reconstruction uses ordinary least squares and has no robust
outlier rejection. The detector nuisance-model specification lists the
required future models and acceptance tests. These corrections must not be
invented without calibration inputs.

## 6. Student-authored submission boundary

The official competition guidance says the students must create their own
proposal. Therefore, repository documents generated during planning—including
the 961-word draft and master technical narrative—are internal review aids,
not submission-ready text. Students should write the final proposal in their
own words after they understand the design. External help can check physics,
math, feasibility, word count and clarity, but must not substitute for the
team's authorship.

The team must separately prepare the required short summary, video and any
outreach material, and confirm the exact portal requirements and deadline
before submission.

## 7. Decision gates and current disposition

| Gate | Current state | Required evidence to close |
|---|---|---|
| Team roster (minimum 5) | Unknown | Confirm roster and eligibility |
| Travel eligibility | Under-16 travellers are blocked under the guide reviewed; individual ages are not stored here | Written organizer confirmation for any non-travelling participation |
| Assigned facility | Unknown until organizers allocate | Official allocation |
| Beam parameter set | Incomplete | Facility beam specification |
| Tracker/readout model | Incomplete | Plane, resolution, efficiency, rate and data-format values |
| Physical coupon | Not finalized | Measured geometry/mass/material record and facility approval |
| Detector simulation | Not facility-matched | Validated transport + detector response model |
| Four-class classification | Not supported by Stage-B | New independent validation; do not reuse sealed test data |
| Student-authored proposal | Not complete | Team-written content and portal review |

**Current decision:** continue the library and facility-independent CAD/hit
analysis, but do not claim the proposed experiment is facility-ready. First
resolve the participation/visit-age question and obtain the assigned-site
technical data. If the team proceeds, keep the proposal centered on one
observable that can actually be measured with the assigned detector.
