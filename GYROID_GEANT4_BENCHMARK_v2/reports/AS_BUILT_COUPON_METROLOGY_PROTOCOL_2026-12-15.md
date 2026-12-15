# Gyroid coupon nominal mass budget and as-built metrology protocol

**Date:** 15 December 2026  
**Status:** calculation and measurement-tool readiness only. No project coupons have been manufactured or measured.

## 1. Nominal mass estimate from the four exact STL volumes

The supplied 16 × 16 × 16 mm meshes have the following signed solid volumes, as used by the exact-STL estimator:

| Specimen | CAD solid volume (mm³) | Solid fraction of 4096 mm³ |
|---|---:|---:|
| Network 4 mm | 2045.5337 | 0.499399 |
| Network 8 mm | 2045.6273 | 0.499422 |
| Sheet 4 mm | 2060.8328 | 0.503133 |
| Sheet 8 mm | 2048.7786 | 0.500190 |

At the nominal AlSi10Mg surrogate density 2.67 g/cm³, the ideal fully dense CAD-material masses are:

| Specimen | Nominal mass (g) | Whole-face areal density (g/cm²) | PDG-mixture estimate t/X₀ |
|---|---:|---:|---:|
| Network 4 mm | 5.461575 | 2.133428 | 0.088758 |
| Network 8 mm | 5.461825 | 2.133525 | 0.088762 |
| Sheet 4 mm | 5.502424 | 2.149384 | 0.089422 |
| Sheet 8 mm | 5.470239 | 2.136812 | 0.088899 |
| **Four-coupon total** | **21.896062** | — | — |

The mass uses `signed_STL_volume × 2.67 g/cm³`. Whole-face areal density divides by 2.56 cm², and the PDG elemental-mixture reference is (X_{0,m}=24.03638;\mathrm{g\,cm^{-2}}). This is a nominal material-budget estimate. It is not a supplier quote, purchase cost, as-built weight, or Geant4 transport prediction.

For comparison, the effective porous alumina wall surrogate at 3.04 g/cm³ gives nominal masses 6.218422, 6.218707, 6.264932 and 6.228287 g, with a four-coupon total of 24.930348 g. Its PDG-mixture estimate uses (X_{0,m}=28.19043;\mathrm{g\,cm^{-2}}). The resulting normal-incidence t/X₀ values are approximately 0.08617–0.08681.

The two material surrogates therefore have similar nominal whole-face radiation-length budgets for these CAD solids, but neither calculation resolves the local beam-window material distribution or the actual multiple-scattering response.

## 2. Interpretation and confounding

The four solid fractions are close but not equal. Sheet-4 mm is the largest solid-volume specimen; its nominal mass and whole-face areal density are also highest for either material model. The maximum difference across the four nominal whole-face t/X₀ estimates is less than 1% for both material surrogates.

This does **not** establish physical mass matching. It also does not remove the saturated 2×2 design limitation: with one CAD geometry per architecture×pitch cell, architecture, pitch and interaction occupy the four cell means. A separate solid-fraction covariate cannot also be independently estimated from those four cells. Interpret all later effects as contrasts among these four finite specimens unless the design is expanded.

A full-face areal-density average also does not prove that the 16 × 8 mm² detector-analysis window has the same local material budget. The beam-window path distribution is spatially heterogeneous in a gyroid; use registered CAD/CT/beam data for local comparisons where justified.

## 3. As-built measurements required after approved manufacture

After (and only after) selection, supplier feasibility review, and written facility/material approval, record for each finished coupon:

- Finished mass on a calibrated balance, with its stated 1σ uncertainty.
- External dimensions (d_x,d_y,d_z), with axis definitions and stated 1σ uncertainties.
- Exact alloy/material certificate, heat-treatment and finishing route, and any coating/support-removal residues.
- Supplier inspection of minimum wall/strut features, open channels, defects and build orientation.
- STL identity and SHA-256 used for manufacture.

Do not treat the STL volume or nominal alloy density as a measured coupon density. The four measurements should be made on finished, cleaned coupons after all approved finishing steps.

## 4. Reproducible as-built audit utility

The new script is:

`reports/audit_as_built_coupon_budget.py`

It accepts a CSV with one row per geometry and these required columns:

```csv
geometry,mass_g,dx_mm,dy_mm,dz_mm
network4,MEASURED_MASS,MEASURED_DX,MEASURED_DY,MEASURED_DZ
network8,MEASURED_MASS,MEASURED_DX,MEASURED_DY,MEASURED_DZ
sheet4,MEASURED_MASS,MEASURED_DX,MEASURED_DY,MEASURED_DZ
sheet8,MEASURED_MASS,MEASURED_DX,MEASURED_DY,MEASURED_DZ
```

Optional 1σ absolute uncertainty columns must be supplied all together or omitted all together:

`mass_uncertainty_g,dx_uncertainty_mm,dy_uncertainty_mm,dz_uncertainty_mm`

Example invocation for the nominal AlSi10Mg material reference (replace the input CSV with actual measurements):

```bash
python reports/audit_as_built_coupon_budget.py \
  --measurements measurements/as_built_coupons.csv \
  --material-name "supplier-certified AlSi10Mg grade (enter exact grade)" \
  --material-density-g-cm3 2.67 \
  --radiation-length-g-cm2 24.0363756147 \
  --density-relative-uncertainty 0.005 \
  --radiation-length-relative-uncertainty 0.01 \
  --matching-tolerance 0.02 \
  --output results/as_built_material_budget.json
```

The reference values above are illustrative nominal values only. Replace them with the selected supplier's certified composition/density and a documented radiation-length calculation or the matching Geant4 material model. The 2% matching tolerance is a configurable engineering screen, not an official BL4S rule and not a guarantee that the beam-window path distributions are matched.

The JSON output reports per-coupon mass, bounding-volume bulk density (including internal voids), whole-face areal density, t/X₀, propagated uncertainties when supplied, relative density against the solid-material density, and whether all four whole-face areal densities fall within the requested tolerance around their mean.

Tests: `tests/test_as_built_coupon_budget.py`. They cover nominal-value reproduction, uncertainty propagation, incomplete/duplicate geometries, invalid dimensions/mass and uncertainty-column consistency.

## 5. Current decision

The nominal mass estimates suggest about 21.9 g of AlSi10Mg alloy in the four fully dense CAD solid volumes, before any manufacturing supports, machining allowance, build plate, heat treatment, minimum-order fees, inspection, packaging, taxes or shipping. This number does not make the BDT 5,000 target feasible. Obtain a full written supplier quote before any budget claim or order.

No physical coupon is presently measured or approved. Until as-built mass/dimensions and supplier documentation exist, all masses and material budgets above remain calculation-only.
