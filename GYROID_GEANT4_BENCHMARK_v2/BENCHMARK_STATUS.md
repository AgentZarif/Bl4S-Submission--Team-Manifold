# Benchmark v2 status

**Prepared, not executed.** This package adds actual STL import and geometry checks but no Geant4 gyroid results exist until the GitHub Actions workflow runs successfully.

Completed locally:
- Reconstructed all four uploaded slab hit datasets from hit coordinates only.
- Found no duplicate or out-of-range plane rows.
- Confirmed STL binary lengths and facet counts for all four cleaned meshes.
- Streamed through all facets: no degenerate triangles, no zero normals, no stored-normal / winding mismatches; all bounds are x,y=[−8,8] mm and z=[0,16] mm; signed volumes are positive and match the previously audited CAD volumes.
- Added C++ binary-STL importer, `G4TessellatedSolid::CheckStructure()` gate, target path-length diagnostics, and run metadata.
- Added Python event accounting, angle/tail summaries, mesh audit, bootstrap utility, and regression tests. Six unit tests now pass.
- Corrected the old slab denominators using the explicit 10,000-event run count and produced 1,000-replicate bootstrap supplements in `reports/`.
- The streamed STL audit passes for all four supplied files (facet count, file integrity, bounds, degeneracy, normal/winding alignment and positive signed volume). This is not an edge-closure proof.

Not completed:
- No local Geant4 compiler/runtime is available here, so the new C++ v2 source has not been compiled.
- No Geant4 gyroid STL has been transported yet.
- No physical coupon or DESY detector configuration has been validated.
- No gyroid classification statistics or calibrated error rate exist.

The immediate next external action is to run the GitHub Actions workflow and supply the artifact and full logs. If the STL import, closure check or navigation fails, fix that before increasing the statistics.
