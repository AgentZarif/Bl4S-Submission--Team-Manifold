#!/usr/bin/env python3
"""Mode-aware MIMOSA26 rolling-shutter and trigger-rate occupancy screen.

This is a Poisson timing illustration based on published generic EUDET-type
and ELSA trigger-rate references. It is not a DAQ simulation and does not
predict the usable six-plane track rate for a particular BL4S configuration.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Sequence

MIMOSA26_PERIOD_US = 115.2
MIMOSA26_PERIOD_S = MIMOSA26_PERIOD_US * 1.0e-6
TIME_REFERENCE_TICK_NS = 25.0
TIME_REFERENCE_TICK_S = TIME_REFERENCE_TICK_NS * 1.0e-9
MIMOSA26_FRAME_CADENCE_HZ = 1.0 / MIMOSA26_PERIOD_S

DEFAULT_SCENARIOS = (
    {
        "key": "legacy_eudet_high_time_resolution_reference",
        "label": "Legacy EUDET-TLU global-busy high-time-resolution reference",
        "rate_hz": 4_000.0,
        "evidence_class": "published_generic_eudet_type_reference",
        "interpretation": "The 2019 EUDAQ2 paper reports about 4 kHz for high-time-resolution tracks in the legacy EUDET-TLU/global-busy mode; not an ELSA-specific measurement.",
    },
    {
        "key": "mimosa26_frame_cadence_equivalent",
        "label": "MIMOSA26 nominal frame-cadence equivalent",
        "rate_hz": MIMOSA26_FRAME_CADENCE_HZ,
        "evidence_class": "sensor_readout_period_conversion",
        "interpretation": "One trigger per 115.2 us is shown only as a rate scale; 8680.6 frames/s is not an unconditional trigger or track-rate ceiling in AIDA mode.",
    },
    {
        "key": "elsa_aida_tlu_2025_test_90khz",
        "label": "ELSA AIDA-TLU trigger-rate study (90 kHz)",
        "rate_hz": 90_000.0,
        "evidence_class": "elsa_specific_2025_trigger_test",
        "interpretation": "A 2025 ELSA workshop abstract reports trigger-rate studies up to 90 kHz with the AIDA-2020 TLU; it does not establish a 90 kHz usable reconstructed-track rate for this BL4S setup.",
    },
    {
        "key": "elsa_anemone_aida_tlu_2025_test_100khz",
        "label": "ANEMONE/AIDA-TLU ELSA test (up to 100 kHz)",
        "rate_hz": 100_000.0,
        "evidence_class": "elsa_specific_2025_trigger_test",
        "interpretation": "A 2025 University of Bonn conference abstract reports tests at trigger rates up to 100 kHz using an AIDA-TLU and a time-reference plane on ANEMONE; it is not a guarantee of clean six-plane track yield for a future BL4S run.",
    },
    {
        "key": "eudaq2_aida_mode_reference_115khz",
        "label": "EUDAQ2 AIDA-mode telescope reference (115 kHz)",
        "rate_hz": 115_000.0,
        "evidence_class": "published_generic_eudet_type_aida_mode_reference",
        "interpretation": "The 2019 EUDAQ2 paper describes up to 115 kHz in AIDA mode using trigger IDs to associate multiple triggers with tracks in MIMOSA26 frames; this is a generic telescope/system result, not a measured ANEMONE limit.",
    },
)


def _finite_positive(name: str, value: float) -> float:
    result = float(value)
    if not math.isfinite(result) or result <= 0.0:
        raise ValueError(f"{name} must be finite and positive")
    return result


def analyze_rate(
    rate_hz: float,
    *,
    shutter_period_us: float = MIMOSA26_PERIOD_US,
    time_reference_tick_ns: float = TIME_REFERENCE_TICK_NS,
) -> dict[str, float]:
    """Return a homogeneous-Poisson occupancy screen for one shutter period."""
    rate = _finite_positive("rate_hz", rate_hz)
    period_us = _finite_positive("shutter_period_us", shutter_period_us)
    tick_ns = _finite_positive("time_reference_tick_ns", time_reference_tick_ns)

    mu = rate * period_us * 1.0e-6
    p0 = math.exp(-mu)
    p1 = mu * p0
    p2plus = min(1.0, max(0.0, 1.0 - p0 - p1))
    # Conditional on a trigger at t=0, probability that the next Poisson
    # trigger arrives within one nominal time-reference tick.
    p_next_tick = -math.expm1(-rate * tick_ns * 1.0e-9)

    double_frame_window_us = 2.0 * period_us
    mu_double = rate * double_frame_window_us * 1.0e-6
    p0_double = math.exp(-mu_double)
    p1_double = mu_double * p0_double
    p2plus_double = min(1.0, max(0.0, 1.0 - p0_double - p1_double))

    return {
        "rate_hz": rate,
        "minimum_busy_window_us": period_us,
        "maximum_double_frame_busy_window_us": double_frame_window_us,
        "mean_triggers_per_115p2us_period": mu,
        "probability_zero_triggers_per_period": p0,
        "probability_one_trigger_per_period": p1,
        "probability_two_or_more_triggers_per_period": p2plus,
        "mean_triggers_per_double_frame_window": mu_double,
        "probability_two_or_more_triggers_per_double_frame_window": p2plus_double,
        "probability_next_trigger_within_one_25ns_tick": p_next_tick,
    }


def build_report(
    scenarios: Sequence[dict[str, Any]] = DEFAULT_SCENARIOS,
) -> dict[str, Any]:
    if not scenarios:
        raise ValueError("At least one rate scenario is required")
    rows = []
    seen = set()
    for scenario in scenarios:
        key = str(scenario.get("key", "")).strip()
        if not key or key in seen:
            raise ValueError("Every scenario needs a unique non-empty key")
        seen.add(key)
        label = str(scenario.get("label", "")).strip()
        evidence_class = str(scenario.get("evidence_class", "")).strip()
        interpretation = str(scenario.get("interpretation", "")).strip()
        if not label or not evidence_class or not interpretation:
            raise ValueError(f"Scenario {key} is missing evidence metadata")
        rows.append({
            "key": key,
            "label": label,
            "evidence_class": evidence_class,
            "interpretation": interpretation,
            **analyze_rate(float(scenario["rate_hz"])),
        })

    return {
        "schema": "elsa-mimosa26-readout-mode-sensitivity-1.0",
        "purpose": (
            "Mode-aware screening of MIMOSA26 frame multiplicity; distinguishes "
            "legacy EUDET global-busy operation from AIDA trigger-ID operation."
        ),
        "readout_reference": {
            "mimosa26_rolling_shutter_period_us": MIMOSA26_PERIOD_US,
            "mimosa26_nominal_frame_cadence_hz": MIMOSA26_FRAME_CADENCE_HZ,
            "minimum_telescope_busy_window_us": MIMOSA26_PERIOD_US,
            "maximum_double_frame_busy_window_us": 2.0 * MIMOSA26_PERIOD_US,
            "busy_window_interpretation": (
                "EUDAQ2 literature states that the trigger and rolling shutter are uncorrelated; "
                "the next frame is also read out, giving a telescope busy time between one and "
                "two rolling-shutter periods depending on shutter phase."
            ),
            "time_reference_plane_timestamp_tick_ns": TIME_REFERENCE_TICK_NS,
        },
        "scenarios": rows,
        "mode_context": [
            {
                "mode": "legacy EUDET-TLU/global busy",
                "published_rate_context": "about 4 kHz for high-time-resolution tracks in the 2019 EUDAQ2 paper",
                "limitation": "the slowest connected device's busy signal constrains the trigger flow; not assumed to be the current ELSA AIDA-TLU configuration",
            },
            {
                "mode": "AIDA-TLU/trigger-ID synchronization",
                "published_rate_context": "generic EUDAQ2 MIMOSA26 telescope result up to 115 kHz; ELSA-specific 2025 trigger-rate studies report 90 kHz and an ANEMONE/AIDA-TLU conference abstract reports tests up to 100 kHz",
                "limitation": "multi-trigger MIMOSA26 frames require correct trigger-ID/time-reference event building; trigger-rate tests do not by themselves establish the accepted complete-six-plane track rate",
            },
        ],
        "method": {
            "arrival_model": "homogeneous Poisson process",
            "minimum_busy_window": "one 115.2 us rolling-shutter period",
            "maximum_double_frame_busy_window": "two rolling-shutter periods, 230.4 us",
            "multi_trigger_probability": "P(N>=2)=1-exp(-mu)*(1+mu), evaluated for both 115.2 us and 230.4 us windows",
            "time_reference_proximity": "P(next trigger within 25 ns after a trigger)=1-exp(-rate_hz*25e-9)",
        },
        "interpretation_limits": [
            "The 115.2 us frame period is not an unconditional trigger-rate ceiling: AIDA mode can carry multiple trigger IDs associated with candidate tracks in a MIMOSA26 frame.",
            "A multi-trigger frame is not automatically a failed frame; its tracks must be correctly associated using the configured TLU mode and time-reference/event-building chain.",
            "The Poisson model is an illustrative occupancy screen. ELSA extraction can be structured or pulsed, so measured spill timing and trigger timestamps should replace this assumption.",
            "The EUDAQ2 paper states that trigger and shutter are uncorrelated and that the next frame is also read out, giving a telescope busy interval between 115.2 and 230.4 us; the 230.4 us calculation is a conservative maximum-window screen, not the duration of every telescope event.",
            "The Poisson windows are illustrative occupancy bounds; actual accepted trigger flow is shaped by busy/veto logic and cannot be inferred from these probabilities alone.",
            "The probability of a next trigger within 25 ns is a timing-proximity statistic, not a measured FE-I4 hit-association efficiency or a same-bin collision probability.",
            "The published 4 kHz, 115 kHz and 2025 ELSA 90-100 kHz values refer to different modes, campaigns and system tests; they are not interchangeable guarantees for this BL4S experiment.",
            "The 2027 BL4S ELSA prompt's 100 kHz beam-rate guidance is not a promise of 100,000 reconstructed six-plane tracks per second.",
            "The assigned ELSA software/firmware mode, trigger-ID flow, FE-I4/ITkPix time-reference availability and sustained accepted-track rate remain to be confirmed for the BL4S configuration.",
        ],
        "sources": [
            {
                "description": "EUDAQ2 describes 115.2 us MIMOSA26 frames, legacy global-busy limits, and AIDA-mode trigger-ID association up to 115 kHz.",
                "citation": "Baesso et al., JINST 14 (2019) P10033, doi:10.1088/1748-0221/14/10/P10033",
                "url": "https://doi.org/10.1088/1748-0221/14/10/P10033",
            },
            {
                "description": "University of Bonn/ELSA abstract reports ANEMONE with a time-reference plane and AIDA-TLU tests up to 100 kHz.",
                "citation": "Partzsch et al., DPG Spring Meeting 2025, T55.5",
                "url": "https://www.dpg-verhandlungen.de/year/2025/conference/goettingen/part/t/session/55/contribution/5?lang=en",
            },
            {
                "description": "ELSA AIDA-2020 TLU trigger-rate studies up to 90 kHz were reported at the 13th Beam Telescopes and Test Beams Workshop.",
                "citation": "Partzsch et al., BTTB13 (May 2025), contribution 16",
                "url": "https://indico.cern.ch/event/1469148/contributions/6459243/",
            },
            {
                "description": "BL4S ELSA 2027 prompt lists six Mimosa26 planes, a 115 us rolling shutter, an ATLAS FE-I4 time-reference plane, and AIDA or EUDET TLU availability.",
                "citation": "BL4S 2027 ELSA feasibility prompt",
                "url": "https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf",
            },
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--rates",
        type=float,
        nargs="+",
        default=[scenario["rate_hz"] for scenario in DEFAULT_SCENARIOS],
        help="Optional custom trigger rates in Hz; custom rows replace the named reference scenarios.",
    )
    args = parser.parse_args()

    if args.rates == [scenario["rate_hz"] for scenario in DEFAULT_SCENARIOS]:
        report = build_report()
    else:
        custom = [
            {
                "key": f"custom_rate_{i+1}",
                "label": f"Custom assumed trigger rate {rate:g} Hz",
                "rate_hz": rate,
                "evidence_class": "user_supplied_or_sensitivity_assumption",
                "interpretation": "Custom rate supplied to the calculator; not a published facility guarantee.",
            }
            for i, rate in enumerate(args.rates)
        ]
        report = build_report(custom)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps([
        {
            "label": row["label"],
            "rate_hz": row["rate_hz"],
            "mean_triggers_per_115p2us_period": round(row["mean_triggers_per_115p2us_period"], 4),
            "probability_two_or_more_triggers_per_period": round(
                row["probability_two_or_more_triggers_per_period"], 6
            ),
            "mean_triggers_per_double_frame_window": round(
                row["mean_triggers_per_double_frame_window"], 4
            ),
            "probability_two_or_more_triggers_per_double_frame_window": round(
                row["probability_two_or_more_triggers_per_double_frame_window"], 9
            ),
        }
        for row in report["scenarios"]
    ], indent=2))


if __name__ == "__main__":
    main()
