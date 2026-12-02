# ELSA telescope active-area and gyroid map-window pilot

**Date:** 2 December 2026  
**Input campaign:** Stage-A 2.5 GeV/c, uniform-disk PLA simulation, seeds 202612101–202612103  
**Reproducible script:** evaluate_stageA_rectangular_windows.py  
**Status:** retrospective crop study only; not an ELSA beam simulation or facility feasibility approval

## Executive result

The ELSA 2027 ANEMONE telescope has a six-plane Mimosa26 tracking telescope with a 2 × 1 cm² active area, or 20 × 10 mm². It has a few-micrometre tracking resolution and 115 μs rolling-shutter readout. The Stage-A 16 × 16 mm gyroid coupon therefore cannot simply use the original 14 × 14 mm square analysis window in an ELSA setup: that window exceeds the telescope's 10 mm vertical active dimension.

I reprocessed the raw Stage-A hit files using several centred rectangular windows and the same seven detector-only spatial-map metrics with a 1 mm grid. The largest rectangle that stays within both the 16 × 16 mm sample width and the 20 × 10 mm ELSA telescope active area is 16 × 8 mm² (x = ±8 mm, y = ±4 mm). It leaves 2 mm horizontal and 1 mm vertical margins to the active-area edge.

For that 16 × 8 mm crop:
- all 12 seed-held-out map assignments were correct (network-4, network-8, sheet-4, sheet-8 × three seeds);
- both target-minus-empty and target-only template diagnostics gave 12/12;
- each target run supplied about 4,013–4,172 tracks in the crop;
- median occupancy was 31–32.5 tracks per 1 mm cell, and 113–120 of 128 cells had at least 25 tracks.

This is an encouraging fit of the analysis window to the ELSA telescope **active area**. It is not evidence that the ELSA beam profile, momentum, energy spread, rate, or detector response will reproduce the result. It is only three Stage-A seeds; the crop sizes are post-hoc windows and the 16 × 8 result must be tested on new seeds.

## 1. Facility constraints and realistic beam scenario

The official BL4S 2027 Beams & Detectors guide lists ELSA's ANEMONE telescope as six Mimosa26 planes, 18.4 μm pixel pitch, few-micrometre tracking resolution, 115 μs rolling shutter and 2 × 1 cm² active area. Its beam table gives adjustable transverse widths (σx = 1.3–9.0 mm and σz = 1.0–6.0 mm) and divergences, and says the beam parameters are independently adjustable. The separate ELSA feasibility prompt lists the secondary-user energy as 2.9 or 3.2 GeV, depending on the primary experiment, with beam rate limited to 100 kHz for this mode. Exclusive-user energy is adjustable between 0.8 and 3.2 GeV, but an energy change takes approximately 1–3 hours.

Sources:
- BL4S 2027 Beams & Detectors, ELSA properties: https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf (ELSA beam table and ANEMONE telescope, pp. 12–13)
- ELSA 2027 feasibility prompt: https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf

**Important energy mismatch:** Stage A used 2.5 GeV/c, which is not the normal preferred secondary-user energy at ELSA. The ELSA proposal scenario should be simulated at 2.9 and 3.2 GeV/c, and the final beam mode must be confirmed with the facility. The present window-crop analysis does not test this energy change.

**Important beam-profile mismatch:** Stage A used a uniform 10 mm-radius disk and independent 1 mrad x/y divergence. The official ELSA documentation gives adjustable widths and divergences but does not guarantee that exact uniform-disk phase space. The profile and width must be specified with the ELSA beam experts. A candidate Gaussian beam scenario (e.g. σx = 4 mm, σy = 2 mm) is within the tabulated width ranges, but is only a simulation scenario until confirmed.

## 2. Rectangular crop results

All windows below use 1 mm bins and the same leave-one-seed-group-out template diagnostic as the Stage-A report. The four target classes are predicted from spatial maps derived only from six tracker x/y hit coordinates. Neither Geant4 truth variables nor target_path_mm enters the maps.

