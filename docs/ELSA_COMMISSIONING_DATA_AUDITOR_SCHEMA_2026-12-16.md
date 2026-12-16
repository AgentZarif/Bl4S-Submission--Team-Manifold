# ELSA commissioning-data auditor: normalized CSV schema

**Date:** 16 December 2026  
**Tool:** `GYROID_GEANT4_BENCHMARK_v2/analysis/audit_elsa_commissioning_data.py`  
**Status:** schema and tool are ready for normalized commissioning exports; no actual ELSA data have been received or audited.

## 1. Scope and evidence boundary

The auditor checks three normalized tables:

1. Trigger records from the selected TLU/event-builder export.
2. Time-reference-plane hit records.
3. Reconstructed track candidates from the six-plane telescope.

It does **not** read raw ANEMONE/MIMOSA26, AIDA-TLU, EUDAQ2, FE-I4 or ITkPix binary/native formats. It does not guess their schemas, re-run track reconstruction, or independently prove that an event builder associated a track correctly. The normalization/export step must be documented and performed using the facility's actual software.

Track-to-trigger association is audited by the supplied `trigger_id`. Timestamps are checked for finite numeric values and retained in the source tables, but are not compared or used for association because inter-device clock offsets, rollover and synchronization have to be established independently.

## 2. Input CSV contracts

All files use UTF-8 CSV with a header row. Extra columns are accepted and ignored by the audit; the required columns below must be present. IDs are treated as strings, so leading zeros are preserved. Duplicate IDs are integrity defects.

### `triggers.csv`

Required columns:

| Column | Meaning |
|---|---|
| `trigger_id` | Unique trigger identifier as emitted by the chosen trigger/event-building path. |
| `timestamp_ns` | Trigger timestamp in nanoseconds from the source export. Numeric and finite; no clock-offset assumption is made. |

Example:

```csv
trigger_id,timestamp_ns
000101,1000
000102,2000
```

### `time_reference.csv`

Required columns:

| Column | Meaning |
|---|---|
| `hit_id` | Unique time-reference-plane hit/record identifier. |
| `trigger_id` | Trigger ID associated with this time-reference record by the export/event builder. |
| `timestamp_ns` | Time-reference timestamp in nanoseconds. Numeric and finite. |

Example:

```csv
hit_id,trigger_id,timestamp_ns
ref-101,000101,1010
ref-102,000102,2010
```

More than one unique time-reference hit per trigger is allowed and counted. It is not automatically an error: the time-reference plane may register more than one hit. The tool does not decide how many physical tracks those hits represent.

### `tracks.csv`

Required columns:

| Column | Meaning |
|---|---|
| `track_id` | Unique reconstructed track-candidate identifier. |
| `trigger_id` | Trigger ID assigned to this track; blank is permitted only when the association state is not resolvable. |
| `plane_count` | Number of the six telescope planes contributing to the track, integer 0–6. |
| `association_status` | Exactly `associated`, `ambiguous` or `unassociated`. |
| `x0_mm` | Reconstructed incoming-intercept x coordinate (mm) at the project-defined reference plane; blank if unavailable. |
| `y0_mm` | Reconstructed incoming-intercept y coordinate (mm) at the same reference plane; blank if unavailable. |

Example:

```csv
track_id,trigger_id,plane_count,association_status,x0_mm,y0_mm
track-101,000101,6,associated,0.0,0.0
track-102,000102,6,associated,8.0,-4.0
track-103,000102,6,ambiguous,,
```

The x0/y0 reference plane and coordinate convention must match the experiment's reconstruction definition. The default analysis-usable window is inclusive: `abs(x0_mm) <= 8` and `abs(y0_mm) <= 4`.

## 3. Audit rules

- Trigger IDs occurring more than once are not considered uniquely valid. Tracks referencing those IDs cannot be classified as validly associated.
- Duplicate time-reference `hit_id` rows are all excluded from valid reference-hit matching. Multiple different hit IDs for one trigger are retained.
- Time-reference hits referring to unknown triggers are counted as orphans; hits referring to duplicated trigger IDs are counted separately.
- Duplicate `track_id` rows are all excluded from track metrics. The tool does not silently choose one duplicate.
- An `associated` track needs a non-empty trigger ID, a unique trigger record and at least one valid time-reference hit for that trigger.
- `ambiguous` and `unassociated` candidates are counted separately and never enter the associated complete-track or analysis-usable counts.
- A complete track has exactly six planes. It is analysis-usable only when its association is valid, both incoming-intercept coordinates are present, and both lie inside the inclusive 16 × 8 mm² window.
- If an acquisition duration is provided, rates are counts divided by the supplied **wall-clock DAQ acquisition interval in seconds**. Include periods of DAQ busy/dead time within that interval; exclude unrelated setup time and beam-off gaps between separate acquisition blocks. State how the interval was measured.
- No pass/fail threshold is imposed. A warning is a prompt to examine the source data, not an automatic statement that the setup failed.

## 4. Command line

From the repository root:

```bash
python GYROID_GEANT4_BENCHMARK_v2/analysis/audit_elsa_commissioning_data.py \
  --triggers /path/to/triggers.csv \
  --time-reference /path/to/time_reference.csv \
  --tracks /path/to/tracks.csv \
  --acquisition-seconds 12.5 \
  --output /path/to/commissioning_audit.json
```

Omit `--acquisition-seconds` to report counts without computing rates. Optional `--x-limit-mm` and `--y-limit-mm` parameters change the intercept window explicitly; the defaults are 8 mm and 4 mm.

A completed report includes:
- row counts and SHA-256 hashes for all three input files;
- duplicate, orphan and missing-reference diagnostics;
- counts by association status;
- incomplete and complete six-plane candidates;
- associated complete tracks, missing/out-of-window intercepts and analysis-usable tracks;
- rates per acquisition second when the duration was supplied;
- warnings and explicit limitations.

Invalid headers, non-numeric/non-finite timestamps or coordinates, invalid plane counts, unknown association states, and non-positive acquisition duration stop the audit with a non-zero exit status.

## 5. Tests and reproducibility

Run the focused tests:

```bash
python -m unittest discover -s GYROID_GEANT4_BENCHMARK_v2/tests -p "test_elsa_commissioning_audit.py" -v
```

The GitHub Actions workflow `ELSA commissioning-data audit` runs the tests and a small CLI smoke test using explicitly synthetic rows. Its uploaded JSON is labelled **synthetic smoke output**, not facility commissioning evidence.

## 6. What the report cannot establish

A clean normalized-table audit does not prove:
- that the selected TLU mode, firmware or EUDAQ2/Constellation event builder is the one ELSA will assign to BL4S;
- that trigger IDs and time-reference timestamps were synchronized correctly upstream;
- that a reconstructed track is physically correct or that a multi-track double frame was reconstructed without bias;
- the telescope's detector efficiency, the DAQ's true live time, or the facility's sustained usable-track rate;
- the gyroid classifier's sensitivity or material discrimination performance.

Use the [ELSA DAQ configuration confirmation checklist](ELSA_DAQ_CONFIGURATION_CONFIRMATION_CHECKLIST_2026-12-16.md) to request the actual export, source configuration and commissioning evidence before interpreting a real run.
