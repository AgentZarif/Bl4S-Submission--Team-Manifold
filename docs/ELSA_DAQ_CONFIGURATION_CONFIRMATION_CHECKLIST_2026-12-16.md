# ELSA DAQ and usable-track-rate confirmation checklist

**Date:** 16 December 2026  
**Purpose:** convert the remaining ELSA readout/event-building uncertainties into specific questions, required evidence and measurable commissioning checks for the BL4S configuration.  
**Status:** planning aid only. No ELSA configuration is assumed to be assigned or confirmed.

## 1. Why this confirmation is required

The ELSA documentation supports more than one trigger/readout mode. The EUDAQ2 paper distinguishes legacy EUDET-TLU/global-busy operation from AIDA-TLU trigger-ID operation. It describes MIMOSA26 rolling shutter at 115.2 μs and a trigger-based double-frame readout with telescope busy time between 115.2 and 230.4 μs depending on shutter phase. AIDA mode can synchronize streams by trigger ID and allow a faster device to receive triggers while MIMOSA26 is still reading out.

Separate 2025 reports describe ELSA AIDA-TLU trigger tests around 90 kHz and ANEMONE tests up to 100 kHz with a time-reference plane. These are system/trigger-rate results, not a guarantee of 90–100 kHz of unique, fully reconstructed six-plane tracks for the BL4S setup.

Therefore the MIMOSA26 frame cadence, raw TLU trigger rate, and usable track rate must be treated as three different quantities.

## 2. Questions for the facility

| Topic | Exact question | Why the answer matters |
|---|---|---|
| TLU mode | Will BL4S use AIDA-TLU/trigger-ID mode or legacy EUDET-TLU/global-busy mode? | The two modes have different busy handling and event synchronization. |
| Software stack | Which EUDAQ2 release, producer/data-collector path, firmware and configuration file will be used? Is the AIDA/Constellation route part of the assigned configuration? | The published high-rate results depend on the particular hardware/software event-building path. |
| MIMOSA26 event semantics | Does the assigned six-plane ANEMONE setup output the trigger-based double frames described in EUDAQ2? What exact frame/trigger metadata is retained? | The trigger and rolling shutter are uncorrelated; a telescope event can include multiple particle hits over a double-frame readout. |
| Time-reference plane | Will the FE-I4/ITkPix time-reference plane be installed and read out in the same synchronized event stream as ANEMONE? | The fast plane/time reference is needed to associate tracks in a MIMOSA26 frame with individual trigger times. |
| Time synchronization | Does the time-reference plane receive the AIDA common clock/reset or another synchronized time base? What timestamp granularity, rollover behavior and measured offset/drift are available? | A nominal 25 ns timestamp bin does not by itself prove correct cross-device association. |
| Trigger association | Are associations formed by trigger ID, timestamp matching, or a hybrid? How are multiple tracks in a double frame assigned to triggers? | This is the central event-building question for high-rate data. |
| ELSA rate reference | Are the 90 kHz BTTB13 and up-to-100 kHz ANEMONE/AIDA-TLU tests the same hardware, firmware and data-collector configuration available to BL4S? | Published test rates cannot automatically be transferred to a different configuration. |
| Spill compatibility | Can the same configuration sustain its measured rate throughout the preferred secondary-user spill, rather than only in a short bench test? | The planned data volume depends on rate stability over the actual spill pattern. |
| Usable track rate | What is the measured rate of unique, associated, complete six-plane tracks after reconstruction and the fixed 16 × 8 mm² incoming-intercept selection? | This—not beam extraction rate or raw trigger rate—sets the experiment's acquisition time. |
| Loss accounting | Can the DAQ provide per-spill trigger counts, busy time, dropped/overflowed trigger IDs, duplicate events, orphan time-reference hits and ambiguous track associations? | These counters reveal whether high nominal rate translates to usable data. |
| Raw-data access | Can BL4S receive MIMOSA26 raw/decoded plane data, time-reference hits, TLU trigger records and event-building status for offline validation? | The team needs enough provenance to independently verify event association and reconstruct tracks. |

## 3. Minimum empty-beam commissioning evidence

Before treating any rate as usable, request an empty-beam commissioning sample using the exact DAQ mode and configuration assigned to BL4S.

The commissioning package should include:

1. Configuration snapshot: TLU type/mode, firmware, EUDAQ2/Constellation version, enabled producers, data collector and all trigger/busy/timestamp settings.
2. Raw or decoded MIMOSA26 hits for all six planes, retaining frame/event identifiers and plane IDs.
3. Time-reference-plane hit data with timestamps and the associated AIDA-TLU trigger-ID stream.
4. Per-spill and per-run counters: input triggers, accepted triggers, busy time, buffer/FIFO overflows, missing/duplicate IDs, incomplete six-plane events and event-builder errors.
5. Reconstructed tracks with a documented association record linking each track to the trigger ID/time-reference hit or marking it ambiguous.
6. A rate scan across the intended operating range, including the preferred BL4S spill mode, with the sustained unique complete-track rate and run-to-run variation reported.

Do not infer the accepted-track rate by multiplying the beam extraction rate by the ideal 97.53% ideal full-active-area beam-containment fraction or the 91.11% ideal incoming-intercept-window fraction. Those are simplified simulation geometry checks, not DAQ efficiency measurements.

