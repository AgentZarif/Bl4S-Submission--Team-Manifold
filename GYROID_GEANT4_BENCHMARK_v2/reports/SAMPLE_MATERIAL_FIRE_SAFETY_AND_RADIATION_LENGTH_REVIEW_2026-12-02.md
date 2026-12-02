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


## 7. Facility-specific safety decision: ELSA is not governed by the same wording as DESY/CERN

The official BL4S 2027 Example Experiments document states that only non-combustible, non-biological materials can be tested at CERN and DESY. This is the relevant hard restriction for those two sites.

The separate ELSA 2027 feasibility prompt uses different wording: it **strongly discourages** radioactive and/or flammable targets, requires all materials and detectors to fit the dedicated footprint, and states that access is subject to operational rules and safety guidelines. The BL4S FAQ says all potentially hazardous materials, including fire and toxicity hazards, must be evaluated individually, and asks teams to contact the organizers early.

Therefore:
- **DESY/CERN:** do not propose an unapproved PLA specimen under the non-combustible-only rule.
- **ELSA/Bonn:** PLA is not automatically approved, but the wording allows a facility-specific review rather than stating an absolute non-combustible-only prohibition. Submit the exact filament SDS, technical datasheet, printed coupon composition, mass/dimensions and any adhesives/coatings/support residues for written approval.
- **All facilities:** the organizer/facility safety decision is authoritative. Do not infer approval from an SDS phrase such as “not flammable” without written confirmation.

Official sources:
- BL4S 2027 Example Experiments: https://beamlineforschools.cern/wp-content/uploads/2026/10/BL4S_Example_Experiments_2027.pdf
- ELSA 2027 feasibility prompt: https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf
- BL4S FAQ: https://beamlineforschools.cern/faqs/

## 8. Geant4-derived radiation-length comparison: first result

The review branch successfully built and ran both material definitions in the same Geant4 11.4.3 EM Option 4 build. The full CI run and archived artifact are:
- Actions run [46873959766](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46873959766)
- Artifact ID 15599373380, archived in the workflow.

The **exact archived Geant4 metadata** gives:

| Geant4 material model | Density (g/cm³) | Radiation length X0 (mm) | Mass radiation length (g/cm²) |
|---|---:|---:|---:|
| PLA_RepeatUnit_Estimate (C3H4O2) | 1.24 | 315.423 | 39.112452 |
| Al2O3_DLP_Sintered_Approx | 3.04 | 91.9075 | 27.93988 |

For the candidate alumina, 3.04 g/cm³ is **not the theoretical density of fully dense α-Al2O3**. It is the effective bulk density reported for the sintered ceramic wall material in the cited DLP TPMS study (relative density about 76.27%, with residual microporosity). The Geant4 model therefore treats the ceramic wall as a homogeneous effective Al2O3 material at 3.04 g/cm³; the larger-scale void space of the gyroid is represented separately by the STL solid-volume fraction. This is a two-scale homogenization approximation. The paper also reports trace spinel and manufacturing-dependent shrinkage, which the simplified pure-Al2O3 model does not represent.

Matching the first-order radiation-length budget of a 16 mm target at 50% PLA solid fraction gives:

[
\left(\frac{t}{X_0}\right)_{\rm PLA}
=\frac{0.50\times16}{315.423}
=0.0253628,
\qquad
f_{\rm Al_2O_3}
=0.50\frac{91.9075}{315.423}
=0.145689
\approx14.5689\%.
]

The candidate's effective ceramic-wall thickness would be about 2.331 mm within a 16 mm coupon. The idealized areal masses would be:
- PLA reference: 0.992 g/cm²;
- alumina candidate at matched t/X0: 0.70863 g/cm².

Thus equal (t/X_0) is deliberately **not** equal areal mass. The target is matched first-order radiation-length budget, because that is more directly relevant to multiple scattering.

The 14.5689% macro solid-volume fraction lies within the 12.5–20% CAD volume-fraction range used for the particular DLP alumina TPMS structures in Santos et al. The paper reports 15 × 15 × 15 mm³ TPMS parts, 100 μm layer resolution, debinding/sintering at 1600 °C, and substantial anisotropic shrinkage; it does not demonstrate our exact 4 mm/8 mm sheet and network geometries. The paper is:

S. Santos, C. Matos, I. Duarte, S. M. Olhero & G. Miranda, “Effect of TPMS reinforcement on the mechanical properties of aluminium–alumina interpenetrating phase composites,” *Progress in Additive Manufacturing* 10, 1187–1199 (2025; published online 18 June 2024), DOI: https://doi.org/10.1007/s40964-024-00698-7.

The matching calculation is archived as [GEANT4_PLA_TO_ALUMINA_X0_MATCH_2026-12-02.json](./GEANT4_PLA_TO_ALUMINA_X0_MATCH_2026-12-02.json) and is reproduced by [calculate_material_match.py](./calculate_material_match.py).

**What this validates:** the two provisional Geant4 material models have been instantiated in one build, their radiation lengths have been read from Geant4, and a first-order t/X0-equivalent macro solid fraction has been calculated reproducibly.

**What this does not validate:** actual ceramic composition, residual porosity, as-fired wall density, the exact gyroid printability at 14.57%, as-built geometry/shrinkage, sample safety approval, or experimental scattering performance. The required 14.57% is a design starting point only. The actual ceramic process and material would need a supplier or university partner, printed coupons, measured dimensions/mass/density, and a new Geant4 transport/classification campaign.
