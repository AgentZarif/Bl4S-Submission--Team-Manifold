# Verify a provenance record

This workflow audits one of the real BL4S benchmark STL files. It performs a
mesh audit only; VTK and Geant4 are not required.

From the repository root:

```bash
python -m pip install -e ".[dev]"

gyroidmcs audit-stl GYROID_GEANT4_BENCHMARK_v2/geometry/network_4mm_submission_centered.stl \
  --output reports/network_4mm_mesh_audit.json

gyroidmcs verify-provenance reports/network_4mm_mesh_audit.json \
  --input geometry=GYROID_GEANT4_BENCHMARK_v2/geometry/network_4mm_submission_centered.stl \
  --output reports/network_4mm_provenance_check.json
```

A full pass reports `verification_status: "passed"`, `fully_verified: true`
and an input status of `verified`. If the STL bytes change, verification
fails. If the original STL is not provided, the result is `partial`, never
success.

This checks metadata/configuration consistency and byte identity. It does not
prove that the mesh is manufacturable, a physical simulation is correct, or a
scientific interpretation is valid.

The command currently accepts standard `gyroidmcs-provenance-1.0` records.
The `analyze-runs` report still uses legacy custom `run_inputs` metadata;
unifying it is an explicit 1.0.0 release gate.