## 4. Required measurements and definitions

The facility and team should report the following separately:

- **Beam rate:** particles per second incident on the sample or another explicitly defined beam-monitor location.
- **TLU trigger rate:** trigger IDs emitted/accepted per second, with the busy/veto convention stated.
- **MIMOSA26 frame rate:** frame readouts per second; the nominal 115.2 μs rolling-shutter period is about 8,680.6 frame periods per second, but this is not an unconditional trigger-rate ceiling in AIDA mode.
- **Associated-track rate:** unique reconstructed tracks successfully matched to a trigger/time-reference record per second.
- **Analysis-usable rate:** associated complete-six-plane tracks that pass the fixed incoming-intercept window \(|x_0|\leq8\) mm and \(|y_0|\leq4\) mm, after duplicate and ambiguous associations are removed.

For the experiment's planning target, use the measured analysis-usable rate:

\[
T_{\mathrm{acq}}=\frac{N_{\mathrm{target}}}{R_{\mathrm{usable}}}.
\]

The current 10,000 accepted-track target is a provisional simulation-based planning threshold, not a validated facility track yield. Use an empirical lower-bound rate from the commissioning runs when estimating the time needed for each acquisition block. Keep spill interruptions, empty-reference runs and facility overhead separate.

## 5. Track-association and telescope checks

The facility should demonstrate, on the empty-beam commissioning sample, that:

- Trigger IDs/time stamps can be matched consistently across AIDA-TLU, the time-reference plane and the MIMOSA26 double-frame data.
- The same particle is not counted twice because it appears in overlapping/adjacent frames.
- Multiple candidate tracks in one double frame can be associated or explicitly flagged as ambiguous.
- Missing trigger IDs, incomplete six-plane events, duplicate records and time-reference orphans are counted rather than silently discarded.
- Track residuals and time-association quality are stable over the spill and across repeated empty-beam blocks.

Where the telescope geometry allows, a leave-one-plane-out check can estimate per-plane hit efficiency: reconstruct a track from the other five planes, predict its intersection with the omitted plane, and count whether an associated hit is present inside the active area. The facility's standard reconstruction/efficiency procedure should take precedence if it defines a different method.

No numerical pass threshold is imposed here because it must be agreed with the assigned facility configuration and its known detector behavior. The key output is a measured loss/ambiguity budget and a defensible \(R_{\mathrm{usable}}\).

## 6. Decision rule for the BL4S plan

- **AIDA-TLU + time-reference plane confirmed and validated:** use the AIDA/trigger-ID event-building route; plan from measured analysis-usable track rate, not the nominal 90–100 kHz trigger tests.
- **Only legacy EUDET-TLU/global-busy mode available:** use the lower-rate operating envelope confirmed by ELSA and recalculate acquisition duration; do not assume AIDA-mode throughput.
- **Time-reference plane or raw trigger-ID data unavailable:** do not claim validated multi-track association at high rate. Ask the facility for its standard proven operating rate and run a lower-rate empty-beam commissioning check.
- **No measured complete-six-plane track rate supplied:** retain the rate as an open feasibility blocker. Do not use 100 kHz as the experiment's guaranteed usable-track rate.

## 7. Sources and linked calculations

- Baesso et al., “EUDAQ2—A flexible data acquisition software framework for common test beams,” *JINST* 14 (2019) P10033, section 4.1, [doi:10.1088/1748-0221/14/10/P10033](https://doi.org/10.1088/1748-0221/14/10/P10033). Describes MIMOSA26 double-frame behavior, 115.2–230.4 μs telescope busy time, legacy global-busy rate and AIDA trigger-ID synchronization.
- Partzsch et al., BTTB13 (May 2025), [AIDA-2020 TLU high-rate test presentation](https://indico.cern.ch/event/1469148/contributions/6459243/attachments/3069681/5430590/bttb13_aidatlu_partzsch.pdf). Distinguishes timestamp-based and trigger-number-based synchronization and reports ELSA AIDA-TLU trigger-rate tests up to 90 kHz.
- Partzsch et al., DPG Spring Meeting 2025, [ANEMONE/AIDA-TLU ELSA test abstract](https://www.dpg-verhandlungen.de/year/2025/conference/goettingen/part/t/session/55/contribution/5?lang=en). Describes ANEMONE with a time-reference plane and AIDA-TLU tests up to 100 kHz.
- [BL4S 2027 ELSA feasibility prompt](https://beamlineforschools.cern/wp-content/uploads/2026/11/Feasibility_Prompt_ELSA-Bonn.pdf). Lists the six MIMOSA26 planes, rolling shutter, time-reference plane and availability of AIDA-TLU or EUDET-TLU.
- Project calculation: [ELSA rolling-shutter and rate note](ELSA_ROLLING_SHUTTER_RATE_BUDGET_2026-12-15.md), section 8; [mode-aware occupancy calculator](../GYROID_GEANT4_BENCHMARK_v2/analysis/calculate_elsa_readout_mode_sensitivity.py).

**Status:** all mode, firmware, time-reference and usable-track-rate items above remain facility confirmation questions until ELSA supplies the assigned BL4S configuration and commissioning evidence.
