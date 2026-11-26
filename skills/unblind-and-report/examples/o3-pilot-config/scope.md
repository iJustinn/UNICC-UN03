# Scope: which round, which files

The round being unblinded and where its files are. Paths are relative to this config folder (here: the project-files layout, `UNICC/objective-03/`). On another machine, change the paths, not the scripts.

| Key | Meaning |
|---|---|
| round_label | Name used in titles and file headers |
| trial_key / trial_key_sheet | The tester's Trial Key (blind_id → run_id). Tester-only until release |
| runs_log / runs_sheet | The runs log with one row per run (tool, model, scenario, language, times) |
| scorer_workbook | The blind workbook as returned by the scorer (Trial, Sets, Survey filled; Verified Contacts tab) |
| sets_sheet, verified_contacts_sheet | Tab names in the scorer workbook |
| record_id_regex | Pattern of a blind record id. Rows of the Trial Key tab that do not match (for example a respondent or set key below it) are ignored |
| contacts_extracted | Optional: `contacts-extracted.json` from the full-test-run skill, for the Referrals table. `null` skips it |

```json
{
  "scope": {
    "round_label": "Objective-03 pilot (Nov 4-7, 2026)",
    "trial_key": "../../../../objective-03/Justin-Zhong-Pilot-Log-v0.1.xlsx",
    "trial_key_sheet": "Trial Key",
    "record_id_regex": "^S-\\d+$",
    "runs_log": "../../../../objective-03/Justin-Zhong-Pilot-Log-v0.1.xlsx",
    "runs_sheet": "Runs",
    "scorer_workbook": "../../../../objective-03/scoring-returned/Pilot-Scoring-Workbook-blind-scored.xlsx",
    "sets_sheet": "Sets",
    "verified_contacts_sheet": "Verified Contacts",
    "contacts_extracted": null
  }
}
```

Notes for this round: the pilot had 36 records (3 scenarios x 4 tools x 3 runs) and no language twins. The pilot scorer workbook has no Verified Contacts tab and there is no contacts-extracted file, so the Referrals table is skipped.
