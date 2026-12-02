#!/usr/bin/env python3
"""Reproduce Stage-A hit-resolution and target-translation stress tests.

This is a reduced-order transformation of recorded six-plane hit data, not a new
Geant4 simulation. Added Gaussian noise changes the effective tracker hit resolution.
Target translation shifts only reconstructed incident (x0,y0) coordinates while
holding scattering angles fixed, isolating spatial-map registration sensitivity.
"""
from __future__ import annotations
import argparse, csv, json
from collections import defaultdict
from pathlib import Path
import numpy as np

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
SEEDS = (202612101, 202612102, 202612103)
Z = np.array([-75., -50., -25., 25., 50., 75.])
METRICS = (
    "median_dx_mrad", "median_dy_mrad",
    "central68_halfwidth_x_mrad", "central68_halfwidth_y_mrad",
    "mad_scale_x_mrad", "mad_scale_y_mrad", "median_radial_mrad",
)


def read_hits(path: Path) -> np.ndarray:
    events = defaultdict(lambda: np.full((6, 2), np.nan, dtype=float))
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"event", "plane", "x_mm", "y_mm"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Missing hit columns in {path}")
        for row in reader:
            event, plane = int(row["event"]), int(row["plane"])
            if not 0 <= plane < 6:
                continue
            if np.isfinite(events[event][plane, 0]):
                raise ValueError(f"Duplicate event/plane record: {event}/{plane} in {path}")
            events[event][plane] = (float(row["x_mm"]), float(row["y_mm"]))
    if not events:
        raise ValueError(f"No valid hits in {path}")
    return np.stack(list(events.values()))


def reconstruct(hit_array: np.ndarray, extra_noise_sigma_mm: float,
                noise_seed: int, translation: tuple[float, float] = (0., 0.)) -> np.ndarray:
    hits = hit_array.copy()
    if extra_noise_sigma_mm > 0:
        rng = np.random.default_rng(noise_seed)
        hits += rng.normal(0.0, extra_noise_sigma_mm, size=hits.shape)
    complete = np.all(np.isfinite(hits), axis=(1, 2))
    hits = hits[complete]
    if len(hits) == 0:
        return np.empty((0, 4), dtype=float)

    z_up = Z[:3]
    z_down = Z[3:]
    z0 = z_up - z_up.mean()
    z1 = z_down - z_down.mean()
    up = np.sum(z0[None, :, None] * hits[:, :3, :], axis=1) / np.sum(z0 * z0)
    intercept = np.mean(hits[:, :3, :], axis=1) - up * z_up.mean()
    down = np.sum(z1[None, :, None] * hits[:, 3:, :], axis=1) / np.sum(z1 * z1)
    dx = (down[:, 0] - up[:, 0]) * 1000.0
    dy = (down[:, 1] - up[:, 1]) * 1000.0
    tracks = np.column_stack((intercept[:, 0], intercept[:, 1], dx, dy))
    tracks[:, 0] += translation[0]
    tracks[:, 1] += translation[1]
    inside = (np.abs(tracks[:, 0]) <= 7.0) & (np.abs(tracks[:, 1]) <= 7.0)
    return tracks[inside]


def build_map(tracks: np.ndarray, bin_width: float = 1.0) -> dict:
    n = int(round(14.0 / bin_width))
    if not np.isclose(n * bin_width, 14.0):
        raise ValueError("Bin width must tile the 14 mm map window")
    counts = np.zeros((n, n), dtype=int)
    metrics = {m: np.full((n, n), np.nan, dtype=float) for m in METRICS}
    if len(tracks):
        ix = np.clip(np.floor((tracks[:, 0] + 7.0) / bin_width).astype(int), 0, n - 1)
        iy = np.clip(np.floor((tracks[:, 1] + 7.0) / bin_width).astype(int), 0, n - 1)
        cell = ix * n + iy
        for k in np.unique(cell):
            rows = tracks[cell == k]
            i, j = divmod(int(k), n)
            dx, dy = rows[:, 2], rows[:, 3]
            radial = np.hypot(dx, dy)
            counts[i, j] = len(rows)
            metrics["median_dx_mrad"][i, j] = np.median(dx)
            metrics["median_dy_mrad"][i, j] = np.median(dy)
            metrics["median_radial_mrad"][i, j] = np.median(radial)
            if len(rows) >= 3:
                metrics["central68_halfwidth_x_mrad"][i, j] = (np.quantile(dx, .84) - np.quantile(dx, .16)) / 2
                metrics["central68_halfwidth_y_mrad"][i, j] = (np.quantile(dy, .84) - np.quantile(dy, .16)) / 2
            if len(rows) >= 2:
                metrics["mad_scale_x_mrad"][i, j] = 1.4826 * np.median(np.abs(dx - np.median(dx)))
                metrics["mad_scale_y_mrad"][i, j] = 1.4826 * np.median(np.abs(dy - np.median(dy)))
    return {"counts": counts, "metrics": metrics}


def make_difference(target: dict, empty: dict, min_cell_tracks: int = 5):
    values = {m: target["metrics"][m] - empty["metrics"][m] for m in METRICS}
    mask = (target["counts"] >= min_cell_tracks) & (empty["counts"] >= min_cell_tracks)
    return values, mask


def pearson(a: np.ndarray, b: np.ndarray, mask: np.ndarray) -> float:
    valid = mask & np.isfinite(a) & np.isfinite(b)
    if int(valid.sum()) < 8:
        return -2.0
    x, y = a[valid], b[valid]
    if np.std(x) <= 1e-12 or np.std(y) <= 1e-12:
        return -2.0
    return float(np.corrcoef(x, y)[0, 1])


