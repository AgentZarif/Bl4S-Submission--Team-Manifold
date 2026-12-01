# Homogeneous-slab result review — corrected event accounting and bootstrap

## Scope

This note audits the four files in the uploaded v1 Geant4 output archive: Option 3 target/empty and Option 4 target/empty. It is a review of the **homogeneous 16 × 16 × 8 mm PLA-equivalent slab only**. It does not report gyroid Geant4 transport.

## Data-integrity and accounting

The original v1 analysis inferred its generated-event count from the number of event IDs present in a hit CSV. That excluded any primary that generated no recorded tracker hit. The event IDs in these files are zero-based and sequential, but the definitive denominator is the requested run count: 10,000 per sample.

| EM option | Sample | Requested primaries | Event IDs with at least one hit | Zero-hit events | Complete six-plane tracks | Complete tracks / requested |
|---|---|---:|---:|---:|---:|---:|
| 3 | Target | 10,000 | 9,998 | 2 | 9,975 | 99.75% |
| 3 | Empty | 10,000 | 10,000 | 0 | 9,982 | 99.82% |
| 4 | Target | 10,000 | 10,000 | 0 | 9,971 | 99.71% |
| 4 | Empty | 10,000 | 9,999 | 1 | 9,968 | 99.68% |

The row-level audit found no duplicate event/plane rows and no out-of-range plane identifiers. The 16 × 16 mm incident-track footprint cut retained roughly 79.7–79.9% of complete six-plane tracks in all four samples.

## Robust central scattering widths

| EM option | Axis | Target central-68% half-width (mrad) | Empty central-68% half-width (mrad) | Descriptive quadrature-subtracted width (mrad) |
|---|---|---:|---:|---:|
| 3 | x | 0.7858 | 0.1975 | 0.7606 |
| 3 | y | 0.8061 | 0.1968 | 0.7817 |
| 4 | x | 0.8098 | 0.1982 | 0.7851 |
| 4 | y | 0.8002 | 0.1948 | 0.7761 |

The provisional Highland projected-width reference is 0.7454 mrad, using 2.5 GeV/c, 8 mm of material, and an assumed radiation length of 315.4 mm. The descriptive target-minus-empty estimates are about 2.0–5.3% above this reference. Option 3 and Option 4 central estimates differ by about 3.2% in x and 0.7% in y.

**Important qualification:** subtracting central-quantile widths in quadrature is not an exact deconvolution for non-Gaussian distributions. Treat this as a robust descriptive comparison, not a definitive Highland validation. The previous slab artifact did not record Geant4's actual `GetRadlen()` or its runtime banner. V2 records the runtime material metadata so this comparison can be redone with the material model actually initialized by Geant4.

## Bootstrap intervals

The included JSON files use 1,000 independent percentile-bootstrap resamples of accepted complete target and empty tracks. For the descriptive quadrature-subtracted estimates:

| EM option | Axis | Point estimate (mrad) | 95% bootstrap interval (mrad) |
|---|---|---:|---:|
| 3 | x | 0.7606 | [0.7434, 0.7779] |
| 3 | y | 0.7817 | [0.7603, 0.7988] |
| 4 | x | 0.7851 | [0.7678, 0.8039] |
| 4 | y | 0.7761 | [0.7518, 0.7958] |

These are statistical intervals conditional on the simulated samples and analysis. They do not include systematics from beam phase space, detector model, plane material, alignment, physics-list settings, PLA composition or density.

## Tail behaviour

The RMS is much larger than the central width because the sample contains large-angle events. Target radial tail summaries:

| EM option | q95 (mrad) | q99 (mrad) | q99.5 (mrad) | Fraction above 4 mrad |
|---|---:|---:|---:|---:|
| 3 | 2.318 | 4.089 | 5.755 | 1.03% |
| 4 | 2.371 | 4.854 | 8.377 | 1.46% |

The 99.5th-percentile estimates have broad bootstrap intervals; they are not yet stable tail calibrations. A difference between EM options in the far tail is a reason for a controlled sensitivity study, not proof that one configuration is correct and the other wrong. The next benchmark should vary production cuts and step controls, increase independent event counts, and compare target/empty tails with the same reconstruction.

## Status

- **Raw hit-file structure / reconstruction:** pass for these supplied files.
- **Generated-event denominator:** corrected to explicit requested count.
- **Central slab width:** encouraging provisional consistency check, not conclusive validation.
- **Extreme-tail stability:** open.
- **Runtime Geant4 PLA radiation length:** unavailable from v1 output; v2 is set to record it.
- **Geant4 gyroid transport:** not yet run.
- **DESY tracker/beam configuration:** not validated against the provisional model.
