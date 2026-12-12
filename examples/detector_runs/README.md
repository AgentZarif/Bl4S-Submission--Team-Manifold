# Synthetic hit-only batch example

This directory contains a small, deterministic dataset for exercising the
GyroidMCS matched target/empty run workflow. It is **synthetic toy data**, not
Geant4 output and not detector measurement.

## Generate and run

Regenerate the four CSV files using only the Python standard library:

    python examples/detector_runs/generate_dataset.py

Then run the installed package CLI from the repository root:

    gyroidmcs analyze-runs examples/detector_runs/manifest.json \
      --output examples/detector_runs/report.json

The expected report has two run pairs (one for each seed group) and one
sample-level aggregate with seed labels `seed-01` and `seed-02`. The exact
report contains input hashes and is therefore reproducible for the generated
CSV bytes.

## What the data represent

Each file contains 48 analytic tracks measured at six idealized z planes.
Tracks occupy four predefined x0/y0 cells. A deterministic transverse angular
kick is added between the upstream and downstream arms; target and empty files
use different toy kick scales. This is only a controlled input pattern to
exercise parsing, matching, map construction and seed-level aggregation.

Columns `truth_tx_mrad`, `truth_ty_mrad` and `target_path_mm` are included
only to demonstrate that hit reconstruction ignores truth/CAD fields. The
reconstruction uses only `event`, `plane`, `x_mm` and `y_mm`.

## Limitations and reuse

The generator has no material model, energy loss, multiple scattering,
detector resolution, alignment, efficiency, dead channels, beam transport or
trigger/readout effects. Its toy kick is not a physical MCS prediction and
must not be used to estimate real sample separation or BL4S performance.

All code and data in this example are newly generated for this repository and
are covered by the repository MIT license. Re-run the generator to recover
the four CSV inputs and obtain their SHA-256 hashes. Output reports are
regenerable and are not committed as results.
