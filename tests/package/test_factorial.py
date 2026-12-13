from __future__ import annotations

import json
from importlib.resources import files

import numpy as np
import pytest
from jsonschema import Draft202012Validator

from gyroidmcs.detector.factorial import (
    analyze_architecture_pitch_blocks,
    scattering_width_summary,
)


def make_tracks(width_x: float, width_y: float, n: int = 101) -> np.ndarray:
    features = np.zeros((n, 6), dtype=float)
    features[:, 4] = np.linspace(-width_x, width_x, n)
    features[:, 5] = np.linspace(-width_y, width_y, n)
    return features


def make_block(offset: float = 0.0):
    return {
        "empty_pre": make_tracks(0.1 + offset, 0.2 + offset),
        "empty_post": make_tracks(0.12 + offset, 0.18 + offset),
        "targets": {
            "network4": make_tracks(0.4 + offset, 0.5 + offset),
            "network8": make_tracks(0.42 + offset, 0.51 + offset),
            "sheet4": make_tracks(0.46 + offset, 0.56 + offset),
            "sheet8": make_tracks(0.48 + offset, 0.58 + offset),
        },
    }


def test_scattering_width_summary_uses_central_68_half_widths():
    tracks = make_tracks(0.5, 0.25, n=1001)
    result = scattering_width_summary(tracks)
    expected_x = (
        np.quantile(tracks[:, 4], 0.84) - np.quantile(tracks[:, 4], 0.16)
    ) / 2.0
    expected_y = (
        np.quantile(tracks[:, 5], 0.84) - np.quantile(tracks[:, 5], 0.16)
    ) / 2.0

    assert result["n_tracks"] == 1001
    assert result["central68_halfwidth_x_mrad"] == pytest.approx(expected_x)
    assert result["central68_halfwidth_y_mrad"] == pytest.approx(expected_y)


def test_factorial_contrasts_are_blocked_and_empty_reference_cancels():
    blocks = {
        "block-1": make_block(0.0),
        "block-2": make_block(0.03),
        "block-3": make_block(-0.02),
    }
    result = analyze_architecture_pitch_blocks(blocks)

    assert result["schema"] == "gyroidmcs-factorial-hit-only-analysis-1.0"
    assert result["n_independent_blocks"] == 3
    for block in result["blocks"].values():
        c = block["contrasts_mrad"]
        assert c["architecture"]["x"] == pytest.approx(0.06 * 0.68)
        assert c["architecture"]["y"] == pytest.approx(0.065 * 0.68)
        assert c["pitch"]["x"] == pytest.approx(-0.02 * 0.68)
        assert c["pitch"]["y"] == pytest.approx(-0.015 * 0.68)
    assert result["across_block_contrasts"]["architecture"]["x"]["n_independent_blocks"] == 3


def test_factorial_requires_two_independent_blocks():
    with pytest.raises(ValueError, match="at least two"):
        analyze_architecture_pitch_blocks({"only": make_block()})


def test_factorial_rejects_missing_or_extra_geometry():
    block = make_block()
    del block["targets"]["sheet8"]
    with pytest.raises(ValueError, match="targets must contain exactly"):
        analyze_architecture_pitch_blocks({"a": block, "b": make_block()})


def test_factorial_rejects_nonfinite_track_features():
    block = make_block()
    block["targets"]["network4"][0, 4] = np.nan
    with pytest.raises(ValueError, match="non-finite"):
        analyze_architecture_pitch_blocks({"a": block, "b": make_block()})


def test_factorial_validates_confidence_level():
    with pytest.raises(ValueError, match="confidence_level"):
        analyze_architecture_pitch_blocks(
            {"a": make_block(), "b": make_block()}, confidence_level=1.0
        )


def test_scattering_width_summary_rejects_invalid_inputs():
    with pytest.raises(ValueError, match="shape"):
        scattering_width_summary(np.zeros((10, 5)))
    with pytest.raises(ValueError, match="at least two"):
        scattering_width_summary(np.zeros((1, 6)))



def test_factorial_report_validates_against_packaged_schema():
    blocks = {
        "block-1": make_block(0.0),
        "block-2": make_block(0.02),
    }
    report = analyze_architecture_pitch_blocks(blocks)
    schema_text = files("gyroidmcs.schemas").joinpath(
        "gyroidmcs-factorial-hit-only-analysis-1.0.schema.json"
    ).read_text(encoding="utf-8")
    schema = json.loads(schema_text)
    Draft202012Validator.check_schema(schema)
    errors = list(Draft202012Validator(schema).iter_errors(report))
    assert errors == []
