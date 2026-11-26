# Scope

What this scoring round covers. Paths may be absolute or relative to this config folder.

- `pack_dir`: the unzipped blind scoring pack (the folder that contains the workbook and `evidence/`).
- `workbook`: the scoring workbook file name inside the pack.
- `records`: `"all"` or a list of blind IDs to score this round.
- `output_dir`: where every output goes. Never inside the pack.
- `round_label`: a short label used in file names and reports.
- `block_size`: records per block between stop points.
- `timing`: which records get measured minutes. `"all"`, `"none"`, or a list of blind IDs. Minutes are always measured from the clock, never estimated.

Fill every `TODO` before running any script.

```json
{
  "scope": {
    "round_label": "opentest",
    "pack_dir": "../pack/OpenTest-Scoring-Pack-blind",
    "workbook": "OpenTest-Scoring-Workbook-blind.xlsx",
    "evidence_dir": "evidence/blind",
    "records": "all",
    "output_dir": "../scoring-output",
    "block_size": 6,
    "timing": "all"
  }
}
```