def load_campaign(results_dir: Path) -> tuple[dict, dict]:
    targets, empties = {}, {}
    for seed in SEEDS:
        empties[seed] = read_hits(results_dir / "empty" / f"seed-{seed}" / "hits_empty.csv")
        for index, geometry in enumerate(GEOMETRIES):
            targets[(geometry, seed)] = read_hits(
                results_dir / "targets" / geometry / f"seed-{seed}" / "hits_target.csv"
            )
    return targets, empties


def prepare_maps(targets: dict, empties: dict, total_resolution_um: float) -> dict:
    if total_resolution_um < 3.0:
        raise ValueError("Cannot reduce the existing 3 um smearing with an added-noise model")
    extra_mm = np.sqrt(total_resolution_um**2 - 3.0**2) / 1000.0
    maps = {}
    for index, geometry in enumerate(GEOMETRIES):
        for seed in SEEDS:
            target_tracks = reconstruct(
                targets[(geometry, seed)], extra_mm,
                noise_seed=index * 100000 + seed + 17,
            )
            empty_tracks = reconstruct(
                empties[seed], extra_mm,
                noise_seed=seed + 990000,
            )
            maps[("target", geometry, seed)] = build_map(target_tracks)
            maps[("empty", geometry, seed)] = build_map(empty_tracks)
    return maps


def evaluate(maps: dict, test_translation: tuple[float, float] = (0., 0.),
             targets: dict | None = None, empties: dict | None = None,
             extra_resolution_um: float = 3.0) -> dict:
    predictions, actual = [], []
    folds = []
    extra_mm = np.sqrt(extra_resolution_um**2 - 3.0**2) / 1000.0
    for held_seed in SEEDS:
        training = [s for s in SEEDS if s != held_seed]
        templates = {}
        for geometry in GEOMETRIES:
            diffs, masks = [], []
            for seed in training:
                d, m = make_difference(
                    maps[("target", geometry, seed)], maps[("empty", geometry, seed)]
                )
                diffs.append(d); masks.append(m)
            mask_stack = np.stack(masks)
            count = mask_stack.sum(axis=0)
            template = {}
            for metric in METRICS:
                values = np.stack([d[metric] for d in diffs])
                template[metric] = np.divide(
                    np.nansum(np.where(mask_stack, values, np.nan), axis=0),
                    count,
                    out=np.full(values.shape[1:], np.nan),
                    where=count > 0,
                )
            templates[geometry] = (template, count > 0)

        for geometry in GEOMETRIES:
            test_target_map = maps[("target", geometry, held_seed)]
            test_empty_map = maps[("empty", geometry, held_seed)]
            if test_translation != (0., 0.):
                assert targets is not None and empties is not None
                target_tracks = reconstruct(
                    targets[(geometry, held_seed)], extra_mm,
                    noise_seed=GEOMETRIES.index(geometry) * 100000 + held_seed + 17,
                    translation=test_translation,
                )
                test_target_map = build_map(target_tracks)
            observed, observed_mask = make_difference(test_target_map, test_empty_map)
            scores = {}
            for candidate in GEOMETRIES:
                template, template_mask = templates[candidate]
                scores[candidate] = float(np.mean([
                    pearson(observed[m], template[m], observed_mask & template_mask)
                    for m in METRICS
                ]))
            predicted = max(scores, key=scores.get)
            actual.append(geometry); predictions.append(predicted)
            folds.append({"held_out_seed": held_seed, "actual": geometry,
                          "predicted": predicted, "scores": scores})
    labels = list(GEOMETRIES)
    cm = [[0 for _ in labels] for _ in labels]
    for a, p in zip(actual, predictions):
        cm[labels.index(a)][labels.index(p)] += 1
    correct = sum(a == p for a, p in zip(actual, predictions))
    recalls = [cm[i][i] / sum(cm[i]) if sum(cm[i]) else 0.0 for i in range(4)]
    return {
        "accuracy": correct / len(actual),
        "balanced_accuracy": float(np.mean(recalls)),
        "confusion_matrix_actual_rows_predicted_columns": cm,
        "per_class_recall": dict(zip(labels, recalls)),
        "fold_predictions": folds,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, required=True,
                        help="Extracted Stage-A artifact root containing targets/ and empty/")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    targets, empties = load_campaign(args.results_dir)
    results = []
    for resolution in (3.0, 5.0, 7.0):
        maps = prepare_maps(targets, empties, resolution)
        result = evaluate(maps, extra_resolution_um=resolution)
        results.append({"scenario": f"effective hit resolution {resolution:g} um", **result})
    maps = prepare_maps(targets, empties, 3.0)
    for shift in tuple((float(x), 0.0) for x in np.round(np.arange(0.0, 1.01, 0.1), 2)) + ((0.0, 0.5), (0.5, 0.5)):
        result = evaluate(maps, test_translation=shift, targets=targets, empties=empties)
        results.append({"scenario": f"test target-map shift x={shift[0]:.2f} y={shift[1]:.2f} mm", **result})
    report = {
        "purpose": "Reduced-order sensitivity stress tests on recorded Stage-A hit files; not full Geant4 re-transport.",
        "features": list(METRICS),
        "bin_width_mm": 1.0,
        "analysis_window_mm": [-7.0, 7.0],
        "seeds": list(SEEDS),
        "results": results,
        "limitations": [
            "Added hit noise is independent Gaussian noise applied to existing hit coordinates; it does not model all detector effects.",
            "Target translation shifts reconstructed incident x0/y0 map coordinates while holding scattering angles fixed; it isolates map-registration sensitivity and is not a translated Geant4 geometry re-run.",
            "Only three seed groups are available; all accuracy values are exploratory pilot diagnostics.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({x["scenario"]: round(x["accuracy"], 3) for x in results}, indent=2))


if __name__ == "__main__":
    main()