| Centred analysis window | Map cells | Target-minus-empty | Target-only | Interpretation |
|---|---:|---:|---:|---|
| 16 × 8 mm² | 16 × 8 | 12/12 (100%) | 12/12 (100%) | Largest crop inside sample width and ELSA active area |
| 10 × 8 mm² | 10 × 8 | 10/12 (83.3%) | 10/12 (83.3%) | Reduced horizontal coverage; sheet-4 weakest |
| 8 × 8 mm² | 8 × 8 | 9/12 (75.0%) | 9/12 (75.0%) | Smaller square crop |
| 6 × 6 mm² | 6 × 6 | 9/12 (75.0%) | 9/12 (75.0%) | Narrow central crop |
| 16 × 6 mm² | 16 × 6 | 10/12 (83.3%) | 11/12 (91.7%) | Full sample width, narrower vertical band |
| 16 × 4 mm² | 16 × 4 | 12/12 (100%) | 11/12 (91.7%) | Very narrow vertical stripe; high pilot score but less information area |

The 16 × 8 mm² target-minus-empty confusion matrix was diagonal:

| Actual / predicted | Network 4 | Network 8 | Sheet 4 | Sheet 8 |
|---|---:|---:|---:|---:|
| Network 4 | 3 | 0 | 0 | 0 |
| Network 8 | 0 | 3 | 0 | 0 |
| Sheet 4 | 0 | 0 | 3 | 0 |
| Sheet 8 | 0 | 0 | 0 | 3 |

For the 16 × 8 window, track occupancy in the target maps was:
- Network-4: 4,013–4,095 tracks across the three seeds.
- Network-8: 4,074–4,126.
- Sheet-4: 4,049–4,123.
- Sheet-8: 4,051–4,172.
- Per-run median occupancy per cell: 31–32.5.
- Cells with at least 25 tracks: 113–120 of 128.

The 10 × 8 crop retained 2,489–2,595 tracks per target run and still had around 31–33 tracks median per cell; however, the sheet-4 class was only correctly assigned in one of three folds by the target-minus-empty diagnostic. This shows why active-area coverage and window choice matter, not merely the average tracks per cell.

## 3. What the result establishes—and what it does not

### Supported
- A 16 × 8 mm² spatial analysis window fits inside the stated 20 × 10 mm² ANEMONE active area and inside the 16 mm target width.
- The Stage-A detector-only spatial-map template signal survives this rectangular crop in all 12 exploratory held-out maps.
- A 1 mm grid has adequate occupancy under the Stage-A simulated beam for this rectangular window.

### Not established
- ELSA beam-profile compatibility or beam uniformity over the full 16 × 8 mm² crop.
- Scattering performance at 2.9 or 3.2 GeV.
- Performance with actual ELSA ANEMONE plane materials, positions, efficiencies, alignment and readout response.
- Generalization to independent seeds beyond the three Stage-A seeds.
- Physical print tolerance, areal density or sample-material approval.
- That ELSA is the selected beamline.

A 12/12 result from 12 maps and three seeds must not be presented as a validated 100% classifier. The rectangular crop sizes were examined after the Stage-A campaign; 16 × 8 mm² is a candidate for Stage-B, not a preregistered optimum.

## 4. Next ELSA-specific simulation gate

Before choosing ELSA as the intended facility, create an ELSA scenario in Geant4 with:
1. 2.9 and 3.2 GeV/c electron momentum settings.
2. An elliptical or Gaussian transverse profile constrained by a facility-confirmed σx/σy; include a plausible alternate wider/narrower profile.
3. Divergence parameters within the confirmed ELSA operating range.
4. A 20 × 10 mm² six-plane active area and the actual telescope plane positions/material budget once provided.
5. Hit resolution and plane-alignment assumptions tied to the ANEMONE documentation and confirmed values.
6. The fixed 16 × 8 mm² sample-coordinate analysis window, with track-quality and edge-efficiency cuts.
7. New independent seed groups, not reused Stage-A seeds.
8. A 1 mm map-template protocol frozen on the training/validation subset and tested on untouched seeds.

Do not start the final Stage-B test bank until beam phase space, tracker material budget and sample material have been discussed with ELSA/BL4S.

## Decision

**ELSA is geometrically plausible but not yet demonstrated.** The 16 × 8 mm² crop solves the first-order telescope active-area fit and yields a promising Stage-A pilot map result. The decisive unknowns are whether ELSA can provide the required horizontal/vertical beam profile and whether the classifier survives 2.9/3.2 GeV and a realistic Gaussian beam model.
