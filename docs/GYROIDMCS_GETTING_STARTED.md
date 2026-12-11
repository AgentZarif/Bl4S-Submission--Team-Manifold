# GyroidMCS 0.1.0 — getting started

GyroidMCS is an early-stage research library. The first release foundation contains binary STL boundary auditing, deterministic beam sampling and CAD-only view-selection utilities. It does not yet execute Geant4 or reconstruct detector hits.

## Requirements

- Python 3.10 or newer;
- NumPy and SciPy (installed automatically);
- VTK is optional and is not required by the 0.1.0 core.

## Install from the repository

From the repository root:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

On Windows PowerShell, activate the environment with:

    .venv\Scripts\Activate.ps1

## Audit a binary STL

    gyroidmcs audit-stl path/to/sample.stl

The command prints a JSON report. To save it:

    gyroidmcs audit-stl path/to/sample.stl --output results/topology.json

The default weld-tolerance sweep is 1e-7, 1e-6, 1e-5 and 1e-4 mm. These tolerances control coordinate-grid vertex welding and must be reported with the results.

The report includes:
- file SHA-256;
- triangle, vertex and edge counts;
- boundary and non-manifold edge counts;
- orientation mismatch and degenerate-face checks;
- connected surface components;
- Euler characteristic;
- genus only where the closed/orientable/integral checks pass;
- a discrete topology-signature stability check across the tolerance sweep.

These are properties of the finite triangulated boundary surface. They are not automatically Betti numbers of the enclosed solid and void phases.

## Optional VTK ray tracing

Install the optional VTK dependency:

    python -m pip install -e ".[ray-tracing]"

The ray tracer keeps the source STL unchanged and applies any requested rigid
rotation/translation to an in-memory copy:

    import numpy as np
    from gyroidmcs.geometry.rays import STLRayTracer

    tracer = STLRayTracer.from_stl(
        "sample.stl",
        centre_mm=(0.0, 0.0, 8.0),
        translation_mm=(0.0, 0.0, 0.0),
        rotation=np.eye(3),
    )
    result = tracer.trace_segment(
        start_mm=(0.0, 0.0, -20.0),
        end_mm=(0.0, 0.0, 20.0),
    )
    print(result.total_path_mm, result.chord_count)

The returned object contains every paired material chord and its length. If
the deduplicated surface intersections are odd, the tracer raises
OddIntersectionError rather than discarding the ray or silently assigning a
zero path. The default coordinate de-duplication tolerance is 1e-6 mm; report
and test the tolerance whenever using this function in scientific results.

## Python API

    from gyroidmcs import audit_stl

    report = audit_stl(
        "path/to/sample.stl",
        tolerances_mm=(1e-7, 1e-6, 1e-5, 1e-4),
    )
    print(report["sha256"])
    print(report["topology_signature_stable_across_tolerance_sweep"])

## Generate a reproducible beam sample

    from gyroidmcs import BeamConfig, generate_beam

    config = BeamConfig(
        n_rays=20_000,
        seed=202612801,
        profile="elsa_gaussian",
        sigma_x_mm=4.0,
        sigma_y_mm=2.0,
    )
    beam = generate_beam(config)
    print(beam.nominal_tracker_acceptance.mean())

The tracker-acceptance flag is an idealized unscattered straight-line geometry screen. It is not a full detector efficiency model.

## Select views from precomputed CAD scores

The public minimax selector accepts per-view geometry-pair separation scores for a training/design seed and a separate held-out seed. It selects views only from the training data and evaluates that frozen choice on held-out rows. The held-out scores must not be used to tune the view set.

See tests/package/test_design.py for a minimal synthetic example and the project plan for interpretation limits.

## Run tests

    python -m pytest

## Current limitations

- Only binary STL is accepted by the core mesh reader.
- Topology is computed on the triangulated boundary surface.
- No volumetric solid/void Betti-number calculation is implemented yet.
- No ray tracing or Geant4 transport is implemented in the package 0.1.0 core.
- No detector-hit importer or classifier is implemented in the package yet.
- Existing benchmark geometries/data have not automatically been relicensed for redistribution.

Please report bugs with the input file hash, package version, Python version, operating system and a minimal reproducible example. Do not attach confidential or restricted experimental data to public issues.
