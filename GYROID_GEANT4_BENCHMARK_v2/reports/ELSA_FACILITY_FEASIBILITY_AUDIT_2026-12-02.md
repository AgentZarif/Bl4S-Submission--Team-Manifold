# ELSA/Bonn facility-feasibility audit — gyroid multiple-scattering experiment

**Date:** 2 December 2026  
**Status:** conditional candidate; several critical details require written operator confirmation.

## 1. Official ELSA 2027 facts

The BL4S 2027 ELSA feasibility prompt gives:

| Parameter | Official prompt | Consequence for this experiment |
|---|---|---|
| Beam type | Pure, monochromatic electron beam | Compatible with the electron MCS method |
| Momentum | 0.8–3.2 GeV; favorable secondary-user settings 2.9 or 3.2 GeV depending on primary experiment | Run both settings separately in simulation; final choice depends on facility availability |
| Extraction rate | Variable 1 Hz–625 MHz; recommendation to avoid very high rates and limit beam to 100 kHz | 100 kHz is a beamline recommendation, not a validated ANEMONE track-reconstruction rate |
| Spill structure | 3–60 s spills with 2 s pause | Include spill structure in beam-time/DAQ plan |
| Energy spread | Up to below 0.8% at 3.2 GeV | Add to nuisance simulation once operator values are confirmed |
| Beam cross-section | Highly adjustable; native sub-centimeter to millimeter range | A centred Gaussian test profile is a plausible candidate, but exact profile must be agreed |
| Sample type | Fixed-target experiments only | The gyroid coupon is a fixed target |
| Safety | Radioactive and/or flammable targets strongly discouraged; access subject to operational/safety rules | Exact filament/SDS must receive written safety review before assuming PLA is accepted |
| Facility footprint | All detectors must fit dedicated footprint | Confirm sample holder, telescope clearance and translation hardware |

Official source: https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf

The Beams & Detectors guide lists the ELSA ANEMONE telescope as six Mimosa26 planes, 18.4 μm pitch, few-μm tracking resolution, 115 μs rolling-shutter readout, and 2 × 1 cm² active area (20 × 10 mm²):
https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf

## 2. Geometric compatibility

