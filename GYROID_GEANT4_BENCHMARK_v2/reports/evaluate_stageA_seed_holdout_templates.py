#!/usr/bin/env python3
"""Exploratory seed-group-held-out template diagnostic for Stage-A gyroid maps.

This is deliberately a small, transparent map-template diagnostic, not a final
classifier. It holds out an entire seed group across all four geometries and
uses only the tracker-hit-derived spatial maps.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

GEOMETRIES = ("network4", "network8", "sheet4", "sheet8")
METRICS = (
    "median_dx_mrad",
    "median_dy_mrad",
    "central68_halfwidth_x_mrad",
    "central68_halfwidth_y_mrad",
    "mad_scale_x_mrad",
    "mad_scale_y_mrad",
    "median_radial_mrad",
)


def load_map(path: Path) -> dict:
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("schema_version") != "stageA-spatial-maps-1.0":
        raise ValueError(f"Unexpected map schema: {path}")
    if report.get("analysis", {}).get("forbidden_inputs") is None:
        raise ValueError(f"Missing forbidden-input declaration: {path}")
    return report


def read_feature(report: dict, bin_width: str, metric: str,
                 source: str, min_cell_tracks: int) -> tuple[np.ndarray, np.ndarray]:
    maps = report["spatial_maps"][bin_width]
    if source == "target_minus_empty":
        grid = maps["target_minus_empty_descriptive"][metric + "_target_minus_empty"]
        target_counts = np.asarray(maps["target"]["counts"], dtype=int)
        empty_counts = np.asarray(maps["empty"]["counts"], dtype=int)
        mask = (target_counts >= min_cell_tracks) & (empty_counts >= min_cell_tracks)
    elif source == "target_only":
        grid = maps["target"]["metrics"][metric]
        counts = np.asarray(maps["target"]["counts"], dtype=int)
        mask = counts >= min_cell_tracks
    else:
        raise ValueError(f"Unsupported source: {source}")

    values = np.asarray(
        [[np.nan if value is None else float(value) for value in row] for row in grid],
        dtype=float,
    )
    return values, mask & np.isfinite(values)


def pearson_map_score(test_values: np.ndarray, template: np.ndarray,
                      test_mask: np.ndarray, template_mask: np.ndarray) -> float | None:
    mask = test_mask & template_mask & np.isfinite(test_values) & np.isfinite(template)
    if int(mask.sum()) < 8:
        return None
    x = test_values[mask]
    y = template[mask]
    if np.std(x) <= 1.0e-12 or np.std(y) <= 1.0e-12:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def run_fold(cache: dict, seed: int, all_seeds: tuple[int, ...],
             bin_width: str, source: str, metrics: tuple[str, ...],
             min_cell_tracks: int) -> list[dict]:
    training_seeds = tuple(s for s in all_seeds if s != seed)
    if len(training_seeds) < 2:
        raise ValueError("At least two training seeds are required per fold")

    templates: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]] = {}
    for geometry in GEOMETRIES:
        templates[geometry] = {}
        for metric in metrics:
            pairs = [
                read_feature(cache[(geometry, s)], bin_width, metric, source, min_cell_tracks)
                for s in training_seeds
            ]
            values = np.stack([item[0] for item in pairs])
            masks = np.stack([item[1] for item in pairs])
            count = masks.sum(axis=0)
            template = np.divide(
                np.nansum(np.where(masks, values, np.nan), axis=0),
                count,
                out=np.full(values.shape[1:], np.nan, dtype=float),
                where=count > 0,
            )
            templates[geometry][metric] = (template, count > 0)

    predictions = []
    for actual_geometry in GEOMETRIES:
        candidate_scores = {}
        for candidate_geometry in GEOMETRIES:
            metric_scores = []
            for metric in metrics:
                test_values, test_mask = read_feature(
                    cache[(actual_geometry, seed)], bin_width, metric, source, min_cell_tracks
                )
                template, template_mask = templates[candidate_geometry][metric]
                score = pearson_map_score(test_values, template, test_mask, template_mask)
                if score is not None:
                    metric_scores.append(score)
            candidate_scores[candidate_geometry] = (
                float(np.mean(metric_scores)) if metric_scores else -2.0
            )
        predicted = max(candidate_scores, key=candidate_scores.get)
        predictions.append({
            "held_out_seed": int(seed),
            "actual_geometry": actual_geometry,
            "predicted_geometry": predicted,
            "correct": predicted == actual_geometry,
            "candidate_mean_map_correlations": candidate_scores,
        })
    return predictions


def evaluate(results_dir: Path, seeds: tuple[int, ...], bin_widths: tuple[str, ...],
             min_cell_tracks: int = 5) -> dict:
    cache = {}
    for geometry in GEOMETRIES:
        for seed in seeds:
            path = results_dir / "maps" / geometry / f"seed-{seed}" / "spatial_maps.json"
            if not path.is_file():
                raise FileNotFoundError(path)
            report = load_map(path)
            if report.get("geometry") != geometry or int(report.get("seed")) != seed:
                raise ValueError(f"Geometry/seed metadata mismatch: {path}")
            cache[(geometry, seed)] = report

    output = {
        "schema_version": "stageA-seed-heldout-template-diagnostic-1.0",
        "purpose": (
            "Exploratory seed-group-held-out spatial-template diagnostic. With three seeds, "
            "it is not an independent final test, a calibrated error estimate, or a confirmatory classifier."
        ),
        "geometries": list(GEOMETRIES),
        "seeds": list(seeds),
        "holdout_unit": "entire seed group across all four geometries",
        "forbidden_inputs": ["target geometry label as feature", "seed identifier as feature", "truth_*", "target_path_mm"],
        "feature_sources": ["target_minus_empty", "target_only"],
        "metrics": list(METRICS),
        "min_cell_tracks_for_mask": min_cell_tracks,
        "results": {},
    }

    for source in ("target_minus_empty", "target_only"):
        output["results"][source] = {}
        for bin_width in bin_widths:
            fold_results = []
            for seed in seeds:
                fold_results.extend(run_fold(
                    cache, seed, seeds, bin_width, source, METRICS, min_cell_tracks
                ))
            actual = [GEOMETRIES.index(row["actual_geometry"]) for row in fold_results]
            predicted = [GEOMETRIES.index(row["predicted_geometry"]) for row in fold_results]
            confusion = [[0 for _ in GEOMETRIES] for _ in GEOMETRIES]
            for a, p in zip(actual, predicted):
                confusion[a][p] += 1
            accuracy = sum(a == p for a, p in zip(actual, predicted)) / len(actual)
            recalls = [
                confusion[i][i] / sum(confusion[i]) if sum(confusion[i]) else 0.0
                for i in range(len(GEOMETRIES))
            ]
            output["results"][source][bin_width] = {
                "n_held_out_maps": len(fold_results),
                "correct": int(round(accuracy * len(fold_results))),
                "accuracy": float(accuracy),
                "balanced_accuracy": float(np.mean(recalls)),
                "confusion_matrix_rows_actual_columns_predicted": confusion,
                "per_class_recall": dict(zip(GEOMETRIES, recalls)),
                "fold_predictions": fold_results,
            }

    binary = {}
    for source in output["results"]:
        binary[source] = {}
        result = output["results"][source].get("1.0")
        if result is None:
            continue
        actual = [GEOMETRIES.index(row["actual_geometry"]) for row in result["fold_predictions"]]
        predicted = [GEOMETRIES.index(row["predicted_geometry"]) for row in result["fold_predictions"]]
        for contrast, label_fn in (
            ("architecture_network_vs_sheet", lambda i: 0 if i < 2 else 1),
            ("pitch_4mm_vs_8mm", lambda i: 0 if i in (0, 2) else 1),
        ):
            confusion = [[0, 0], [0, 0]]
            for a, p in zip(actual, predicted):
                confusion[label_fn(a)][label_fn(p)] += 1
            recalls = [
                confusion[i][i] / sum(confusion[i]) if sum(confusion[i]) else 0.0
                for i in range(2)
            ]
            binary[source][contrast] = {
                "correct": int(confusion[0][0] + confusion[1][1]),
                "total": len(actual),
                "accuracy": float((confusion[0][0] + confusion[1][1]) / len(actual)),
                "balanced_accuracy": float(np.mean(recalls)),
                "confusion_matrix": confusion,
            }
    output["binary_contrasts_at_1mm"] = binary
    output["interpretation_warning"] = (
        "All three available seeds are reused in leave-one-seed-out folds. The selected template "
        "score averages Pearson correlations over seven map metrics; the 1 mm scale is exploratory "
        "and was not externally validated. Report these as pilot template diagnostics only. A final "
        "classifier, metric set, scale, nuisance treatment and decision threshold must be frozen "
        "before a new independent training/validation/test-seed campaign."
    )
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, required=True)
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--bin-widths", type=str, nargs="+", default=["0.5", "1.0", "2.0", "3.5"])
    parser.add_argument("--min-cell-tracks", type=int, default=5)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = evaluate(args.results_dir, tuple(args.seeds), tuple(args.bin_widths), args.min_cell_tracks)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        source: {width: round(value["accuracy"], 3) for width, value in bins.items()}
        for source, bins in report["results"].items()
    }, indent=2))


if __name__ == "__main__":
    main()
