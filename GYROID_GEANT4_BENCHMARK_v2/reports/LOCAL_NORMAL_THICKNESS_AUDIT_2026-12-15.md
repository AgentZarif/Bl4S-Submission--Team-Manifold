# Gyroid STL local-normal thickness audit

**Date:** 15 December 2026  
**Status:** preliminary geometry-only screen; not manufacturing qualification.

## Reproducibility

- GitHub Actions run: [49470221278](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/49470221278)
- Source commit: `be1e766621dd45ab31faf3ddae42adb0dbd88709`
- Artifact ID: `16846458002`
- Artifact digest: `sha256:92b490743da1581a93a9fa5896c4ca75a362330e8efb421ef02915638682b267`
- 5,000 area-weighted triangle-centroid samples per STL; seed 20261215.
- VTK local surface-normal rays start 0.0001 mm inside the surface; maximum ray depth 8 mm.
- Analytic controls passed: 2 mm cube, 6 mm sphere, and open-plane no-exit control.
- All four meshes passed the workflow's sample-accounting and completeness checks.

## Results

| STL | Valid samples / 5,000 | No exit within 8 mm | Minimum sampled (mm) | P01 (mm) | P05 (mm) | Median (mm) | Surface-sample fraction below 0.3 mm | Below 0.5 mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Network 4 mm | 4,866 | 134 | 0.1155 | 0.1630 | 0.4041 | 1.7321 | 2.08% | 6.02% |
| Network 8 mm | 4,733 | 267 | 0.1886 | 0.2887 | 0.6600 | 3.4641 | 1.06% | 3.42% |
| Sheet 4 mm | 5,000 | 0 | 0.2021 | 0.2887 | 0.6000 | 0.7071 | 1.12% | 3.92% |
| Sheet 8 mm | 4,999 | 1 | 0.1443 | 0.3292 | 0.6000 | 1.5011 | 1.00% | 3.98% |

The reported below-threshold values are fractions of the valid, sampled local-normal measurements, not volume fractions and not whole-part manufacturing failure probabilities. Samples with no exit intersection within 8 mm are excluded from the thickness distribution and counted separately.

## Interpretation

The four CAD meshes contain local surface-normal measurements below 0.3 mm, with the largest sampled fraction in network-4 mm. About 3.4–6.0% of valid sampled measurements are below 0.5 mm. These findings are a legitimate supplier-review flag for the proposed metal additive-manufacturing route.

They are **not** a process-specific pass/fail result. The audit is a local-thickness proxy:
- tubular network regions are approximated by normal-ray strut thickness;
- sheet regions are approximated by normal-ray wall thickness;
- a triangle-centroid sample cannot prove the global minimum feature size;
- curved/concave or branching surfaces and local tessellation can affect results;
- powder size, melt pool, support strategy, distortion, shrinkage, machining, heat treatment, debinding or finishing are not modelled.

Do not redesign the four samples solely from this proxy. First send the exact STL files and these distributions to a qualified supplier and ask for a manufacturability review at the actual intended process, build orientation and finishing route. The supplier must identify its validated minimum wall/strut dimensions and inspectability limits. No sample should be manufactured until supplier feasibility and written BL4S/facility material approval are obtained.

## STL byte identity

| STL | SHA-256 |
|---|---|
| network_4mm_submission_centered.stl | `8f7a0f3a7c79f30bfcad31d593b6e7f5c7e4620d8f3566345fcaa8941dcd1d54` |
| network_8mm_submission_centered.stl | `4b14ea362886658aabba4b0799bdbf7a4bcf0848bf987b8e99b63bd730baf9d5` |
| sheet_4mm_submission_centered.stl | `08fd9a206b9c5d22e53ed0b2678f86a0c00d4aff272a68887500418c40605718` |
| sheet_8mm_submission_centered.stl | `84c89aa72a55c2110cf83cdf9bb86aef2a546b9229f6495e61b5b45cf593acb6` |

The exact machine-readable JSON is in the linked Actions artifact as `local_wall_thickness_audit.json`. The reusable audit script is `analysis/audit_local_wall_thickness.py`; analytic regression tests are in `tests/test_local_wall_thickness.py`.
