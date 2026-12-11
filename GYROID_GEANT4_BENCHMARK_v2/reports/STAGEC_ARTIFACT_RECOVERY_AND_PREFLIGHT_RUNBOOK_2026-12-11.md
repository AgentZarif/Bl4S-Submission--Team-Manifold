# Stage-C artifact recovery and preflight runbook

**Updated:** 11 December 2026  
**Workflow:** .github/workflows/stagec-amplitude-aware-validation.yml  
**Purpose:** Safely restore the existing pinned training-only input and prepare the frozen Stage-C executable without running the fresh-validation transport campaign.

## 1. Current artifact status

The original Stage-B source is still present as Actions artifact 15634677038 from workflow run 46912760636. A verified 90-day mirror is also present:

- artifact name: stagec-pinned-training-bank
- artifact ID: 16076355246
- preservation workflow run: 47854980488
- archive size: 94,304,689 bytes
- status at the last inventory: unexpired

The mirror contains only the 75 frozen training-bank products and its audit manifest. It is not a new simulation dataset. Verification checks every product against the frozen training-bank content digest:

    1b19ac1c9f0ac1b6495d159c07d84c29c94d98902434b3bf65767e0cf12e22f2c

The previous false "artifact missing" result was caused by querying only the first 100 of 271 repository Actions artifacts. The workflows now paginate the full inventory and fail closed if pages are missing or inconsistent.

## 2. What the two phases do

### Phase A: preflight (preparation only)

The preflight phase:
1. retrieves the complete Actions artifact inventory;
2. selects the newest unexpired verified mirror, falling back to the canonical original archive;
3. safely extracts only the training partition and verifies the exact 75 products;
4. audits the four STL meshes;
5. builds the Geant4 electromagnetic Option 4 executable;
6. records the source commit, source-file hashes, mesh audit, executable hash and runtime/toolchain versions;
7. uploads a stagec-preflight artifact.

**It does not run the detector transport campaign.** It does not fit a new classifier, access the sealed final-test partition, or run fresh validation.

### Phase B: fresh_validation (separately gated; not authorized by this runbook)

The fresh-validation phase requires a successful preflight from the exact same source commit, a supplied preflight run ID, and confirm_fresh_validation=true. It launches 50 Geant4 runs: ten new seed groups, each with one empty control and four target geometries, at 20,000 requested primaries per run.

This is a separate compute campaign. Do not select this phase or set its confirmation input merely to test whether preflight works. A passing simulation result would still be simulation-level evidence, not physical beamline validation.

## 3. Manual preflight dispatch

1. Open the repository's GitHub Actions tab.
2. Select Stage-C amplitude-aware gyroid fresh validation.
3. Choose Run workflow on the default branch (main).
4. Set phase to preflight.
5. Leave preflight_run_id empty.
6. Leave confirm_fresh_validation false.
7. Dispatch the workflow and inspect the completed run.

Do not run fresh_validation as part of this preparation step.

## 4. What a successful preflight must produce

The workflow should upload an artifact named stagec-preflight. Inspect these outputs before deciding whether to proceed:

- preflight_manifest.json: frozen source, run and runtime identity;
- mesh_audit.json: all four supplied STL mesh checks;
- gyroid_g4: the built Geant4 executable and its recorded SHA-256;
- training_bank_source.json: exact mirror/original artifact ID selected;
- training_bank_audit.json: 75-file verification and per-file hashes.

The manifest should point to the actual source commit used for the preflight. Any source, geometry, protocol, workflow or runtime change after preflight will invalidate the lock. In that case, run preflight again on the new commit before any possible fresh-validation phase.

## 5. Existing scientific status remains unchanged

- Stage-B independent classifier validation remains failed: 10/12 overall, with sheet-4 recall 1/3.
- The five Stage-B training seed groups are available for development only.
- The ten original final-test seed groups 202612309–202612318 remain sealed.
- The proposed fresh-validation seeds are 202612319–202612328.
- The training-only amplitude-aware cross-validation replay (16/20 frozen Pearson, 20/20 amplitude-aware distance for both target-minus-empty and target-only) is model-development evidence, not independent validation.
- No fresh-validation transport campaign has been run by the artifact-recovery work.

A successful preflight repairs provenance and build readiness. It does not improve or overturn the existing classifier result.
