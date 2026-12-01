# BL4S 2027 facility-feasibility audit — gyroid MCS experiment

**Date:** 1 December 2026  
**Purpose:** separate official 2027 facility information from the simulation assumptions and identify what must be confirmed with the DESY beamline before the proposal makes feasibility claims.

## 1. Beam and telescope fit

| Item | Current information | Status for this proposal |
|---|---|---|
| DESY beam momentum | 1–6 GeV/c electrons/positrons in the BL4S 2027 beam options guide | Official guide; 2.5 GeV/c is within range |
| DESY telescope | Six-plane telescope is listed; nominal active area about 2 × 2 cm² and few-μm tracking resolution | Official guide-level information; exact plane materials, positions, spacing and readout details still need confirmation |
| Beam focal spot | Nominal round 2 cm diameter in the 2027 beam information | Use as a nominal envelope, not as a measured sample-plane phase-space model |
| Sample | Current STL coupons are 16 × 16 × 16 mm³ | Physically fit inside a nominal 20 × 20 mm telescope envelope, with 2 mm nominal edge margin |
| Analysis region | 14 × 14 mm² square, centred on the coupon | Its corners are at radius 9.90 mm, just inside a nominal 10 mm beam radius; this avoids treating the square corners outside a circular beam as uniformly illuminated |

Official facility reference: https://beamlineforschools.cern/wp-content/uploads/2026/10/Beams_Detectors__BL4S_2027.pdf

**Interpretation:** a 16 mm square sample is geometrically compatible with a nominal 20 mm active-area envelope. However, a 20 mm circular beam does not uniformly illuminate the corners of a 16 × 16 mm square. The final map/classification analysis should therefore retain the fixed 14 × 14 mm² window (|x|, |y| ≤ 7 mm), not the earlier ±8 mm square.

## 2. Simulation-only assumptions — not facility specifications

The current Geant4 setup uses:

- 2.5 GeV/c electron momentum;
- uniform 10 mm-radius disk at the source plane;
- independent 1 mrad RMS x/y beam divergence;
- six 20 × 20 mm² tracker planes at z = −75, −50, −25, +25, +50, +75 mm;
- 50 μm silicon plane thickness;
- 3 μm Gaussian hit smearing;
- PLA C3H4O2 repeat-unit model at 1.24 g/cm³.

The official guide does not establish all of these numerical details for the actual 2027 DESY telescope. They must remain *simulation assumptions* until confirmed by the facility. In particular, do not write the 1 mrad divergence or 3 μm Gaussian response as if they are measured DESY specifications.

## 3. Sample material and areal-density control

The 16 mm cube STL library has CAD solid fractions:

| Geometry | CAD solid fraction | CAD solid volume |
|---|---:|---:|
| Network 4 mm | 49.940% | 2,045.53 mm³ |
| Network 8 mm | 49.942% | 2,045.63 mm³ |
| Sheet 4 mm | 50.313% | 2,060.83 mm³ |
| Sheet 8 mm | 50.019% | 2,048.78 mm³ |

The nominal reference is a 16 × 16 × 8 mm homogeneous PLA slab. The four gyroid CAD volumes are close to, but not exactly, that reference; sheet-4 mm is the largest at 50.31% solid volume.

For the actual printed coupons:
1. use the same filament batch and print settings where possible;
2. record filament manufacturer, exact product, nominal composition and datasheet density;
3. weigh every coupon and record external dimensions;
4. derive measured bulk/solid-density and areal-density estimates, with uncertainty;
5. compare actual areal density between coupon classes before interpreting a scattering difference as architecture-dependent.

Do not claim “mass-matched” or “equal material budget” for the physical samples until these measurements are available. At proposal stage, use “nominally material-matched CAD designs” and explain the planned measurement.

## 4. Event-count and ideal beam-time arithmetic

The 14 × 14 mm analysis square retained roughly 59.7–65.3% of generated events in the four single-seed Option 4 smoke samples (about 597–653 accepted tracks per 1,000 primaries). This is a simulation estimate under the provisional beam and tracker model, not a measured facility efficiency.

A 0.5 mm grid over 14 × 14 mm has 28 × 28 = 784 cells.

| Desired mean coverage | Accepted tracks per coupon | Incident primaries per coupon at 59.7–65.3% acceptance |
|---|---:|---:|
| 50 tracks/cell | 39,200 | approximately 60,000–66,000 |
| 100 tracks/cell | 78,400 | approximately 120,000–132,000 |

These are rough coverage calculations, not a formal power analysis. Beam nonuniformity, trigger losses, detector inefficiency, cell occupancy variations and the variance of the robust map estimators can increase the required event count. The Stage-A simulation is designed to estimate the real map variance before a final data budget is chosen.

For illustration only, if a future confirmed usable track rate were 1.2 kHz, 300,000–330,000 incident primaries (four target classes plus one empty reference at the 50-track/cell level) would take about 4.2–4.6 minutes of ideal beam-on time. At 5 kHz, the corresponding ideal time would be about 1.0–1.1 minutes. **These are not beam-time promises:** the actual usable trigger rate, DAQ dead time, spills/duty cycle, setup changes and alignment overhead are not confirmed here.

The proposal should request a realistic buffer for:
- beam setup and alignment;
- empty-reference run;
- four coupon insertions;
- repeated or control measurements;
- data-quality checks;
- any contingency for reduced accepted rate.

## 5. Rotation and holder feasibility

The primary research question should remain a **single-view finite-template classification** experiment. It does not require a sample rotation stage if the detector-only spatial maps prove informative.

A sparse-angle fallback (for example four sample orientations) must not be inserted into the final plan until DESY confirms:
- whether a sample holder/rotation stage is available;
- the usable sample envelope and mass;
- angular readback and repeatability;
- ability to return to a common translation/alignment reference;
- clearance from telescope planes and other beamline hardware;
- whether rotation can occur without violating vacuum, safety or mechanical constraints.

The existence of rotation stages in prior MCS tomography literature does not mean a rotation mount is automatically available at the BL4S station.

## 6. Questions for the facility before final submission

1. What is the usable beam spot profile and divergence at the proposed sample plane at 2.5 GeV/c?
2. What is the actual six-plane telescope active area, plane material/thickness, plane z positions, spatial resolution and readout/trigger configuration for the 2027 DESY setup?
3. What is the stable usable trigger/track rate for six-plane tracking, and what dead time/readout limits apply?
4. Can a 16 × 16 × 16 mm³ printed polymer coupon be mounted at the sample position with the required alignment and safe clearance?
5. What sample holder and translation/alignment stages are supplied?
6. Is a rotation stage available if sparse-angle follow-up becomes necessary?
7. Are there restrictions on PLA/polymer samples, mass, outgassing, fire safety or other material approvals?

## 7. Current feasibility judgment

**Positive:** the momentum range and nominal telescope/beam envelope are compatible with the proposed coupon size. The 14 mm analysis window is a conservative way to avoid relying on unilluminated square corners.

**Not yet demonstrated:** actual DESY phase space, detector material budget and resolution, trigger rate, sample holder/clearance, PLA material composition/density and physical coupon areal-density matching.

The proposal can honestly present a feasible *simulation-backed concept* with a clear experimental protocol, but should make the beam-profile, rate, holder and material checks explicit pre-beam requirements rather than implying they are already confirmed.
