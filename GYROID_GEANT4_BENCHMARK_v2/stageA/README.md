# Stage-A spatial-map pilot

Stage A is a three-seed, 10,000-primary-per-class pilot for the four gyroid STL geometries. It runs Geant4 EM Option 4 at 2.5 GeV/c, with a matched empty-control run for each seed.

## Campaign size

- Four target geometries × three seeds × 10,000 primaries = 120,000 target primaries.
- Three empty controls × 10,000 primaries = 30,000 empty-control primaries.
- Total planned: 150,000 primary electrons.

Seeds: 202612101, 202612102, 202612103.

These are seed-level replicate runs. Reusing a seed number between target geometries and the corresponding empty control standardizes the run setup, but it does **not** make the post-target tracks event-by-event paired: material interactions consume additional random numbers.

## Detector-observable reconstruction

The spatial-map builder uses only event and plane identifiers plus the six measured/simulated smeared x/y tracker hit positions. It ignores truth_* fields and Geant4 target_path_mm diagnostics. It reconstructs the upstream incident line and downstream line, computes Δθx and Δθy, and applies a common 14 × 14 mm window (|x|, |y| ≤ 7 mm).

## Map scales and metrics

Maps are produced at 0.5, 1, 2 and 3.5 mm bin widths (28×28, 14×14, 7×7 and 4×4 cells). Each target map has a separately reconstructed empty-control map at the same seed and binning.

Per-cell metrics include:
- median Δθx and Δθy;
- central-68% half-widths in x/y;
- MAD-based robust scales in x/y;
- median radial scattering;
- mean-square angles (tail-sensitive diagnostic);
- fractions above 1, 2 and 4 mrad (tail diagnostics);
- event counts per cell.

Target-minus-empty metric differences are provided as **descriptive map contrasts only**. They are not exact deconvolution of non-Gaussian scattering distributions.

## Reproducibility summary

The Stage-A summary compares target-minus-empty map patterns:
- within the same geometry across independent seeds;
- between different geometries across seed pairs.

It reports Pearson spatial-map correlations for cells that have at least five accepted target tracks and five empty tracks in both maps. It reports the number of usable cells and all pair-level correlations. It is a seed-reproducibility diagnostic, **not a classifier, hypothesis test, or final generalization estimate**.

With only three seeds/class, pairwise correlation estimates are descriptive. The final classifier needs frozen templates/settings and untouched seed holdouts.

## Running locally (if an adequately provisioned machine is available)

~~~bash
python -m unittest discover -s stageA/tests -p 'test_*.py' -v

python stageA/build_spatial_maps.py \
  --target results/stageA/targets/network4/seed-202612101/hits_target.csv \
  --empty results/stageA/empty/seed-202612101/hits_empty.csv \
  --geometry network4 --seed 202612101 \
  --output results/stageA/maps/network4/seed-202612101/spatial_maps.json

python stageA/summarize_stageA.py \
  --results-dir results/stageA \
  --seeds 202612101 202612102 202612103 \
  --min-cell-tracks 5 \
  --output results/stageA/stageA_summary.json
~~~

Do not install Geant4 on a low-memory machine; the repository-level GitHub Actions workflow runs the campaign remotely.
