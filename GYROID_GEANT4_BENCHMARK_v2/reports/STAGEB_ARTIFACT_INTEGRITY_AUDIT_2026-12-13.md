# Stage-B artifact integrity audit — 13 December 2026

The recovered GitHub Actions artifact `stageb-fit-validation` (artifact ID `15634677038`) was downloaded and audited without modifying the original ZIP.

- GitHub Actions run: [46912760636](https://github.com/AgentZarif/Bl4S-Submission--Team-Manifold/actions/runs/46912760636)
- Expected and observed ZIP SHA-256: `48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c`
- ZIP size: 150,894,069 bytes
- Files hashed: 121
- Uncompressed file data: 363,605,386 bytes
- Run groups: 40 (five training seeds and three validation seeds, each with four targets plus one empty control)
- Hit CSVs: 40; run logs: 40; run metadata files: 40; analysis JSON: 1
- Metadata checks: 40/40 records match directory identity, geometry, seed, 20,000 requested events, Geant4 11.4.3 and EM Option 4
- Missing or unexpected run groups: none
- Missing required run files: none
- Metadata errors: none

**Integrity audit: PASS.** A post-hoc sidecar SHA-256 manifest was generated for all 121 archived files. The full machine-readable manifest is available as a conversation attachment; it is not embedded in the original artifact. The reproducible auditor is committed at [`scripts/audit_geant4_campaign_zip.py`](../../scripts/audit_geant4_campaign_zip.py).

Reproduce the audit with:

```bash
python scripts/audit_geant4_campaign_zip.py stageb-fit-validation.zip \
  --expected-archive-sha256 48514872a6c203529560519decd7c8429923d5669c74d4b53367e0cf12e22f2c \
  --output stageb-integrity-manifest.json
```

This sidecar strengthens file-level traceability after recovery. It does not retroactively create the campaign manifest that was absent at simulation time, nor does it change the Stage-B scientific result or its failed per-class validation gate.
