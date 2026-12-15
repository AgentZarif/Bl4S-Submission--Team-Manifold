# BL4S five-block, 30-acquisition synthetic rehearsal

**Date:** 15 December 2026  
**Status:** software/protocol rehearsal passed; no physics evidence generated.

## Reproducibility

- GitHub Actions run: [49475301242](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49475301242)
- Artifact: `bl4s-five-block-30-run-synthetic-rehearsal`
- Artifact ID: `16848492419`
- Artifact SHA-256: `sha256:16bc9a4dd0226436b2e704952e6a8aaab4add05d217aae425634ae9bd693afae`
- 5 independent blocks × 6 acquisitions per block = 30 raw CSV acquisitions.
- Each block has empty-pre, four specimens once each in seeded randomized order, and empty-post.
- 1,000 toy events generated per acquisition; 999–1,000 complete reconstructed tracks per file.
- All 30 CSV byte digests verified against the report.
- All protocol quality checks passed: exact run count, empty bracketing, all four specimens per block, hit-only analysis inputs, truth/CAD exclusion and at least two valid reconstructed tracks per run.

## What the rehearsal actually exercised

The workflow installed the actual GyroidMCS analysis package, ran the 30-acquisition integration tests, generated synthetic six-plane hit CSVs, and applied the same hit-only track reconstruction and block-level factorial analysis selected for the proposed experiment.

The primary summary was the whole-run central-68% half-width in reconstructed (Delta	heta_x) and (Delta	heta_y). The block's empty reference was the mean of empty-pre and empty-post widths. Architecture, pitch and architecture×pitch contrasts were calculated across the five independent blocks.

The report's analysis code records five independent blocks and all 30 raw files, with no truth or CAD columns used by the reconstruction.

## Explicitly not a beam or Geant4 result

Every CSV is generated from a mathematical toy track model with deliberately chosen target angular widths. No Geant4 material transport, beamline, real sensor response, DAQ, trigger, detector efficiency, facility alignment or measured beam data is represented.

Do not quote the rehearsal's synthetic contrast estimates as predicted experimental effects or BL4S physics results. It shows that the run schedule, data schema, raw-file hashing, reconstruction and blocked analysis can execute together. The actual material-scattering prediction remains the separate conditional Geant4 campaign; physical validation awaits an assigned facility, approved specimens and real data.

## Source and reproduction

- Generator: `reports/run_bl4s_synthetic_rehearsal.py`
- Tests: `tests/test_bl4s_synthetic_rehearsal.py`
- Workflow: `.github/workflows/bl4s-synthetic-rehearsal.yml`
- Schedule: artifact file `balanced_run_schedule.json`
- Full machine-readable output: artifact file `synthetic_rehearsal_report.json`
- Raw run files: artifact directory `raw/`

Run the rehearsal (from `GYROID_GEANT4_BENCHMARK_v2`) with:

```bash
python -m pip install -e ..
python reports/run_bl4s_synthetic_rehearsal.py \
  --output-directory results/bl4s_synthetic_rehearsal \
  --events-per-run 1000 \
  --blocks 5 \
  --schedule-seed 20261213 \
  --data-seed 20261215
```

The rehearsal is a software gate only. Before real data-taking, the team must replace the toy input with facility-exported hit files, confirm sensor coordinates/resolution/efficiency and trigger metadata, and preserve the five-block schedule and predeclared hit-only analysis unless the facility forces a documented protocol change.