The four current coupon STLs are 16 × 16 × 16 mm³. The ANEMONE active area is 20 × 10 mm². A centred 16 × 8 mm² analysis region (x = ±8 mm, y = ±4 mm) fits inside:
- 2 mm horizontal margin to the 20 mm sensor edge;
- 1 mm vertical margin to the 10 mm sensor edge;
- 0 mm additional horizontal margin to the 16 mm target edge (the analysis window exactly spans the target's x width);
- 4 mm margin vertically to the 16 mm target edge (the analysis window uses the central half of the sample height).

A retrospective crop of Stage-A data (2.5 GeV/c uniform-disk beam) gave 12/12 exploratory held-out maps at this window, compared with 9/12 for an 8 × 8 mm² square. That is only active-area cropping of old data; it is not ELSA beam validation.

See [ELSA active-area/window report](./ELSA_ACTIVE_AREA_AND_SAMPLE_WINDOW_PILOT_2026-12-02.md) and [rectangular-window evaluator](./evaluate_stageA_rectangular_windows.py).

## 3. Current Geant4 ELSA scenario — provisional only

A separate ELSA Gaussian-beam mode has been added; the default DESY-like uniform disk remains unchanged.

| Input | Provisional ELSA scenario |
|---|---:|
| Electron momentum | 2.9 or 3.2 GeV/c, separate runs |
| Transverse source profile | Independent Gaussian x/y |
| σx | 4.0 mm |
| σy | 2.0 mm |
| Angular divergence x | 0.5 mrad RMS |
| Angular divergence y | 0.2 mrad RMS |
| Tracker active area | 20 × 10 mm² |
| Plane positions | −75, −50, −25, +25, +50, +75 mm |
| Silicon plane thickness | 50 μm |
| Hit-coordinate smearing | 3 μm Gaussian |
| Map window | 16 × 8 mm², centred |
| Sample | Current 16 × 16 × 16 mm³ PLA-equivalent gyroids |

The Gaussian widths/divergences are selected as a plausible point within the published adjustable beam ranges. They are not confirmed ELSA settings. The six plane positions, 50 μm plane thickness and 3 μm Gaussian smearing are carried over as model assumptions; the published ELSA feasibility prompt does not specify the full plane-by-plane telescope material budget, z positions or full response model.

The active area and scenario metadata are now explicitly represented in the Geant4 C++ run configuration. The first ELSA pilot is being run in GitHub Actions at both energies with three independent seed groups per energy, four target geometries and an empty control per seed.

## 4. Rolling-shutter / track-rate risk

ANEMONE is documented with a 115 μs rolling shutter. The prompt separately recommends not exceeding 100 kHz beam rate, but does not claim this is the safe track-reconstruction rate for six Mimosa26 planes.

For a hypothetical Poisson stream, a 115 μs interval would contain on average μ = R × 115 μs arrivals:

| Rate | Mean arrivals/115 μs | P(≥2 arrivals in interval) |
|---:|---:|---:|
| 100 Hz | 0.0115 | 0.00656% |
| 1 kHz | 0.115 | 0.613% |
| 10 kHz | 1.15 | 31.9% |
| 100 kHz | 11.5 | 99.987% |

This does **not** predict Mimosa26 pile-up or true track efficiency. Rolling shutter may be row-based, and the actual TLU, trigger, timestamp and hit association can alter the relationship between beam arrivals and ambiguous tracks. It does show why the 100 kHz beamline ceiling cannot be assumed to be the usable six-plane tracking rate.

Required operator answers:
1. What exactly does 115 μs describe—full-frame readout time, row-integration interval, or frame spacing?
2. What rate has been demonstrated for clean six-plane tracks?
3. How do ANEMONE and the AIDA/EUDET TLU associate hits in time?
4. Can ELSA provide a controlled low-rate beam, e.g. 100 Hz or 1 kHz, while maintaining the desired profile?
5. What are the spill timing and trigger-rate constraints for this telescope?

See [rolling-shutter note](./ELSA_ANEMONE_RATE_AND_ROLLING_SHUTTER_FEASIBILITY_2026-12-02.md).

## 5. Material eligibility

The ELSA prompt strongly discourages flammable targets, rather than using the explicit non-combustible-only wording stated for CERN and DESY in the BL4S Example Experiments document. This does not mean PLA is approved. Before proposing the ELSA route:
- choose the exact filament manufacturer/product;
- obtain a current SDS and technical datasheet;
- disclose all additives, pigments, support residues, coatings, adhesives and cleaning materials;
- send the final printed coupon description to BL4S/ELSA for written safety approval.

If PLA is refused, use the ceramic fallback only after identifying a real DLP/sintering partner. The provisional Geant4 X0 comparison suggests 14.5689% macro solid fraction of the effective porous alumina wall model matches the 50%-solid PLA reference t/X0; this does not prove the exact thin 4 mm sheet walls are printable. See [sample-material review](./SAMPLE_MATERIAL_FIRE_SAFETY_AND_RADIATION_LENGTH_REVIEW_2026-12-02.md).

## 6. Required before ELSA can be called feasible

1. ~~Complete and inspect the 2.9/3.2 GeV pilot.~~ Completed in Actions runs 46876627264, 46876799636 and 46883876953; see [ELSA pilot results](./ELSA_GAUSSIAN_BEAM_PILOT_RESULTS_2026-12-02.md). Independent Stage-B validation is still required.
2. Confirm the actual ELSA beam profile and axis conventions; tune σx/σy/divergences to operator advice.
3. Obtain plane z positions, material budget, efficiency and detector response details.
4. Obtain the demonstrated ANEMONE/TLU track rate and rolling-shutter hit-association model.
5. Confirm sample holder, target positioning, translations, clearance and access footprint.
6. Obtain written sample-material approval for the exact printed PLA or selected ceramic.
7. Add energy spread and realistic beam-profile variations to the nuisance campaign.
8. Validate the 16 × 8 mm² map analysis with new independent seeds; do not rely on Stage-A crop accuracy alone.

## Decision

**ELSA is a plausible conditional facility, not yet a feasible confirmed setup.** The telescope active-area geometry can accommodate the 16 × 8 mm² candidate map region, and the beam momentum range can cover 2.9 and 3.2 GeV. The unresolved blockers are beam-profile confirmation, realistic telescope/DAQ modelling, rolling-shutter track rate, sample holder, and material safety approval.

## 7. Analytical prior for Gaussian map-cell occupancy

Before interpreting the ELSA pilot, the proposed beam/window combination has a strongly nonuniform *expected* cell occupancy. For independent Gaussian coordinates with sigma-x = 4 mm and sigma-y = 2 mm, the 16 × 8 mm² analysis rectangle (x = ±8 mm, y = ±4 mm) spans ±2 sigma on each axis. The ideal incident-beam fraction inside that rectangle is

P_window = erf(2/√2)² ≈ 0.9111

or about 91.1% of generated primaries, before tracker acceptance, target scattering, or reconstruction cuts.

With 1 mm square bins, the outer corner cell x ∈ [7,8] mm, y ∈ [3,4] mm has ideal probability

[Φ(2) − Φ(1.75)] × [Φ(2) − Φ(1.5)] ≈ 7.63 × 10⁻⁴

which corresponds to only about 7.6 incident primaries per 10,000 generated. The central cell x,y ∈ [−0.5,0.5] mm receives about 196 incident primaries per 10,000. Thus the nominal central-to-corner occupancy ratio is approximately 26:1. These are analytical expectations from the ideal input distribution, not measured run counts.

The current map evaluator requires at least five reconstructed tracks per cell to populate each cell's seven map observables. Because tracker losses and target scattering reduce the incident counts, the corner cells may fall below that threshold. The pilot report must therefore include per-cell occupancy and the number of finite cells per class/seed. Do not interpret a high classifier score as evidence that the full 128-cell window was used when some cells were masked. If edge occupancy is inadequate, increase event statistics or predeclare a smaller analysis window using training/validation data; do not select a new window after inspecting final-test performance.

## 8. Keep the two ELSA momenta as separate configurations

For the same material path and in the leading high-energy Highland scaling, the core RMS scattering angle is approximately proportional to 1/p. Therefore,

theta0(3.2 GeV/c) / theta0(2.9 GeV/c) ≈ 2.9 / 3.2 = 0.906,

and the corresponding core variance ratio is approximately 0.821. The 3.2 GeV/c setting is thus expected to have roughly 9.4% smaller core RMS scattering (about 17.9% smaller variance) than 2.9 GeV/c, before considering energy spread, detailed energy loss, non-Gaussian tails, and detector effects.

The two momentum settings must be reported separately. Do not pool their maps or use the higher-statistics energy to conceal weaker separation at the other setting. The exact simulation results, not this leading scaling estimate, determine whether either setting is useful.

## 9. Run-metadata completeness note

The three original ELSA pilot artifacts (runs 46876627264, 46876799636 and 46883876953) used a C++ version whose per-run `run_metadata.json` recorded geometry, seed, momentum and material but omitted the beam-profile name, Gaussian widths, divergences and tracker dimensions. The source was updated in commit `17f7f87af8239f17244199f9f6b965d9051dd178` to serialize those settings, plane positions/thickness and hit smearing. The first ELSA rerun using the updated metadata writer is [run 46903378452](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46903378452); its artifact must be inspected to confirm the emitted JSON fields before Stage-B is launched. The Stage-B workflow independently checks every run-metadata file against the frozen beam/detector configuration and records per-file checksums plus an analysis-protocol hash.

## 10. Completed ELSA Gaussian-beam pilot (2 December 2026)

The first ELSA-style simulation pilot is now complete. Three successful Actions campaigns used the same three seed groups at each energy, four gyroid target geometries plus a matched empty control, and 10,000 primaries per run. The merged-main campaign used 300,000 primaries total.

On the preselected 16 × 8 mm² window with 1 mm bins:
- 2.9 GeV/c: 10/12 held-out-seed class assignments correct; sheet-4 mm recall 1/3.
- 3.2 GeV/c: 12/12 assignments correct; all four classes recalled 3/3, but sheet-4 mm top-versus-runner-up margins were only 0.0206, 0.0354 and 0.0506.

Independent reconstruction from the raw tracker CSVs found 125–128 of 128 cells with at least five tracks for each target/seed map, with at least 125 paired-valid cells after empty-control masking. The pilot used only three seed groups per energy, so these results remain exploratory. They do not demonstrate real telescope performance.

The Actions logs explicitly record the configured ELSA Gaussian beam (σx=4.0 mm, σy=2.0 mm; divergences0.5/0.2mrad RMS), active tracker20×10mm², and the separate beam momenta. The per-run metadata still omits these settings, and the JSON analysis purpose field retains a stale Stage-A label; both provenance issues are documented in the pilot results report. The exact PLA filament is still unapproved.

**Facility decision remains conditional:** the completed Geant4 pilot removes the simulation-completion blocker but not the operator/readout, beam-profile, holder, detector-response and sample-safety blockers. ELSA must not be described as confirmed feasible until these are resolved.
