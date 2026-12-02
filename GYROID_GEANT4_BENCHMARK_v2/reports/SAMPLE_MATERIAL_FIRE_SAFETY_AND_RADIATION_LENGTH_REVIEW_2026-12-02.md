# BL4S sample-material fire-safety and radiation-length review

**Date:** 2 December 2026  
**Status:** material eligibility is an unresolved proposal gate. Do not assume that the current PLA coupons are accepted.

## 1. Official BL4S material restriction

The official BL4S 2027 *Example Experiments* document says that the team can test solids and liquids, but **only non-combustible, non-biological materials** can be tested at CERN and DESY:

https://beamlineforschools.cern/wp-content/uploads/2026/10/BL4S_Example_Experiments_2027.pdf

This is a facility restriction, not a minor sample-handling preference. The current simulation labels the target material as PLA, but no exact filament manufacturer, formulation, additive package or safety data sheet has been selected.

## 2. PLA status cannot be decided from the generic polymer name

Supplier safety documents are not identical:
- A SUNLU PLA filament SDS describes PLA as a “combustible solid” that burns but propagates flame with difficulty.
- A BASF Ultrafuse PLA Natural SDS lists the product's flammability as “not flammable”.

These documents apply to particular commercial formulations and test classifications. They do not establish the classification of an unspecified printed PLA sample, and “not flammable” should not automatically be treated as equivalent to the facility's “non-combustible” acceptance criterion.

**Required action before a proposal assumes PLA:** choose the exact filament product, obtain its current SDS and technical datasheet, send the full details to BL4S/the DESY safety contact, and obtain written confirmation that the final printed coupon is acceptable. Include any coatings, adhesives, fillers, colourants, support residues and cleaning agents in that material declaration. Do not assume a low sample mass or a flame-retardant additive is sufficient.

## 3. Candidate fallback: fired alumina ceramic gyroids

A technically credible non-polymer alternative exists in the literature.

**Olhero et al. (2024), “Effect of TPMS reinforcement on the mechanical properties of aluminium–alumina interpenetrating phase composites,” Progress in Additive Manufacturing, DOI 10.1007/s40964-024-00698-7.**

The authors produced alumina TPMS structures, including gyroids, by digital light processing (DLP). They report 15 × 15 × 15 mm³ structures, a Bison high-alumina resin, 100 μm layer resolution, subsequent debinding and sintering, and a sintered alumina bulk density of about 3.04 ± 0.07 g/cm³. Their printability tests selected a 12.5–20% volume-fraction range for open macro-porosity in the geometries being prepared for metal infiltration. This is evidence that small ceramic TPMS gyroids can be manufactured; it is not a guarantee that our exact sheet/network geometries or cell pitches will print without modification.

A separate study, Shen et al. (2021), “Mechanical properties of 3D printed ceramic cellular materials with triply periodic minimal surface architectures,” Journal of the European Ceramic Society, DOI 10.1016/j.jeurceramsoc.2020.09.062, reports DLP fabrication of ceramic TPMS including gyroid, IWP and other topologies.

References:
- https://link.springer.com/article/10.1007/s40964-024-00698-7
- https://www.sciencedirect.com/science/article/pii/S0955221920307895

The **fully debound and sintered alumina** specimen is a ceramic; the uncured resin/green body and the debinding process are not the final material and must not be brought to the beamline. Any final sample still needs explicit facility approval, and its SDS/material declaration must include the actual ceramic, residues and any coatings or infiltrants.

## 4. Preliminary radiation-length matching estimate

The project should match the target's **areal radiation-length budget** (t/X_0), not merely its mass per area. Equal mass thickness is not equal scattering power when materials have different elemental composition.

For the current PLA-equivalent simulation:
- Geant4 logged (X_0=315.424) mm at density (1.24 mathrm{g,cm^{-3}}).
- This corresponds to a mass radiation length (X_{0,m}approx39.113 mathrm{g,cm^{-2}}).
- A 16 mm coupon at 50% CAD solid fraction has an idealized material-equivalent thickness of 8 mm.

For an alumina candidate:
- Use the literature-reported sintered bulk density of (3.04 mathrm{g,cm^{-3}}) as a provisional input.
- An elemental-mixture estimate gives (X_{0,m}(mathrm{Al_2O_3})approx27.94 mathrm{g,cm^{-2}}). This is a planning estimate; the project must calculate the final material's radiation length directly in the same Geant4 version and composition used for transport.
- Matching the current PLA model's (t/X_0) over a 16 mm coupon gives an estimated alumina solid-volume fraction of about **14.6%**.

Calculation:

[
left(rac{t}{X_0}ight)_{mathrm{PLA}}
=rac{0.50(1.24)(1.6)}{39.113}
approx0.02536
]

[
f_{mathrm{Al_2O_3}}
=rac{0.02536(27.94)}{(3.04)(1.6)}
approx0.1457
]

This estimate is notable because it falls within the 12.5–20% volume-fraction range used for open ceramic TPMS structures in the cited DLP study. It is **not yet a validated design**: the Geant4 radiation length must be recalculated for the exact alumina composition and as-fired density, and print shrinkage/porosity must be measured.

## 5. What changes if alumina is selected

The existing four 50%-solid PLA STLs and the Stage-A scattering results cannot simply be relabelled as alumina. The material and relative density alter the scattering distribution.

A material pivot requires:
1. Select exact sintered alumina composition, density and printing/sintering partner.
2. Obtain facility preapproval for the final fully fired ceramic samples.
3. Regenerate network/sheet gyroid STLs at a common target (t/X_0) (provisionally around 14.6% solid volume fraction, not 50%).
4. Verify mesh closure, open channels, shrinkage and minimum wall thickness after the print process.
5. Weigh and measure each finished coupon; estimate as-built density and areal radiation length.
6. Add the exact ceramic composition and measured density to Geant4; log (X_0), then rerun the slab/control and gyroid Stage-A pipeline.
7. Redo the multi-seed map study and classifier validation. Stage-A numbers from the PLA model are not evidence for the ceramic target.

A metal alloy such as AlSi10Mg is another non-polymer option, but it requires a metal powder-bed-fusion or equivalent fabrication partner and a separate radiation-length/relative-density design. It is not automatically easier or cheaper than ceramic DLP.

## 6. Immediate material decision tree

**Path A — exact PLA formulation approved in writing:** continue with the existing STL geometry only after the supplier SDS and final coupon material declaration are accepted by BL4S/DESY. Keep Geant4's PLA material parameters tied to the approved formulation and measured printed density.

**Path B — PLA not approved or approval uncertain:** pivot to a fully sintered ceramic (alumina is the first candidate) or a metal alloy. Re-design all four classes at matched as-built (t/X_0), then rerun the full Geant4 validation. Do not submit the current PLA-based simulation as if it validates the new material.

**Current decision:** material eligibility is **not passed**. The official non-combustible restriction makes written material approval a prerequisite. The alumina route is technically supported by published DLP ceramic TPMS demonstrations and has a promising first-order radiation-length match, but no fabrication partner, final safety approval or as-built coupons have yet been secured.
