# Baseline analysis supplements

These reports are re-analyses of the previously uploaded homogeneous-slab result archive `gyroid-geant4-slab-benchmark.zip`. The corresponding raw hit CSVs are **not** duplicated in this repository package; they remain in the separate uploaded result archive. All summaries were reconstructed from `event`, `plane`, `x_mm`, and `y_mm` only. Truth columns were ignored.

- `slab_option3_reanalysis.json`, `slab_option4_reanalysis.json`: corrected event accounting and robust/tail angle summaries. Both use an explicit 10,000 requested-event denominator.
- `slab_option3_bootstrap.json`, `slab_option4_bootstrap.json`: 1,000-replicate percentile bootstrap intervals for central-68% widths, descriptive quadrature-core estimates and radial-tail summaries. These intervals describe finite-sample uncertainty only.
- `mesh_audit_v2.json`: streamed structural screen of the four supplied binary STL meshes. It does not prove edge-closure; runtime `G4TessellatedSolid::CheckStructure()` is still required.

The baseline slab material radiation length used for the historical Highland comparison was 315.4 mm, a provisional estimate. The first v2 Geant4 runtime is configured to log its own material `GetRadlen()`; that value has not yet been observed for the v2 build.
